"""
Agent Executor

Orchestrates the full agent execution loop with:
- LLM-powered reasoning
- Tool execution with policy enforcement
- Memory management
- Environment interaction
- Observability integration
"""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
import uuid

from .agents.base import BaseAgent, AgentState, Observation, Action, ActionResult
from .llm import LLMManager, MistralProvider, LLMMessage, LLMConfig
from .llm.mistral import MistralAgentAdapter
from .memory import MemoryManager, MemoryConfig, MemoryLayer
from .tools import ToolExecutor, PolicyContext
from .environments.base import BaseEnvironment, EnvironmentAction

logger = logging.getLogger(__name__)


@dataclass
class ExecutionConfig:
    """Configuration for agent execution."""
    max_steps: int = 100
    max_tokens: int = 100000
    step_timeout: float = 60.0
    total_timeout: float = 3600.0
    enable_memory: bool = True
    enable_tracing: bool = True
    llm_model: str = "mistral-large-latest"
    temperature: float = 0.3


@dataclass
class ExecutionResult:
    """Result of an agent execution run."""
    run_id: str
    status: str
    steps_completed: int
    total_tokens: int
    goal_achieved: bool
    final_output: Optional[str] = None
    error: Optional[str] = None
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    trace: List[Dict] = field(default_factory=list)


@dataclass  
class StepResult:
    """Result of a single execution step."""
    step_number: int
    phase: str
    thought: Optional[str] = None
    action: Optional[str] = None
    action_input: Optional[Dict] = None
    action_output: Optional[Dict] = None
    error: Optional[str] = None
    tokens_used: int = 0
    duration_ms: float = 0


