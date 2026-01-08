from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid


class AgentPhase(str, Enum):
    OBSERVE = "observe"
    THINK = "think"
    PLAN = "plan"
    ACT = "act"
    REFLECT = "reflect"


@dataclass
class Observation:
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source: str = "environment"


@dataclass
class Thought:
    content: str
    reasoning: str
    confidence: float = 1.0
    tokens_used: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Plan:
    steps: List[str]
    current_step: int = 0
    reasoning: str = ""
    is_complete: bool = False
    
    def next_step(self) -> Optional[str]:
        if self.current_step < len(self.steps):
            step = self.steps[self.current_step]
            self.current_step += 1
            return step
        self.is_complete = True
        return None
    
    def remaining_steps(self) -> List[str]:
        return self.steps[self.current_step:]


@dataclass
class Action:
    tool_name: str
    parameters: Dict[str, Any]
    reasoning: str = ""
    action_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])


@dataclass
class ActionResult:
    action_id: str
    success: bool
    output: Any
    error: Optional[str] = None
    execution_time_ms: int = 0


@dataclass
class Reflection:
    insight: str
    outcome_assessment: str
    lessons_learned: List[str] = field(default_factory=list)
    should_replan: bool = False
    confidence_delta: float = 0.0


@dataclass
class AgentState:
    goal: str
    current_phase: AgentPhase = AgentPhase.OBSERVE
    step_count: int = 0
    total_tokens: int = 0
    observations: List[Observation] = field(default_factory=list)
    thoughts: List[Thought] = field(default_factory=list)
    current_plan: Optional[Plan] = None
    actions: List[Action] = field(default_factory=list)
    results: List[ActionResult] = field(default_factory=list)
    reflections: List[Reflection] = field(default_factory=list)
    is_complete: bool = False
    final_result: Optional[Dict[str, Any]] = None


class BaseAgent(ABC):
    """Abstract base class for all agent implementations."""
    
    def __init__(
        self,
        agent_id: str,
        model_config: Dict[str, Any] = None,
        system_prompt: Optional[str] = None,
        tools: List[str] = None,
    ):
        self.agent_id = agent_id
        self.model_config = model_config or {}
        self.system_prompt = system_prompt
        self.tools = tools or []
        self.state: Optional[AgentState] = None
    
    def initialize(self, goal: str) -> AgentState:
        """Initialize agent with a goal."""
        self.state = AgentState(goal=goal)
        return self.state
    
    @abstractmethod
    async def observe(self, observation: Observation) -> Thought:
        """Process an observation from the environment."""
        pass
    
    @abstractmethod
    async def think(self, context: Dict[str, Any]) -> Thought:
        """Generate thoughts based on current context."""
        pass
    
    @abstractmethod
    async def plan(self, thought: Thought) -> Plan:
        """Create a plan of actions."""
        pass
    
    @abstractmethod
    async def act(self, plan: Plan, available_tools: List[str]) -> Action:
        """Select and prepare the next action."""
        pass
    
    @abstractmethod
    async def reflect(self, result: ActionResult) -> Reflection:
        """Reflect on action outcome."""
        pass
    
    async def step(
        self,
        observation: Observation,
        available_tools: List[str],
    ) -> Optional[Action]:
        """Execute one full agent step."""
        if not self.state:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        
        self.state.step_count += 1
        self.state.observations.append(observation)
        
        self.state.current_phase = AgentPhase.OBSERVE
        obs_thought = await self.observe(observation)
        
        self.state.current_phase = AgentPhase.THINK
        thought = await self.think({
            "observation": observation,
            "obs_thought": obs_thought,
            "goal": self.state.goal,
            "history": self._get_recent_history(),
        })
        self.state.thoughts.append(thought)
        self.state.total_tokens += thought.tokens_used
        
        if self._should_replan(thought):
            self.state.current_phase = AgentPhase.PLAN
            self.state.current_plan = await self.plan(thought)
        
        if self.state.current_plan and not self.state.current_plan.is_complete:
            self.state.current_phase = AgentPhase.ACT
            action = await self.act(self.state.current_plan, available_tools)
            self.state.actions.append(action)
            return action
        
        return None
    
    async def process_result(self, result: ActionResult) -> Reflection:
        """Process the result of an action."""
        self.state.results.append(result)
        
        self.state.current_phase = AgentPhase.REFLECT
        reflection = await self.reflect(result)
        self.state.reflections.append(reflection)
        
        if reflection.should_replan and self.state.current_plan:
            self.state.current_plan.is_complete = True
        
        return reflection
    
    def is_goal_achieved(self) -> bool:
        """Check if the agent believes the goal is achieved."""
        if not self.state or not self.state.reflections:
            return False
        
        last_reflection = self.state.reflections[-1]
        return "goal achieved" in last_reflection.outcome_assessment.lower()
    
    def _should_replan(self, thought: Thought) -> bool:
        """Determine if replanning is needed."""
        if not self.state.current_plan:
            return True
        if self.state.current_plan.is_complete:
            return True
        if self.state.reflections and self.state.reflections[-1].should_replan:
            return True
        return False
    
    def _get_recent_history(self, n: int = 5) -> Dict[str, Any]:
        """Get recent history for context."""
        return {
            "recent_thoughts": [t.content for t in self.state.thoughts[-n:]],
            "recent_actions": [
                {"tool": a.tool_name, "params": a.parameters}
                for a in self.state.actions[-n:]
            ],
            "recent_results": [
                {"success": r.success, "output": str(r.output)[:200]}
                for r in self.state.results[-n:]
            ],
        }
    
    def get_state_snapshot(self) -> Dict[str, Any]:
        """Get a serializable snapshot of agent state."""
        if not self.state:
            return {}
        
        return {
            "goal": self.state.goal,
            "phase": self.state.current_phase.value,
            "step_count": self.state.step_count,
            "total_tokens": self.state.total_tokens,
            "is_complete": self.state.is_complete,
            "current_plan": {
                "steps": self.state.current_plan.steps,
                "current_step": self.state.current_plan.current_step,
            } if self.state.current_plan else None,
        }
