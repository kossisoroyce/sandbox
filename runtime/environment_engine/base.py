from abc import ABC, abstractmethod
from typing import Any, Dict

class Observation:
    def __init__(self, data: Any):
        self.data = data

class Outcome:
    def __init__(self, success: bool, result: Any, error: str = None):
        self.success = success
        self.result = result
        self.error = error

class EnvSnapshot:
    def __init__(self, state: Dict[str, Any]):
        self.state = state

class Environment(ABC):
    """
    Abstract base class for Simulated Environments.
    """

    @abstractmethod
    def observe(self) -> Observation:
        """Get current observation of the environment."""
        pass

    @abstractmethod
    def apply(self, action: Any) -> Outcome:
        """Apply an action to the environment."""
        pass

    @abstractmethod
    def reset(self, seed=None):
        """Reset the environment to initial state."""
        pass

    @abstractmethod
    def snapshot(self) -> EnvSnapshot:
        """Serialize current state."""
        pass

class MockEnvironment(Environment):
    def __init__(self):
        self.state = {"step": 0}

    def observe(self) -> Observation:
        return Observation(self.state)

    def apply(self, action) -> Outcome:
        self.state["step"] += 1
        return Outcome(True, f"Executed {action}")

    def reset(self, seed=None):
        self.state = {"step": 0}

    def snapshot(self) -> EnvSnapshot:
        return EnvSnapshot(self.state)
