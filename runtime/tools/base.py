from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import json
import re


class ToolPermission(str, Enum):
    FS_READ = "fs:read"
    FS_WRITE = "fs:write"
    NET_HTTP = "net:http"
    NET_SOCKET = "net:socket"
    EXEC_PROCESS = "exec:process"
    ENV_READ = "env:read"
    ENV_WRITE = "env:write"
    MEMORY_READ = "memory:read"
    MEMORY_WRITE = "memory:write"


@dataclass
class ToolConstraint:
    """Defines constraints on tool parameters."""
    param_name: str
    constraint_type: str  # regex, range, enum, path_prefix
    value: Any
    
    def validate(self, param_value: Any) -> bool:
        if self.constraint_type == "regex":
            return bool(re.match(self.value, str(param_value)))
        elif self.constraint_type == "range":
            min_val, max_val = self.value
            return min_val <= param_value <= max_val
        elif self.constraint_type == "enum":
            return param_value in self.value
        elif self.constraint_type == "path_prefix":
            return str(param_value).startswith(self.value)
        return True


@dataclass
class ToolSchema:
    """Schema definition for a tool."""
    tool_id: str
    name: str
    description: str
    parameters: Dict[str, Dict[str, Any]]  # JSON Schema format
    permissions: List[ToolPermission]
    constraints: List[ToolConstraint] = field(default_factory=list)
    version: str = "1.0.0"
    category: str = "general"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool_id": self.tool_id,
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
            "permissions": [p.value for p in self.permissions],
            "version": self.version,
            "category": self.category,
        }
    
    def to_openai_function(self) -> Dict[str, Any]:
        """Convert to OpenAI function calling format."""
        return {
            "name": self.tool_id,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": self.parameters,
                "required": [
                    k for k, v in self.parameters.items()
                    if v.get("required", False)
                ],
            },
        }


@dataclass
class ToolResult:
    """Result of a tool execution."""
    tool_id: str
    success: bool
    output: Any
    error: Optional[str] = None
    execution_time_ms: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseTool(ABC):
    """Abstract base class for all tools."""
    
    def __init__(self, schema: ToolSchema):
        self.schema = schema
        self._execution_count = 0
        self._total_execution_time = 0
    
    @property
    def tool_id(self) -> str:
        return self.schema.tool_id
    
    @property
    def permissions(self) -> List[ToolPermission]:
        return self.schema.permissions
    
    def validate_params(self, params: Dict[str, Any]) -> List[str]:
        """Validate parameters against schema and constraints."""
        errors = []
        
        for key, schema in self.schema.parameters.items():
            if schema.get("required", False) and key not in params:
                errors.append(f"Missing required parameter: {key}")
                continue
            
            if key in params:
                value = params[key]
                expected_type = schema.get("type")
                
                if expected_type == "string" and not isinstance(value, str):
                    errors.append(f"Parameter {key} must be string")
                elif expected_type == "integer" and not isinstance(value, int):
                    errors.append(f"Parameter {key} must be integer")
                elif expected_type == "number" and not isinstance(value, (int, float)):
                    errors.append(f"Parameter {key} must be number")
                elif expected_type == "boolean" and not isinstance(value, bool):
                    errors.append(f"Parameter {key} must be boolean")
                elif expected_type == "array" and not isinstance(value, list):
                    errors.append(f"Parameter {key} must be array")
                elif expected_type == "object" and not isinstance(value, dict):
                    errors.append(f"Parameter {key} must be object")
        
        for constraint in self.schema.constraints:
            if constraint.param_name in params:
                if not constraint.validate(params[constraint.param_name]):
                    errors.append(
                        f"Parameter {constraint.param_name} violates constraint: "
                        f"{constraint.constraint_type}={constraint.value}"
                    )
        
        return errors
    
    async def execute(self, params: Dict[str, Any]) -> ToolResult:
        """Execute the tool with given parameters."""
        start_time = datetime.utcnow()
        
        validation_errors = self.validate_params(params)
        if validation_errors:
            return ToolResult(
                tool_id=self.tool_id,
                success=False,
                output=None,
                error="; ".join(validation_errors),
            )
        
        try:
            output = await self._execute(params)
            
            execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            self._execution_count += 1
            self._total_execution_time += execution_time
            
            return ToolResult(
                tool_id=self.tool_id,
                success=True,
                output=output,
                execution_time_ms=execution_time,
            )
            
        except Exception as e:
            execution_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            return ToolResult(
                tool_id=self.tool_id,
                success=False,
                output=None,
                error=str(e),
                execution_time_ms=execution_time,
            )
    
    @abstractmethod
    async def _execute(self, params: Dict[str, Any]) -> Any:
        """Implementation of tool execution. Override in subclasses."""
        pass
    
    def get_stats(self) -> Dict[str, Any]:
        """Get tool execution statistics."""
        return {
            "tool_id": self.tool_id,
            "execution_count": self._execution_count,
            "total_execution_time_ms": self._total_execution_time,
            "avg_execution_time_ms": (
                self._total_execution_time / self._execution_count
                if self._execution_count > 0 else 0
            ),
        }
