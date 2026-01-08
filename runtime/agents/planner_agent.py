from typing import Dict, Any, List, Optional
import json

from .base import (
    BaseAgent,
    Observation,
    Thought,
    Plan,
    Action,
    ActionResult,
    Reflection,
)


class PlannerAgent(BaseAgent):
    """
    Plan-and-Execute Agent Implementation.
    
    Creates a comprehensive plan upfront and executes step by step.
    Better for tasks that require structured, multi-step execution.
    """
    
    PLANNING_PROMPT = """You are a planning agent. Create a detailed step-by-step plan to achieve the goal.

Goal: {goal}

Available tools: {tools}

Current state: {state}

Create a plan with specific, actionable steps. Output as JSON:
{{
    "reasoning": "Why this plan will achieve the goal",
    "steps": [
        "Step 1: description",
        "Step 2: description",
        ...
    ]
}}"""

    EXECUTION_PROMPT = """Execute the current step of the plan.

Goal: {goal}
Current step: {current_step}
Previous results: {results}

Available tools: {tools}

Select the best tool and parameters. Output as JSON:
{{
    "tool": "tool_name",
    "parameters": {{}},
    "reasoning": "Why this action achieves the current step"
}}"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.replan_threshold = kwargs.get("replan_threshold", 3)
        self.consecutive_failures = 0
    
    async def observe(self, observation: Observation) -> Thought:
        """Process observation."""
        return Thought(
            content=f"Observed: {json.dumps(observation.data)[:300]}",
            reasoning="Processing environment observation",
            tokens_used=0,
        )
    
    async def think(self, context: Dict[str, Any]) -> Thought:
        """Analyze current situation."""
        goal = context.get("goal", "")
        history = context.get("history", {})
        
        analysis = []
        
        if self.state and self.state.current_plan:
            remaining = self.state.current_plan.remaining_steps()
            analysis.append(f"Plan progress: step {self.state.current_plan.current_step}/{len(self.state.current_plan.steps)}")
            if remaining:
                analysis.append(f"Next: {remaining[0]}")
        
        recent_results = history.get("recent_results", [])
        if recent_results:
            success_rate = sum(1 for r in recent_results if r.get("success")) / len(recent_results)
            analysis.append(f"Recent success rate: {success_rate:.0%}")
        
        return Thought(
            content="\n".join(analysis) if analysis else "Initial analysis needed",
            reasoning="Analyzing current state and progress",
            tokens_used=50,
            metadata={"context": context},
        )
    
    async def plan(self, thought: Thought) -> Plan:
        """Create or update the execution plan."""
        context = thought.metadata.get("context", {})
        goal = context.get("goal", self.state.goal if self.state else "")
        
        prompt = self.PLANNING_PROMPT.format(
            goal=goal,
            tools=", ".join(self.tools),
            state=json.dumps(context.get("history", {})),
        )
        
        response = await self._call_planner(prompt)
        
        try:
            plan_data = json.loads(response)
            steps = plan_data.get("steps", ["Analyze situation", "Take action", "Verify result"])
            reasoning = plan_data.get("reasoning", "")
        except json.JSONDecodeError:
            steps = ["Analyze the goal", "Identify required actions", "Execute and verify"]
            reasoning = "Default plan due to parsing error"
        
        return Plan(
            steps=steps,
            reasoning=reasoning,
            current_step=0,
        )
    
    async def act(self, plan: Plan, available_tools: List[str]) -> Action:
        """Execute current plan step."""
        current_step = plan.next_step()
        
        if not current_step or current_step == "complete":
            return Action(
                tool_name="complete",
                parameters={"status": "Plan completed"},
                reasoning="All plan steps executed",
            )
        
        prompt = self.EXECUTION_PROMPT.format(
            goal=self.state.goal if self.state else "",
            current_step=current_step,
            results=json.dumps([
                {"success": r.success, "output": str(r.output)[:100]}
                for r in (self.state.results[-3:] if self.state else [])
            ]),
            tools=", ".join(available_tools),
        )
        
        response = await self._call_executor(prompt)
        
        try:
            action_data = json.loads(response)
            tool_name = action_data.get("tool", "noop")
            parameters = action_data.get("parameters", {})
            reasoning = action_data.get("reasoning", current_step)
        except json.JSONDecodeError:
            tool_name = "noop"
            parameters = {"step": current_step}
            reasoning = f"Executing: {current_step}"
        
        if tool_name not in available_tools:
            tool_name = available_tools[0] if available_tools else "noop"
        
        return Action(
            tool_name=tool_name,
            parameters=parameters,
            reasoning=reasoning,
        )
    
    async def reflect(self, result: ActionResult) -> Reflection:
        """Reflect on action result and decide if replanning needed."""
        if result.success:
            self.consecutive_failures = 0
            
            if self.state and self.state.current_plan:
                remaining = len(self.state.current_plan.remaining_steps())
                if remaining == 0:
                    return Reflection(
                        insight="Plan completed successfully",
                        outcome_assessment="Goal achieved - all steps completed",
                        lessons_learned=["Plan was effective"],
                        should_replan=False,
                    )
            
            return Reflection(
                insight=f"Step succeeded: {str(result.output)[:150]}",
                outcome_assessment="Making progress on plan",
                lessons_learned=["Current approach is working"],
                should_replan=False,
            )
        else:
            self.consecutive_failures += 1
            
            should_replan = self.consecutive_failures >= self.replan_threshold
            
            return Reflection(
                insight=f"Step failed: {result.error}",
                outcome_assessment="Encountered obstacle" + (" - replanning needed" if should_replan else ""),
                lessons_learned=[f"Failed approach: {result.error}"],
                should_replan=should_replan,
            )
    
    async def _call_planner(self, prompt: str) -> str:
        """Call LLM for planning. Override for actual integration."""
        return json.dumps({
            "reasoning": "Simulated planning response",
            "steps": [
                "Step 1: Analyze the requirements",
                "Step 2: Gather necessary information",
                "Step 3: Execute primary action",
                "Step 4: Verify results",
            ]
        })
    
    async def _call_executor(self, prompt: str) -> str:
        """Call LLM for execution. Override for actual integration."""
        return json.dumps({
            "tool": "noop",
            "parameters": {"reason": "Simulated execution"},
            "reasoning": "Simulated executor response"
        })
