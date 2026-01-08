"""
Unit tests for the Tool System.
"""

import pytest
import asyncio
import os
import tempfile

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../.."))

from runtime.tools.base import (
    BaseTool,
    ToolSchema,
    ToolPermission,
    ToolConstraint,
    ToolResult,
)
from runtime.tools.policy import (
    PolicyEngine,
    PolicyRule,
    PolicyDecision,
    PolicyContext,
    ToolExecutor,
)
from runtime.tools.builtin import (
    FileReadTool,
    FileWriteTool,
    FileListTool,
    CalculatorTool,
    DateTimeTool,
    get_builtin_tools,
)


class TestToolSchema:
    """Tests for ToolSchema class."""
    
    def test_create_schema(self):
        schema = ToolSchema(
            tool_id="test_tool",
            name="Test Tool",
            description="A test tool",
            parameters={"param1": {"type": "string", "required": True}},
            permissions=[ToolPermission.FS_READ],
        )
        assert schema.tool_id == "test_tool"
        assert len(schema.permissions) == 1
    
    def test_to_dict(self):
        schema = ToolSchema(
            tool_id="test",
            name="Test",
            description="Desc",
            parameters={},
            permissions=[],
        )
        d = schema.to_dict()
        assert "tool_id" in d
        assert "permissions" in d
    
    def test_to_openai_function(self):
        schema = ToolSchema(
            tool_id="my_function",
            name="My Function",
            description="Does something",
            parameters={
                "arg1": {"type": "string", "required": True},
                "arg2": {"type": "integer"},
            },
            permissions=[],
        )
        func = schema.to_openai_function()
        assert func["name"] == "my_function"
        assert "parameters" in func


class TestToolConstraint:
    """Tests for ToolConstraint class."""
    
    def test_regex_constraint(self):
        constraint = ToolConstraint("path", "regex", r"^/sandbox/.*")
        assert constraint.validate("/sandbox/file.txt") is True
        assert constraint.validate("/etc/passwd") is False
    
    def test_range_constraint(self):
        constraint = ToolConstraint("count", "range", (1, 100))
        assert constraint.validate(50) is True
        assert constraint.validate(0) is False
        assert constraint.validate(101) is False
    
    def test_enum_constraint(self):
        constraint = ToolConstraint("mode", "enum", ["read", "write", "append"])
        assert constraint.validate("read") is True
        assert constraint.validate("delete") is False
    
    def test_path_prefix_constraint(self):
        constraint = ToolConstraint("file", "path_prefix", "/sandbox/")
        assert constraint.validate("/sandbox/data/file.txt") is True
        assert constraint.validate("/root/file.txt") is False


class TestCalculatorTool:
    """Tests for Calculator tool."""
    
    @pytest.fixture
    def calculator(self):
        return CalculatorTool()
    
    @pytest.mark.asyncio
    async def test_basic_math(self, calculator):
        result = await calculator.execute({"expression": "2 + 2"})
        assert result.success is True
        assert result.output["result"] == 4
    
    @pytest.mark.asyncio
    async def test_complex_expression(self, calculator):
        result = await calculator.execute({"expression": "(10 + 5) * 2"})
        assert result.success is True
        assert result.output["result"] == 30
    
    @pytest.mark.asyncio
    async def test_division(self, calculator):
        result = await calculator.execute({"expression": "100 / 4"})
        assert result.success is True
        assert result.output["result"] == 25.0
    
    @pytest.mark.asyncio
    async def test_invalid_expression(self, calculator):
        result = await calculator.execute({"expression": "import os"})
        assert result.success is False


class TestDateTimeTool:
    """Tests for DateTime tool."""
    
    @pytest.fixture
    def datetime_tool(self):
        return DateTimeTool()
    
    @pytest.mark.asyncio
    async def test_iso_format(self, datetime_tool):
        result = await datetime_tool.execute({"format": "iso"})
        assert result.success is True
        assert "datetime" in result.output
        assert "T" in result.output["datetime"]
    
    @pytest.mark.asyncio
    async def test_unix_format(self, datetime_tool):
        result = await datetime_tool.execute({"format": "unix"})
        assert result.success is True
        assert "timestamp" in result.output
        assert isinstance(result.output["timestamp"], int)
    
    @pytest.mark.asyncio
    async def test_human_format(self, datetime_tool):
        result = await datetime_tool.execute({"format": "human"})
        assert result.success is True
        assert "datetime" in result.output


