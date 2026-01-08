from typing import List, Dict, Any, Optional

class ToolConfig:
    def __init__(self, tool_id: str, permissions: List[str], constraints: Dict[str, Any]):
        self.tool_id = tool_id
        self.permissions = permissions
        self.constraints = constraints

class ToolAdapter:
    """
    Base class for safe tool execution.
    """
    def __init__(self, config: ToolConfig):
        self.config = config

    def validate(self, params: Dict[str, Any]) -> bool:
        """Check if parameters meet constraints."""
        # Implement logic to check constraints like file paths, sizes, etc.
        return True

    def execute(self, params: Dict[str, Any]) -> Any:
        if not self.validate(params):
            raise PermissionError(f"Parameters violated constraints for tool {self.config.tool_id}")
        return self._run_unsafe(params)

    def _run_unsafe(self, params: Dict[str, Any]) -> Any:
        """Actual tool implementation."""
        raise NotImplementedError

class FileReadTool(ToolAdapter):
    def _run_unsafe(self, params: Dict[str, Any]) -> Any:
        path = params.get("path")
        return f"Contents of {path}"  # Mock implementation

class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, ToolAdapter] = {}

    def register(self, tool: ToolAdapter):
        self.tools[tool.config.tool_id] = tool

    def get_tool(self, tool_id: str) -> Optional[ToolAdapter]:
        return self.tools.get(tool_id)