class AgentExecutor:
    """
    Executes agent runs with full integration of:
    - LLM reasoning (Mistral)
    - Tool execution with policies
    - Memory management
    - Environment interaction
    - Tracing and observability
    """
    
    def __init__(
        self,
        llm_manager: Optional[LLMManager] = None,
        tool_executor: Optional[ToolExecutor] = None,
        memory_manager: Optional[MemoryManager] = None,
    ):
        self.llm_manager = llm_manager or LLMManager()
        self.tool_executor = tool_executor or ToolExecutor()
        self.memory_manager = memory_manager
        
        self._adapter: Optional[MistralAgentAdapter] = None
    
    def _get_adapter(self) -> MistralAgentAdapter:
        if self._adapter is None:
            provider = self.llm_manager.get_provider("mistral")
            self._adapter = MistralAgentAdapter(provider)
        return self._adapter
    
    async def execute(
        self,
        agent: BaseAgent,
        environment: BaseEnvironment,
        goal: str,
        config: Optional[ExecutionConfig] = None,
        context: Optional[Dict] = None,
    ) -> ExecutionResult:
        """
        Execute a full agent run.
        
        Args:
            agent: The agent to execute
            environment: The environment to interact with
            goal: The goal to achieve
            config: Execution configuration
            context: Additional context for the agent
        
        Returns:
            ExecutionResult with full trace
        """
        config = config or ExecutionConfig()
        run_id = f"run_{uuid.uuid4().hex[:12]}"
        
        result = ExecutionResult(
            run_id=run_id,
            status="running",
            steps_completed=0,
            total_tokens=0,
            goal_achieved=False,
        )
        
        try:
            agent.initialize(goal)
            
            if not environment._initialized:
                environment.initialize()
            
            if self.memory_manager:
                await self.memory_manager.add(
                    content=f"Goal: {goal}",
                    layer=MemoryLayer.WORKING,
                    tags=["goal"],
                )
            
            adapter = self._get_adapter()
            
            policy_context = PolicyContext(
                user_id=context.get("user_id", "system") if context else "system",
                org_id=context.get("org_id", "default") if context else "default",
                sandbox_id=context.get("sandbox_id", run_id) if context else run_id,
                run_id=run_id,
                step_number=0,
            )
            
            available_tools = list(self.tool_executor.list_tools())
            env_actions = list(environment.get_valid_actions())
            all_actions = available_tools + env_actions
            
            tool_schemas = [
                self.tool_executor.get_tool(t).schema.to_dict()
                for t in available_tools
                if self.tool_executor.get_tool(t)
            ]
            
            history = []
            observations = []
            
            for step in range(config.max_steps):
                if result.total_tokens >= config.max_tokens:
                    result.status = "token_limit"
                    break
                
                step_start = datetime.now()
                policy_context.step_number = step
                
                env_obs = environment.observe()
                observations.append(env_obs.to_dict())
                
                reasoning = await adapter.reason(
                    goal=goal,
                    observations=observations[-5:],
                    history=history[-10:],
                    tools=tool_schemas,
                )
                
                step_result = StepResult(
                    step_number=step,
                    phase="reason",
                    thought=reasoning.get("thought"),
                    action=reasoning.get("action"),
                    action_input=reasoning.get("action_input"),
                )
                
                history.append({
                    "role": "assistant",
                    "content": f"Thought: {reasoning.get('thought')}\nAction: {reasoning.get('action')}",
                })
                
                if reasoning.get("is_complete"):
                    result.goal_achieved = True
                    result.final_output = reasoning.get("action_input", {}).get("raw", str(reasoning.get("action_input")))
                    result.status = "completed"
                    result.trace.append(self._step_to_dict(step_result))
                    break
                
                action_name = reasoning.get("action")
                action_input = reasoning.get("action_input", {})
                
                if action_name in available_tools:
                    tool_result = await self.tool_executor.execute(
                        action_name,
                        action_input,
                        policy_context,
                    )
                    step_result.action_output = {
                        "success": tool_result.success,
                        "output": tool_result.output,
                        "error": tool_result.error,
                    }
                    
                    history.append({
                        "role": "tool",
                        "content": str(tool_result.output) if tool_result.success else tool_result.error,
                    })
                
                elif action_name in env_actions:
                    env_action = EnvironmentAction(
                        action_type=action_name,
                        parameters=action_input,
                    )
                    outcome = environment.apply(env_action)
                    step_result.action_output = outcome.to_dict()
                    
                    history.append({
                        "role": "tool",
                        "content": str(outcome.effects) if outcome.success else outcome.error,
                    })
                
                else:
                    step_result.error = f"Unknown action: {action_name}"
                    history.append({
                        "role": "tool",
                        "content": f"Error: Unknown action {action_name}",
                    })
                
                if self.memory_manager:
                    await self.memory_manager.add(
                        content=f"Step {step}: {action_name} -> {step_result.action_output}",
                        layer=MemoryLayer.EPISODIC,
                        tags=["step", action_name],
                    )
                
                step_result.duration_ms = (datetime.now() - step_start).total_seconds() * 1000
                result.trace.append(self._step_to_dict(step_result))
                result.steps_completed = step + 1
            
            if result.status == "running":
                result.status = "max_steps"
            
        except asyncio.TimeoutError:
            result.status = "timeout"
            result.error = "Execution timed out"
        except Exception as e:
            result.status = "error"
            result.error = str(e)
            logger.exception(f"Execution error in run {run_id}")
        
        result.completed_at = datetime.now().isoformat()
        return result
    
    def _step_to_dict(self, step: StepResult) -> Dict:
        return {
            "step": step.step_number,
            "phase": step.phase,
            "thought": step.thought,
            "action": step.action,
            "action_input": step.action_input,
            "action_output": step.action_output,
            "error": step.error,
            "tokens": step.tokens_used,
            "duration_ms": step.duration_ms,
        }
    
    async def execute_single_step(
        self,
        agent: BaseAgent,
        environment: BaseEnvironment,
        context: Dict,
    ) -> StepResult:
        """Execute a single step for interactive/streaming mode."""
        adapter = self._get_adapter()
        
        env_obs = environment.observe()
        
        reasoning = await adapter.reason(
            goal=agent.state.goal,
            observations=[env_obs.to_dict()],
            history=[],
            tools=[],
        )
        
        return StepResult(
            step_number=agent.state.step_count,
            phase="reason",
            thought=reasoning.get("thought"),
            action=reasoning.get("action"),
            action_input=reasoning.get("action_input"),
        )


async def run_agent(
    goal: str,
    environment_type: str = "banking",
    agent_type: str = "react",
    max_steps: int = 20,
) -> ExecutionResult:
    """
    Convenience function to run an agent with minimal setup.
    
    Args:
        goal: The goal for the agent
        environment_type: Type of environment (banking, healthcare, etc.)
        agent_type: Type of agent (react, planner, graph)
        max_steps: Maximum execution steps
    
    Returns:
        ExecutionResult
    """
    from .agents import ReActAgent, PlannerAgent, GraphAgent
    from .environments.templates import AVAILABLE_TEMPLATES
    from .tools import get_builtin_tools
    
    env_class = AVAILABLE_TEMPLATES.get(environment_type)
    if not env_class:
        raise ValueError(f"Unknown environment: {environment_type}")
    
    environment = env_class()
    environment.initialize()
    
    if agent_type == "react":
        agent = ReActAgent(agent_id="executor_agent")
    elif agent_type == "planner":
        agent = PlannerAgent(agent_id="executor_agent")
    elif agent_type == "graph":
        agent = GraphAgent(agent_id="executor_agent")
    else:
        raise ValueError(f"Unknown agent type: {agent_type}")
    
    tool_executor = ToolExecutor()
    for tool in get_builtin_tools("/sandbox"):
        tool_executor.register_tool(tool)
    
    executor = AgentExecutor(
        tool_executor=tool_executor,
        memory_manager=MemoryManager(),
    )
    
    config = ExecutionConfig(max_steps=max_steps)
    
    return await executor.execute(agent, environment, goal, config)
