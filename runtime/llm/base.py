"""
Base LLM Provider Interface

Defines the abstract interface for LLM providers with support for:
- Chat completions
- Streaming responses
- Tool/function calling
- Structured JSON output
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import (
    Any,
    AsyncIterator,
    Callable,
    Dict,
    List,
    Optional,
    Union,
)
import json


class MessageRole(str, Enum):
    """Role of a message in conversation."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass
class ToolCall:
    """Represents a tool/function call from the LLM."""
    id: str
    name: str
    arguments: Dict[str, Any]
    
    @classmethod
    def from_dict(cls, data: Dict) -> "ToolCall":
        args = data.get("arguments", {})
        if isinstance(args, str):
            args = json.loads(args)
        return cls(
            id=data.get("id", ""),
            name=data.get("name", data.get("function", {}).get("name", "")),
            arguments=args,
        )
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "arguments": self.arguments,
        }


@dataclass
class ToolResult:
    """Result from executing a tool."""
    tool_call_id: str
    content: str
    is_error: bool = False
    
    def to_message(self) -> "LLMMessage":
        return LLMMessage(
            role=MessageRole.TOOL,
            content=self.content,
            tool_call_id=self.tool_call_id,
        )


@dataclass
class LLMMessage:
    """A message in the conversation."""
    role: MessageRole
    content: Optional[str] = None
    name: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    tool_call_id: Optional[str] = None
    
    def to_dict(self) -> Dict:
        msg = {"role": self.role.value}
        if self.content is not None:
            msg["content"] = self.content
        if self.name:
            msg["name"] = self.name
        if self.tool_calls:
            msg["tool_calls"] = [tc.to_dict() for tc in self.tool_calls]
        if self.tool_call_id:
            msg["tool_call_id"] = self.tool_call_id
        return msg
    
    @classmethod
    def system(cls, content: str) -> "LLMMessage":
        return cls(role=MessageRole.SYSTEM, content=content)
    
    @classmethod
    def user(cls, content: str) -> "LLMMessage":
        return cls(role=MessageRole.USER, content=content)
    
    @classmethod
    def assistant(cls, content: str, tool_calls: List[ToolCall] = None) -> "LLMMessage":
        return cls(role=MessageRole.ASSISTANT, content=content, tool_calls=tool_calls)
    
    @classmethod
    def tool(cls, tool_call_id: str, content: str) -> "LLMMessage":
        return cls(role=MessageRole.TOOL, content=content, tool_call_id=tool_call_id)


@dataclass
class LLMConfig:
    """Configuration for LLM requests."""
    model: str = "mistral-large-latest"
    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 1.0
    stop: Optional[List[str]] = None
    presence_penalty: float = 0.0
    frequency_penalty: float = 0.0
    
    # Tool calling
    tools: Optional[List[Dict]] = None
    tool_choice: Optional[Union[str, Dict]] = None
    
    # Structured output
    response_format: Optional[Dict] = None
    
    # Provider-specific
    safe_mode: bool = False
    random_seed: Optional[int] = None
    
    def to_dict(self) -> Dict:
        config = {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
        }
        if self.stop:
            config["stop"] = self.stop
        if self.tools:
            config["tools"] = self.tools
        if self.tool_choice:
            config["tool_choice"] = self.tool_choice
        if self.response_format:
            config["response_format"] = self.response_format
        if self.random_seed:
            config["random_seed"] = self.random_seed
        return config


@dataclass
class LLMUsage:
    """Token usage statistics."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class LLMResponse:
    """Response from an LLM request."""
    content: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    finish_reason: str = "stop"
    usage: LLMUsage = field(default_factory=LLMUsage)
    model: str = ""
    raw_response: Optional[Dict] = None
    
    @property
    def has_tool_calls(self) -> bool:
        return bool(self.tool_calls)
    
    def to_message(self) -> LLMMessage:
        return LLMMessage(
            role=MessageRole.ASSISTANT,
            content=self.content,
            tool_calls=self.tool_calls,
        )


@dataclass
class StreamChunk:
    """A chunk from a streaming response."""
    content: Optional[str] = None
    tool_calls: Optional[List[ToolCall]] = None
    finish_reason: Optional[str] = None
    is_final: bool = False


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, api_key: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.base_url = base_url
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the provider name."""
        pass
    
    @property
    @abstractmethod
    def default_model(self) -> str:
        """Return the default model for this provider."""
        pass
    
    @abstractmethod
    async def complete(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        """Generate a completion for the given messages."""
        pass
    
    @abstractmethod
    async def stream(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
    ) -> AsyncIterator[StreamChunk]:
        """Stream a completion for the given messages."""
        pass
    
    def format_tools(self, tools: List[Dict]) -> List[Dict]:
        """Format tools for this provider's API."""
        return tools
    
    async def complete_with_tools(
        self,
        messages: List[LLMMessage],
        tools: List[Dict],
        tool_executor: Callable[[ToolCall], ToolResult],
        config: Optional[LLMConfig] = None,
        max_iterations: int = 10,
    ) -> LLMResponse:
        """
        Complete with automatic tool execution loop.
        
        Continues calling tools until the model returns a final response
        or max_iterations is reached.
        """
        config = config or LLMConfig()
        config.tools = self.format_tools(tools)
        
        conversation = list(messages)
        
        for _ in range(max_iterations):
            response = await self.complete(conversation, config)
            
            if not response.has_tool_calls:
                return response
            
            conversation.append(response.to_message())
            
            for tool_call in response.tool_calls:
                result = await tool_executor(tool_call)
                conversation.append(result.to_message())
        
        return response
    
    async def json_complete(
        self,
        messages: List[LLMMessage],
        schema: Optional[Dict] = None,
        config: Optional[LLMConfig] = None,
    ) -> Dict:
        """Generate a JSON response, optionally conforming to a schema."""
        config = config or LLMConfig()
        config.response_format = {"type": "json_object"}
        
        if schema:
            schema_instruction = f"\n\nRespond with JSON matching this schema:\n```json\n{json.dumps(schema, indent=2)}\n```"
            if messages and messages[-1].role == MessageRole.USER:
                messages[-1].content += schema_instruction
            else:
                messages.append(LLMMessage.user(schema_instruction))
        
        response = await self.complete(messages, config)
        
        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON", "raw": response.content}