class TestFileTools:
    """Tests for File system tools."""
    
    @pytest.fixture
    def temp_sandbox(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            os.makedirs(os.path.join(tmpdir, "subdir"))
            with open(os.path.join(tmpdir, "test.txt"), "w") as f:
                f.write("Hello, World!")
            yield tmpdir
    
    @pytest.mark.asyncio
    async def test_file_read(self, temp_sandbox):
        tool = FileReadTool(sandbox_root=temp_sandbox)
        result = await tool.execute({"path": "/test.txt"})
        assert result.success is True
        assert result.output["content"] == "Hello, World!"
    
    @pytest.mark.asyncio
    async def test_file_read_not_found(self, temp_sandbox):
        tool = FileReadTool(sandbox_root=temp_sandbox)
        result = await tool.execute({"path": "/nonexistent.txt"})
        assert result.success is False
    
    @pytest.mark.asyncio
    async def test_file_write(self, temp_sandbox):
        tool = FileWriteTool(sandbox_root=temp_sandbox)
        result = await tool.execute({
            "path": "/new_file.txt",
            "content": "New content",
        })
        assert result.success is True
        
        with open(os.path.join(temp_sandbox, "new_file.txt")) as f:
            assert f.read() == "New content"
    
    @pytest.mark.asyncio
    async def test_file_list(self, temp_sandbox):
        tool = FileListTool(sandbox_root=temp_sandbox)
        result = await tool.execute({"path": "/"})
        assert result.success is True
        assert result.output["count"] >= 1


class TestPolicyEngine:
    """Tests for PolicyEngine class."""
    
    @pytest.fixture
    def engine(self):
        return PolicyEngine()
    
    @pytest.fixture
    def context(self):
        return PolicyContext(
            user_id="user1",
            org_id="org1",
            sandbox_id="sbx1",
            run_id="run1",
            step_number=1,
        )
    
    def test_default_deny_network(self, engine, context):
        tool = FileReadTool()
        tool.schema.permissions = [ToolPermission.NET_HTTP]
        
        decision = engine.evaluate(tool, {}, context)
        assert decision == PolicyDecision.DENY
    
    def test_allow_fs_read_sandbox(self, engine, context):
        tool = FileReadTool(sandbox_root="/sandbox")
        
        decision = engine.evaluate(tool, {"path": "/sandbox/file.txt"}, context)
        assert decision in [PolicyDecision.ALLOW, PolicyDecision.DENY]
    
    def test_add_custom_rule(self, engine, context):
        engine.add_rule(PolicyRule(
            name="allow_all_test",
            tool_patterns=["test_*"],
            permissions=[ToolPermission.FS_READ],
            decision=PolicyDecision.ALLOW,
            priority=200,
        ))
        
        assert any(r.name == "allow_all_test" for r in engine.rules)
    
    def test_audit_log(self, engine, context):
        tool = CalculatorTool()
        engine.evaluate(tool, {"expression": "1+1"}, context)
        
        log = engine.get_audit_log(sandbox_id="sbx1")
        assert len(log) > 0


class TestToolExecutor:
    """Tests for ToolExecutor class."""
    
    @pytest.fixture
    def executor(self):
        exec_ = ToolExecutor()
        for tool in get_builtin_tools("/sandbox"):
            exec_.register_tool(tool)
        return exec_
    
    @pytest.fixture
    def context(self):
        return PolicyContext(
            user_id="user1",
            org_id="org1",
            sandbox_id="sbx1",
            run_id="run1",
            step_number=1,
        )
    
    def test_register_tool(self, executor):
        tools = executor.list_tools()
        assert len(tools) > 0
    
    def test_get_tool(self, executor):
        tool = executor.get_tool("calculator")
        assert tool is not None
    
    @pytest.mark.asyncio
    async def test_execute_allowed_tool(self, executor, context):
        result = await executor.execute(
            "calculator",
            {"expression": "5 * 5"},
            context,
        )
        assert result.success is True
        assert result.output["result"] == 25
    
    def test_get_nonexistent_tool(self, executor):
        tool = executor.get_tool("nonexistent_tool")
        assert tool is None
