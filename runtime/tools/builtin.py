from typing import Dict, Any, List, Optional
import os
import json
from datetime import datetime

from .base import BaseTool, ToolSchema, ToolPermission, ToolConstraint


class FileReadTool(BaseTool):
    """Read file contents from sandbox filesystem."""
    
    def __init__(self, sandbox_root: str = "/sandbox"):
        schema = ToolSchema(
            tool_id="fs_read_file",
            name="Read File",
            description="Read the contents of a file from the sandbox filesystem",
            parameters={
                "path": {
                    "type": "string",
                    "description": "Path to the file relative to sandbox root",
                    "required": True,
                },
                "encoding": {
                    "type": "string",
                    "description": "File encoding (default: utf-8)",
                    "default": "utf-8",
                },
                "max_bytes": {
                    "type": "integer",
                    "description": "Maximum bytes to read",
                    "default": 1048576,
                },
            },
            permissions=[ToolPermission.FS_READ],
            constraints=[
                ToolConstraint("path", "path_prefix", sandbox_root),
            ],
            category="filesystem",
        )
        super().__init__(schema)
        self.sandbox_root = sandbox_root
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        path = os.path.join(self.sandbox_root, params["path"].lstrip("/"))
        encoding = params.get("encoding", "utf-8")
        max_bytes = params.get("max_bytes", 1048576)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {params['path']}")
        
        if not os.path.isfile(path):
            raise ValueError(f"Not a file: {params['path']}")
        
        with open(path, "r", encoding=encoding) as f:
            content = f.read(max_bytes)
        
        return {
            "path": params["path"],
            "content": content,
            "size": len(content),
            "truncated": len(content) >= max_bytes,
        }


class FileWriteTool(BaseTool):
    """Write content to a file in sandbox filesystem."""
    
    def __init__(self, sandbox_root: str = "/sandbox"):
        schema = ToolSchema(
            tool_id="fs_write_file",
            name="Write File",
            description="Write content to a file in the sandbox filesystem",
            parameters={
                "path": {
                    "type": "string",
                    "description": "Path to the file relative to sandbox root",
                    "required": True,
                },
                "content": {
                    "type": "string",
                    "description": "Content to write",
                    "required": True,
                },
                "mode": {
                    "type": "string",
                    "description": "Write mode: 'write' or 'append'",
                    "default": "write",
                },
            },
            permissions=[ToolPermission.FS_WRITE],
            constraints=[
                ToolConstraint("path", "path_prefix", sandbox_root),
            ],
            category="filesystem",
        )
        super().__init__(schema)
        self.sandbox_root = sandbox_root
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        path = os.path.join(self.sandbox_root, params["path"].lstrip("/"))
        content = params["content"]
        mode = "a" if params.get("mode") == "append" else "w"
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        with open(path, mode, encoding="utf-8") as f:
            f.write(content)
        
        return {
            "path": params["path"],
            "bytes_written": len(content),
            "mode": params.get("mode", "write"),
        }


class FileListTool(BaseTool):
    """List files in a directory."""
    
    def __init__(self, sandbox_root: str = "/sandbox"):
        schema = ToolSchema(
            tool_id="fs_list_dir",
            name="List Directory",
            description="List files and directories in a path",
            parameters={
                "path": {
                    "type": "string",
                    "description": "Directory path relative to sandbox root",
                    "required": True,
                },
                "recursive": {
                    "type": "boolean",
                    "description": "List recursively",
                    "default": False,
                },
            },
            permissions=[ToolPermission.FS_READ],
            constraints=[
                ToolConstraint("path", "path_prefix", sandbox_root),
            ],
            category="filesystem",
        )
        super().__init__(schema)
        self.sandbox_root = sandbox_root
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        path = os.path.join(self.sandbox_root, params["path"].lstrip("/"))
        recursive = params.get("recursive", False)
        
        if not os.path.exists(path):
            raise FileNotFoundError(f"Directory not found: {params['path']}")
        
        if not os.path.isdir(path):
            raise ValueError(f"Not a directory: {params['path']}")
        
        entries = []
        
        if recursive:
            for root, dirs, files in os.walk(path):
                rel_root = os.path.relpath(root, self.sandbox_root)
                for d in dirs:
                    entries.append({"name": os.path.join(rel_root, d), "type": "directory"})
                for f in files:
                    full_path = os.path.join(root, f)
                    entries.append({
                        "name": os.path.join(rel_root, f),
                        "type": "file",
                        "size": os.path.getsize(full_path),
                    })
        else:
            for name in os.listdir(path):
                full_path = os.path.join(path, name)
                entry = {
                    "name": name,
                    "type": "directory" if os.path.isdir(full_path) else "file",
                }
                if entry["type"] == "file":
                    entry["size"] = os.path.getsize(full_path)
                entries.append(entry)
        
        return {
            "path": params["path"],
            "entries": entries,
            "count": len(entries),
        }


