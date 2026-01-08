from abc import ABC, abstractmethod
from typing import Dict, Any, List

class ThoughtState:
    def __init__(self, reasoning: str, context: Dict[str, Any]):
        self.reasoning = reasoning
        self.context = context

class Plan:
    def __init__(self, steps: List[str]):
        self.steps = steps

class Action:
    def __init__(self, tool_name: str, parameters: Dict[str, Any]):
        self.tool_name = tool_name
        self.parameters = parameters

class Reflection:
    def __init__(self, insight: str):
        self.insight = insight

class AgentCore(ABC):
    """
    Abstract base class for Agent Cognitive Architectures.
    """
    
    @abstractmethod
    def think(self, observation: Any, memory: Any) -> ThoughtState:
        """Process observations and current memory to update internal state."""
        pass

    @abstractmethod
    def plan(self, thought_state: ThoughtState) -> Plan:
        """Generate a plan of action based on current thought state."""
        pass

    @abstractmethod
    def act(self, plan: Plan, available_tools: List[Any]) -> Action:
        """Select the next action to execute."""
        pass

    @abstractmethod
    def reflect(self, outcome: Any) -> Reflection:
        """Reflect on the outcome of an action."""
        pass

class BaseAgent(AgentCore):
    """A simple implementation of an Agent."""
    
    def think(self, observation, memory) -> ThoughtState:
        return ThoughtState("Processing observation", {"obs": observation})

    def plan(self, thought_state) -> Plan:
        return Plan(["step1"])

    def act(self, plan, available_tools) -> Action:
        return Action("noop", {})

    def reflect(self, outcome) -> Reflection:
        return Reflection("Action completed")
