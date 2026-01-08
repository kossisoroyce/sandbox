from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import copy


class EnvironmentType(str, Enum):
    TEXT = "text"
    STATE_MACHINE = "state_machine"
    EVENT_DRIVEN = "event_driven"
    MULTI_AGENT = "multi_agent"
    SIMULATION = "simulation"


@dataclass
class EnvironmentState:
    """Represents the current state of an environment."""
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    version: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def clone(self) -> "EnvironmentState":
        return EnvironmentState(
            data=copy.deepcopy(self.data),
            timestamp=self.timestamp,
            version=self.version,
            metadata=copy.deepcopy(self.metadata),
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "version": self.version,
            "metadata": self.metadata,
        }


@dataclass
class Observation:
    """What the agent perceives from the environment."""
    visible_state: Dict[str, Any]
    events: List[Dict[str, Any]] = field(default_factory=list)
    messages: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "visible_state": self.visible_state,
            "events": self.events,
            "messages": self.messages,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class EnvironmentAction:
    """An action to be applied to the environment."""
    action_type: str
    parameters: Dict[str, Any]
    agent_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_type": self.action_type,
            "parameters": self.parameters,
            "agent_id": self.agent_id,
        }


@dataclass
class ActionOutcome:
    """Result of applying an action."""
    success: bool
    state_changed: bool
    message: str
    effects: List[Dict[str, Any]] = field(default_factory=list)
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "state_changed": self.state_changed,
            "message": self.message,
            "effects": self.effects,
            "error": self.error,
        }


@dataclass
class EnvironmentSnapshot:
    """Complete snapshot of environment for replay/forking."""
    state: EnvironmentState
    history: List[Dict[str, Any]]
    config: Dict[str, Any]
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def to_json(self) -> str:
        return json.dumps({
            "state": self.state.to_dict(),
            "history": self.history,
            "config": self.config,
            "created_at": self.created_at.isoformat(),
        })
    
    @classmethod
    def from_json(cls, json_str: str) -> "EnvironmentSnapshot":
        data = json.loads(json_str)
        return cls(
            state=EnvironmentState(
                data=data["state"]["data"],
                version=data["state"]["version"],
            ),
            history=data["history"],
            config=data["config"],
        )


class BaseEnvironment(ABC):
    """Abstract base class for all environments."""
    
    def __init__(
        self,
        env_id: str,
        env_type: EnvironmentType,
        config: Dict[str, Any] = None,
    ):
        self.env_id = env_id
        self.env_type = env_type
        self.config = config or {}
        self._state: Optional[EnvironmentState] = None
        self._history: List[Dict[str, Any]] = []
        self._initialized = False
    
    @property
    def state(self) -> Optional[EnvironmentState]:
        return self._state
    
    @abstractmethod
    def _get_initial_state(self) -> Dict[str, Any]:
        """Define initial state. Override in subclasses."""
        pass
    
    @abstractmethod
    def _get_valid_actions(self) -> List[str]:
        """Get list of valid action types."""
        pass
    
    @abstractmethod
    def _apply_action(self, action: EnvironmentAction) -> ActionOutcome:
        """Apply action to state. Override in subclasses."""
        pass
    
    @abstractmethod
    def _generate_observation(self, agent_id: Optional[str] = None) -> Observation:
        """Generate observation from current state."""
        pass
    
    def initialize(self, seed: Optional[int] = None):
        """Initialize the environment."""
        if seed is not None:
            import random
            random.seed(seed)
        
        initial_data = self._get_initial_state()
        self._state = EnvironmentState(data=initial_data, version=0)
        self._history = []
        self._initialized = True
        
        self._record_event("initialized", {"seed": seed})
    
    def reset(self, seed: Optional[int] = None):
        """Reset environment to initial state."""
        self.initialize(seed)
    
    def observe(self, agent_id: Optional[str] = None) -> Observation:
        """Get current observation."""
        if not self._initialized:
            raise RuntimeError("Environment not initialized")
        return self._generate_observation(agent_id)
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        """Apply an action to the environment."""
        if not self._initialized:
            raise RuntimeError("Environment not initialized")
        
        if action.action_type not in self._get_valid_actions():
            return ActionOutcome(
                success=False,
                state_changed=False,
                message=f"Invalid action type: {action.action_type}",
                error="InvalidAction",
            )
        
        previous_state = self._state.clone()
        
        try:
            outcome = self._apply_action(action)
            
            if outcome.state_changed:
                self._state.version += 1
                self._state.timestamp = datetime.utcnow()
            
            self._record_event("action", {
                "action": action.to_dict(),
                "outcome": outcome.to_dict(),
                "previous_version": previous_state.version,
                "new_version": self._state.version,
            })
            
            return outcome
            
        except Exception as e:
            self._state = previous_state
            return ActionOutcome(
                success=False,
                state_changed=False,
                message=f"Action failed: {str(e)}",
                error=str(e),
            )
    
    def snapshot(self) -> EnvironmentSnapshot:
        """Create a snapshot of current state."""
        if not self._initialized:
            raise RuntimeError("Environment not initialized")
        
        return EnvironmentSnapshot(
            state=self._state.clone(),
            history=copy.deepcopy(self._history),
            config=copy.deepcopy(self.config),
        )
    
    def restore(self, snapshot: EnvironmentSnapshot):
        """Restore from a snapshot."""
        self._state = snapshot.state.clone()
        self._history = copy.deepcopy(snapshot.history)
        self.config = copy.deepcopy(snapshot.config)
        self._initialized = True
        
        self._record_event("restored", {"version": self._state.version})
    
    def get_valid_actions(self) -> List[str]:
        """Get list of valid actions."""
        return self._get_valid_actions()
    
    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get event history."""
        return self._history[-limit:]
    
    def _record_event(self, event_type: str, data: Dict[str, Any]):
        """Record an event in history."""
        self._history.append({
            "type": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat(),
            "state_version": self._state.version if self._state else 0,
        })
