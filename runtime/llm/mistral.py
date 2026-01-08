"""
Mistral AI Provider Implementation

Supports:
- Chat completions with mistral-large, mistral-medium, mistral-small
- Streaming responses
- Tool/function calling
- JSON mode
"""

import asyncio
import json
import os
from typing import AsyncIterator, Dict, List, Optional
import httpx

from .base import (
    LLMProvider,
    LLMConfig,
    LLMMessage,
    LLMResponse,
    LLMUsage,
    StreamChunk,
    ToolCall,
    MessageRole,
)


class MistralProvider(LLMProvider):
    """Mistral AI LLM Provider."""
    
    MISTRAL_API_URL = "https://api.mistral.ai/v1"
    
    MODELS = {
        "mistral-large-latest": "mistral-large-latest",
        "mistral-large": "mistral-large-latest",
        "mistral-medium": "mistral-medium-latest",
        "mistral-small": "mistral-small-latest",
        "mistral-tiny": "open-mistral-7b",
        "codestral": "codestral-latest",
        "mistral-embed": "mistral-embed",
        "open-mistral-7b": "open-mistral-7b",
        "open-mixtral-8x7b": "open-mixtral-8x7b",
        "open-mixtral-8x22b": "open-mixtral-8x22b",
    }
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = 120.0,
    ):
        api_key = api_key or os.environ.get("MISTRAL_API_KEY", "")
        base_url = base_url or self.MISTRAL_API_URL
        super().__init__(api_key, base_url)
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    def provider_name(self) -> str:
        return "mistral"
    
    @property
    def default_model(self) -> str:
        return "mistral-large-latest"
    
    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=self.timeout,
            )
        return self._client
    
    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None
    
    def _resolve_model(self, model: str) -> str:
        return self.MODELS.get(model, model)
    
    def _format_message(self, msg: LLMMessage) -> Dict:
        """Format a message for Mistral API."""
        formatted = {"role": msg.role.value}
        
        if msg.content is not None:
            formatted["content"] = msg.content
        
        if msg.tool_calls:
            formatted["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.name,
                        "arguments": json.dumps(tc.arguments),
                    },
                }
                for tc in msg.tool_calls
            ]
        
        if msg.tool_call_id:
            formatted["tool_call_id"] = msg.tool_call_id
        
        if msg.name:
            formatted["name"] = msg.name
        
        return formatted
    
    def format_tools(self, tools: List[Dict]) -> List[Dict]:
        """Format tools for Mistral API."""
        formatted = []
        for tool in tools:
            if "function" in tool:
                formatted.append(tool)
            else:
                formatted.append({
                    "type": "function",
                    "function": {
                        "name": tool.get("name", tool.get("tool_id", "")),
                        "description": tool.get("description", ""),
                        "parameters": tool.get("parameters", {"type": "object", "properties": {}}),
                    },
                })
        return formatted
    
    def _parse_tool_calls(self, raw_tool_calls: List[Dict]) -> List[ToolCall]:
        """Parse tool calls from Mistral response."""
        tool_calls = []
        for tc in raw_tool_calls:
            func = tc.get("function", {})
            args = func.get("arguments", "{}")
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {}
            
            tool_calls.append(ToolCall(
                id=tc.get("id", ""),
                name=func.get("name", ""),
                arguments=args,
            ))
        return tool_calls
    
    async def complete(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        """Generate a completion using Mistral API."""
        config = config or LLMConfig()
        client = await self._get_client()
        
        payload = {
            "model": self._resolve_model(config.model),
            "messages": [self._format_message(m) for m in messages],
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "top_p": config.top_p,
        }
        
        if config.tools:
            payload["tools"] = self.format_tools(config.tools)
            if config.tool_choice:
                payload["tool_choice"] = config.tool_choice
        
        if config.response_format:
            payload["response_format"] = config.response_format
        
        if config.random_seed is not None:
            payload["random_seed"] = config.random_seed
        
        if config.safe_mode:
            payload["safe_mode"] = True
        
        response = await client.post("/chat/completions", json=payload)
        response.raise_for_status()
        data = response.json()
        
        choice = data["choices"][0]
        message = choice["message"]
        
        tool_calls = None
        if "tool_calls" in message and message["tool_calls"]:
            tool_calls = self._parse_tool_calls(message["tool_calls"])
        
        usage_data = data.get("usage", {})
        usage = LLMUsage(
            prompt_tokens=usage_data.get("prompt_tokens", 0),
            completion_tokens=usage_data.get("completion_tokens", 0),
            total_tokens=usage_data.get("total_tokens", 0),
        )
        
        return LLMResponse(
            content=message.get("content"),
            tool_calls=tool_calls,
            finish_reason=choice.get("finish_reason", "stop"),
            usage=usage,
            model=data.get("model", config.model),
            raw_response=data,
        )
    
    async def stream(
        self,
        messages: List[LLMMessage],
        config: Optional[LLMConfig] = None,
    ) -> AsyncIterator[StreamChunk]:
        """Stream a completion from Mistral API."""
        config = config or LLMConfig()
        client = await self._get_client()
        
        payload = {
            "model": self._resolve_model(config.model),
            "messages": [self._format_message(m) for m in messages],
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "top_p": config.top_p,
            "stream": True,
        }
        
        if config.tools:
            payload["tools"] = self.format_tools(config.tools)
        
        if config.random_seed is not None:
            payload["random_seed"] = config.random_seed
        
        async with client.stream("POST", "/chat/completions", json=payload) as response:
            response.raise_for_status()
            
            buffer = ""
            async for line in response.aiter_lines():
                if not line or not line.startswith("data: "):
                    continue
                
                data_str = line[6:]
                if data_str == "[DONE]":
                    yield StreamChunk(is_final=True)
                    break
                
                try:
                    data = json.loads(data_str)
                    choice = data["choices"][0]
                    delta = choice.get("delta", {})
                    
                    content = delta.get("content")
                    finish_reason = choice.get("finish_reason")
                    
                    tool_calls = None
                    if "tool_calls" in delta:
                        tool_calls = self._parse_tool_calls(delta["tool_calls"])
                    
                    yield StreamChunk(
                        content=content,
                        tool_calls=tool_calls,
                        finish_reason=finish_reason,
                        is_final=finish_reason is not None,
                    )
                except json.JSONDecodeError:
                    continue
    
    async def embed(
        self,
        texts: List[str],
        model: str = "mistral-embed",
    ) -> List[List[float]]:
        """Generate embeddings for the given texts."""
        client = await self._get_client()
        
        payload = {
            "model": model,
            "input": texts,
        }
        
        response = await client.post("/embeddings", json=payload)
        response.raise_for_status()
        data = response.json()
        
        embeddings = [item["embedding"] for item in data["data"]]
        return embeddings
    
    async def generate_code(
        self,
        prompt: str,
        suffix: Optional[str] = None,
        model: str = "codestral-latest",
        max_tokens: int = 2048,
        temperature: float = 0.2,
    ) -> str:
        """Generate code using Codestral (fill-in-the-middle)."""
        client = await self._get_client()
        
        payload = {
            "model": model,
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        
        if suffix:
            payload["suffix"] = suffix
        
        response = await client.post("/fim/completions", json=payload)
        response.raise_for_status()
        data = response.json()
        
        return data["choices"][0]["message"]["content"]


class MistralAgentAdapter:
    """
    Adapter for using Mistral with SBaaS agents.
    
    Handles:
    - System prompt formatting
    - Tool schema conversion
    - Reasoning extraction
    - Response parsing for ReAct/Planner patterns
    """
    
    def __init__(
        self,
        provider: MistralProvider,
        model: str = "mistral-large-latest",
    ):
        self.provider = provider
        self.model = model
    
    async def reason(
        self,
        goal: str,
        observations: List[Dict],
        history: List[Dict],
        tools: List[Dict],
        system_prompt: Optional[str] = None,
    ) -> Dict:
        """
        Generate reasoning for an agent step.
        
        Returns a dict with:
        - thought: The agent's reasoning
        - action: The action to take (or None if done)
        - action_input: Parameters for the action
        - is_complete: Whether the goal is achieved
        """
        default_system = """You are an autonomous AI agent operating in a sandboxed environment.
Your goal is to achieve the objective through careful reasoning and action.

For each step:
1. OBSERVE: Analyze the current state and any new information
2. THINK: Reason about what you know and what you need to do
3. PLAN: Decide on the next action
4. ACT: Execute the action using available tools

Respond in this exact format:
Thought: [Your reasoning about the current situation]
Action: [The tool name to use, or "finish" if the goal is complete]
Action Input: [JSON parameters for the tool, or final answer if finishing]

Available tools: {tools}

Current goal: {goal}"""
        
        system = system_prompt or default_system
        system = system.format(
            tools=", ".join(t.get("name", t.get("tool_id", "")) for t in tools),
            goal=goal,
        )
        
        messages = [LLMMessage.system(system)]
        
        for h in history[-10:]:
            if h.get("role") == "assistant":
                messages.append(LLMMessage.assistant(h.get("content", "")))
            elif h.get("role") == "tool":
                messages.append(LLMMessage.user(f"Tool result: {h.get('content', '')}"))
            else:
                messages.append(LLMMessage.user(h.get("content", "")))
        
        current_state = "Current observations:\n"
        for obs in observations[-5:]:
            current_state += f"- {json.dumps(obs)}\n"
        messages.append(LLMMessage.user(current_state))
        
        config = LLMConfig(
            model=self.model,
            temperature=0.3,
            max_tokens=1024,
        )
        
        response = await self.provider.complete(messages, config)
        
        return self._parse_react_response(response.content)
    
    def _parse_react_response(self, content: str) -> Dict:
        """Parse a ReAct-style response."""
        result = {
            "thought": "",
            "action": None,
            "action_input": {},
            "is_complete": False,
            "raw": content,
        }
        
        lines = content.strip().split("\n")
        current_section = None
        
        for line in lines:
            line_lower = line.lower()
            
            if line_lower.startswith("thought:"):
                current_section = "thought"
                result["thought"] = line.split(":", 1)[1].strip()
            elif line_lower.startswith("action:"):
                current_section = "action"
                action = line.split(":", 1)[1].strip()
                result["action"] = action
                if action.lower() == "finish":
                    result["is_complete"] = True
            elif line_lower.startswith("action input:"):
                current_section = "action_input"
                input_str = line.split(":", 1)[1].strip()
                try:
                    result["action_input"] = json.loads(input_str)
                except json.JSONDecodeError:
                    result["action_input"] = {"raw": input_str}
            elif current_section == "thought":
                result["thought"] += " " + line.strip()
            elif current_section == "action_input":
                try:
                    result["action_input"] = json.loads(line.strip())
                except json.JSONDecodeError:
                    pass
        
        return result
    
    async def plan(
        self,
        goal: str,
        context: Dict,
        available_actions: List[str],
    ) -> List[str]:
        """Generate a multi-step plan for achieving a goal."""
        system = """You are a planning agent. Given a goal and context, create a detailed step-by-step plan.

Each step should be:
1. Specific and actionable
2. Achievable with the available actions
3. Ordered logically

Respond with a JSON array of step descriptions.

Available actions: {actions}"""
        
        messages = [
            LLMMessage.system(system.format(actions=", ".join(available_actions))),
            LLMMessage.user(f"Goal: {goal}\n\nContext: {json.dumps(context)}"),
        ]
        
        config = LLMConfig(
            model=self.model,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        
        response = await self.provider.complete(messages, config)
        
        try:
            data = json.loads(response.content)
            if isinstance(data, list):
                return data
            return data.get("steps", data.get("plan", []))
        except json.JSONDecodeError:
            return [goal]
    
    async def reflect(
        self,
        goal: str,
        action: str,
        result: Dict,
        history: List[Dict],
    ) -> Dict:
        """Reflect on an action result and determine next steps."""
        system = """You are a reflective agent analyzing the outcome of an action.

Evaluate:
1. Was the action successful?
2. Did it make progress toward the goal?
3. What did we learn?
4. Should we adjust our approach?

Respond with JSON:
{
    "success_assessment": "description of what worked/failed",
    "progress_toward_goal": 0.0 to 1.0,
    "learnings": ["key insight 1", "key insight 2"],
    "should_replan": true/false,
    "next_focus": "what to focus on next"
}"""
        
        messages = [
            LLMMessage.system(system),
            LLMMessage.user(f"""Goal: {goal}
Action taken: {action}
Result: {json.dumps(result)}
Previous steps: {len(history)}"""),
        ]
        
        config = LLMConfig(
            model=self.model,
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        
        response = await self.provider.complete(messages, config)
        
        try:
            return json.loads(response.content)
        except json.JSONDecodeError:
            return {
                "success_assessment": "Unable to parse reflection",
                "progress_toward_goal": 0.5,
                "learnings": [],
                "should_replan": False,
                "next_focus": "Continue with current approach",
            }