class JSONQueryTool(BaseTool):
    """Query and manipulate JSON data."""
    
    def __init__(self):
        schema = ToolSchema(
            tool_id="json_query",
            name="JSON Query",
            description="Query and manipulate JSON data using JSONPath-like syntax",
            parameters={
                "data": {
                    "type": "object",
                    "description": "JSON data to query",
                    "required": True,
                },
                "query": {
                    "type": "string",
                    "description": "JSONPath query (e.g., '$.items[0].name')",
                    "required": True,
                },
            },
            permissions=[],
            category="data",
        )
        super().__init__(schema)
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        data = params["data"]
        query = params["query"]
        
        parts = query.replace("$", "").split(".")
        result = data
        
        for part in parts:
            if not part:
                continue
            
            if "[" in part:
                key = part.split("[")[0]
                index = int(part.split("[")[1].rstrip("]"))
                if key:
                    result = result[key]
                result = result[index]
            else:
                result = result[part]
        
        return {"query": query, "result": result}


class CalculatorTool(BaseTool):
    """Perform mathematical calculations."""
    
    def __init__(self):
        schema = ToolSchema(
            tool_id="calculator",
            name="Calculator",
            description="Perform safe mathematical calculations",
            parameters={
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate",
                    "required": True,
                },
            },
            permissions=[],
            category="utility",
        )
        super().__init__(schema)
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        expression = params["expression"]
        
        allowed = set("0123456789+-*/().% ")
        if not all(c in allowed for c in expression):
            raise ValueError("Expression contains invalid characters")
        
        result = eval(expression, {"__builtins__": {}}, {})
        
        return {"expression": expression, "result": result}


class DateTimeTool(BaseTool):
    """Get current date/time information."""
    
    def __init__(self):
        schema = ToolSchema(
            tool_id="datetime",
            name="DateTime",
            description="Get current date and time information",
            parameters={
                "format": {
                    "type": "string",
                    "description": "Output format (iso, unix, human)",
                    "default": "iso",
                },
                "timezone": {
                    "type": "string",
                    "description": "Timezone (UTC by default)",
                    "default": "UTC",
                },
            },
            permissions=[],
            category="utility",
        )
        super().__init__(schema)
    
    async def _execute(self, params: Dict[str, Any]) -> Any:
        now = datetime.utcnow()
        fmt = params.get("format", "iso")
        
        if fmt == "unix":
            return {"timestamp": int(now.timestamp()), "format": "unix"}
        elif fmt == "human":
            return {"datetime": now.strftime("%B %d, %Y at %H:%M:%S UTC"), "format": "human"}
        else:
            return {"datetime": now.isoformat() + "Z", "format": "iso"}


def get_builtin_tools(sandbox_root: str = "/sandbox") -> List[BaseTool]:
    """Get all built-in tools."""
    return [
        FileReadTool(sandbox_root),
        FileWriteTool(sandbox_root),
        FileListTool(sandbox_root),
        JSONQueryTool(),
        CalculatorTool(),
        DateTimeTool(),
    ]
