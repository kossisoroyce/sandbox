from typing import Dict, Any, List, Optional
import json
import re

from .base import (
    BaseAgent,
    Observation,
    Thought,
    Plan,
    Action,
    ActionResult,
    Reflection,
)


class ReActAgent(BaseAgent):
    """
    ReAct (Reasoning + Acting) Agent Implementation.
    
    Follows the ReAct paradigm: Thought -> Action -> Observation loop.
    Reference: https://arxiv.org/abs/2210.03629
    """
    
    REACT_PROMPT = """You are an AI agent using the ReAct (Reasoning + Acting) framework.

Your goal: {goal}

Available tools: {tools}

For each step, you must output in this exact format:
Thought: <your reasoning about what to do next>
Action: <tool_name>
Action Input: <JSON parameters for the tool>

OR if the task is complete:
Thought: <your final reasoning>
Final Answer: <your final response>

Previous steps:
{history}

Current observation: {observation}

Now provide your next step:"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_iterations = kwargs.get("max_iterations", 10)
    
    async def observe(self, observation: Observation) -> Thought:
        """Process observation and generate initial thought."""
        return Thought(
            content=f"Received observation: {json.dumps(observation.data)[:500]}",
            reasoning="Processing new observation from environment",
            tokens_used=0,
        )
    
    async def think(self, context: Dict[str, Any]) -> Thought:
        """Generate ReAct-style thought."""
        prompt = self.REACT_PROMPT.format(
            goal=context.get("goal", ""),
            tools=", ".join(self.tools),
            history=self._format_history(context.get("history", {})),
            observation=json.dumps(context.get("observation", {}).data if context.get("observation") else {}),
        )
        
        response = await self._call_llm(prompt)
        
        thought_match = re.search(r"Thought:\s*(.+?)(?=Action:|Final Answer:|$)", response, re.DOTALL)
        thought_content = thought_match.group(1).strip() if thought_match else response
        
        return Thought(
            content=thought_content,
            reasoning=response,
            tokens_used=len(response.split()) * 2,
            metadata={"raw_response": response},
        )
    
    async def plan(self, thought: Thought) -> Plan:
        """Extract plan from ReAct thought."""
        response = thought.metadata.get("raw_response", "")
        
        if "Final Answer:" in response:
            return Plan(
                steps=["complete"],
                reasoning="Task completed",
                is_complete=True,
            )
        
        action_match = re.search(r"Action:\s*(\w+)", response)
        if action_match:
            return Plan(
                steps=[action_match.group(1)],
                reasoning=thought.content,
            )
        
        return Plan(
            steps=["think"],
            reasoning="No clear action identified, need more reasoning",
        )
    
    async def act(self, plan: Plan, available_tools: List[str]) -> Action:
        """Select action based on ReAct output."""
        if not self.state or not self.state.thoughts:
            return Action(tool_name="noop", parameters={}, reasoning="No context")
        
        last_thought = self.state.thoughts[-1]
        response = last_thought.metadata.get("raw_response", "")
        
        action_match = re.search(r"Action:\s*(\w+)", response)
        input_match = re.search(r"Action Input:\s*(.+?)(?=Thought:|Action:|$)", response, re.DOTALL)
        
        tool_name = action_match.group(1) if action_match else "noop"
        
        parameters = {}
        if input_match:
            try:
                parameters = json.loads(input_match.group(1).strip())
            except json.JSONDecodeError:
                parameters = {"input": input_match.group(1).strip()}
        
        if tool_name not in available_tools and tool_name != "noop":
            tool_name = "noop"
            parameters = {"error": f"Tool '{tool_name}' not available"}
        
        return Action(
            tool_name=tool_name,
            parameters=parameters,
            reasoning=last_thought.content,
        )
    
    async def reflect(self, result: ActionResult) -> Reflection:
        """Reflect on action result."""
        if result.success:
            return Reflection(
                insight=f"Action succeeded with output: {str(result.output)[:200]}",
                outcome_assessment="Action completed successfully",
                lessons_learned=["Action was effective"],
                should_replan=False,
            )
        else:
            return Reflection(
                insight=f"Action failed: {result.error}",
                outcome_assessment="Action failed, may need to try different approach",
                lessons_learned=[f"Avoid: {result.error}"],
                should_replan=True,
            )
    
    async def _call_llm(self, prompt: str) -> str:
        """Call the language model. Override for actual LLM integration."""
        return f"""Thought: I need to analyze the current state and determine the next action.
Action: noop
Action Input: {{"reason": "Simulated response - integrate actual LLM"}}"""
    
    def _format_history(self, history: Dict[str, Any]) -> str:
        """Format history for prompt."""
        lines = []
        
        thoughts = history.get("recent_thoughts", [])
        actions = history.get("recent_actions", [])
        results = history.get("recent_results", [])
        
        for i, (t, a, r) in enumerate(zip(thoughts, actions, results)):
            lines.append(f"Step {i+1}:")
            lines.append(f"  Thought: {t}")
            lines.append(f"  Action: {a.get('tool', 'none')}")
            lines.append(f"  Result: {'Success' if r.get('success') else 'Failed'}")
        
        return "\n".join(lines) if lines else "No previous steps"
