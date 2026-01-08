from typing import Dict, Any, List, Set, Optional
from dataclasses import dataclass, field
from enum import Enum
import logging

from .base import BaseTool, ToolPermission, ToolResult

logger = logging.getLogger(__name__)


class PolicyDecision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    AUDIT = "audit"


@dataclass
class PolicyRule:
    """A single policy rule."""
    name: str
    tool_patterns: List[str]  # Tool IDs or wildcards
    permissions: List[ToolPermission]
    decision: PolicyDecision
    conditions: Dict[str, Any] = field(default_factory=dict)
    priority: int = 0
    
    def matches_tool(self, tool_id: str) -> bool:
        for pattern in self.tool_patterns:
            if pattern == "*":
                return True
            if pattern.endswith("*"):
                if tool_id.startswith(pattern[:-1]):
                    return True
            if pattern == tool_id:
                return True
        return False
    
    def matches_permissions(self, required: List[ToolPermission]) -> bool:
        return any(p in self.permissions for p in required)


@dataclass
class PolicyContext:
    """Context for policy evaluation."""
    user_id: str
    org_id: str
    sandbox_id: str
    run_id: str
    step_number: int
    total_tool_calls: int = 0
    session_permissions: Set[ToolPermission] = field(default_factory=set)


class PolicyEngine:
    """
    Policy engine for tool execution control.
    Evaluates rules to determine if a tool can be executed.
    """
    
    def __init__(self):
        self.rules: List[PolicyRule] = []
        self._default_decision = PolicyDecision.DENY
        self._audit_log: List[Dict[str, Any]] = []
        
        self._setup_default_rules()
    
    def _setup_default_rules(self):
        """Setup default security rules."""
        self.add_rule(PolicyRule(
            name="deny_network_by_default",
            tool_patterns=["*"],
            permissions=[ToolPermission.NET_HTTP, ToolPermission.NET_SOCKET],
            decision=PolicyDecision.DENY,
            priority=100,
        ))
        
        self.add_rule(PolicyRule(
            name="deny_exec_by_default",
            tool_patterns=["*"],
            permissions=[ToolPermission.EXEC_PROCESS],
            decision=PolicyDecision.DENY,
            priority=100,
        ))
        
        self.add_rule(PolicyRule(
            name="allow_fs_read_sandbox",
            tool_patterns=["fs_*", "file_*", "read_*"],
            permissions=[ToolPermission.FS_READ],
            decision=PolicyDecision.ALLOW,
            conditions={"path_prefix": "/sandbox/"},
            priority=50,
        ))
        
        self.add_rule(PolicyRule(
            name="allow_memory_access",
            tool_patterns=["memory_*", "remember_*", "recall_*"],
            permissions=[ToolPermission.MEMORY_READ, ToolPermission.MEMORY_WRITE],
            decision=PolicyDecision.ALLOW,
            priority=50,
        ))
    
    def add_rule(self, rule: PolicyRule):
        """Add a policy rule."""
        self.rules.append(rule)
        self.rules.sort(key=lambda r: r.priority, reverse=True)
    
    def remove_rule(self, rule_name: str):
        """Remove a rule by name."""
        self.rules = [r for r in self.rules if r.name != rule_name]
    
    def evaluate(
        self,
        tool: BaseTool,
        params: Dict[str, Any],
        context: PolicyContext,
    ) -> PolicyDecision:
        """Evaluate policy for a tool execution request."""
        required_permissions = tool.permissions
        
        for rule in self.rules:
            if not rule.matches_tool(tool.tool_id):
                continue
            
            if not rule.matches_permissions(required_permissions):
                continue
            
            if not self._check_conditions(rule, tool, params, context):
                continue
            
            self._log_decision(rule, tool, params, context)
            
            return rule.decision
        
        self._log_decision(None, tool, params, context)
        return self._default_decision
    
    def _check_conditions(
        self,
        rule: PolicyRule,
        tool: BaseTool,
        params: Dict[str, Any],
        context: PolicyContext,
    ) -> bool:
        """Check if rule conditions are met."""
        conditions = rule.conditions
        
        if "path_prefix" in conditions:
            path_param = params.get("path") or params.get("file_path") or ""
            if not str(path_param).startswith(conditions["path_prefix"]):
                return False
        
        if "max_calls_per_run" in conditions:
            if context.total_tool_calls >= conditions["max_calls_per_run"]:
                return False
        
        if "required_session_permissions" in conditions:
            required = set(conditions["required_session_permissions"])
            if not required.issubset(context.session_permissions):
                return False
        
        return True
    
    def _log_decision(
        self,
        rule: Optional[PolicyRule],
        tool: BaseTool,
        params: Dict[str, Any],
        context: PolicyContext,
    ):
        """Log policy decision for audit."""
        entry = {
            "tool_id": tool.tool_id,
            "rule_name": rule.name if rule else "default",
            "decision": rule.decision.value if rule else self._default_decision.value,
            "sandbox_id": context.sandbox_id,
            "run_id": context.run_id,
            "step": context.step_number,
        }
        
        self._audit_log.append(entry)
        
        if len(self._audit_log) > 10000:
            self._audit_log = self._audit_log[-5000:]
        
        logger.debug(f"Policy decision: {entry}")
    
    def get_audit_log(
        self,
        sandbox_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get audit log entries."""
        entries = self._audit_log
        
        if sandbox_id:
            entries = [e for e in entries if e.get("sandbox_id") == sandbox_id]
        
        return entries[-limit:]


class ToolExecutor:
    """Executes tools with policy enforcement."""
    
    def __init__(self, policy_engine: Optional[PolicyEngine] = None):
        self.policy_engine = policy_engine or PolicyEngine()
        self.tools: Dict[str, BaseTool] = {}
    
    def register_tool(self, tool: BaseTool):
        """Register a tool."""
        self.tools[tool.tool_id] = tool
    
    def unregister_tool(self, tool_id: str):
        """Unregister a tool."""
        self.tools.pop(tool_id, None)
    
    def get_tool(self, tool_id: str) -> Optional[BaseTool]:
        """Get a tool by ID."""
        return self.tools.get(tool_id)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools."""
        return [tool.schema.to_dict() for tool in self.tools.values()]
    
    async def execute(
        self,
        tool_id: str,
        params: Dict[str, Any],
        context: PolicyContext,
    ) -> ToolResult:
        """Execute a tool with policy enforcement."""
        tool = self.tools.get(tool_id)
        
        if not tool:
            return ToolResult(
                tool_id=tool_id,
                success=False,
                output=None,
                error=f"Tool not found: {tool_id}",
            )
        
        decision = self.policy_engine.evaluate(tool, params, context)
        
        if decision == PolicyDecision.DENY:
            return ToolResult(
                tool_id=tool_id,
                success=False,
                output=None,
                error="Tool execution denied by policy",
                metadata={"policy_decision": "denied"},
            )
        
        context.total_tool_calls += 1
        
        result = await tool.execute(params)
        
        if decision == PolicyDecision.AUDIT:
            result.metadata["policy_decision"] = "audited"
        
        return result
