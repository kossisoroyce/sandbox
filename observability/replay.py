from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
import copy


@dataclass
class ReplayFrame:
    """A single frame in an execution replay."""
    frame_id: int
    timestamp: datetime
    step_number: int
    phase: str
    agent_state: Dict[str, Any]
    environment_state: Dict[str, Any]
    memory_snapshot: Dict[str, Any]
    action: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "frame_id": self.frame_id,
            "timestamp": self.timestamp.isoformat(),
            "step_number": self.step_number,
            "phase": self.phase,
            "agent_state": self.agent_state,
            "environment_state": self.environment_state,
            "memory_snapshot": self.memory_snapshot,
            "action": self.action,
            "result": self.result,
        }


@dataclass
class ExecutionReplay:
    """Complete replay of an agent execution."""
    run_id: str
    sandbox_id: str
    initial_goal: str
    frames: List[ReplayFrame] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def add_frame(
        self,
        step_number: int,
        phase: str,
        agent_state: Dict[str, Any],
        environment_state: Dict[str, Any],
        memory_snapshot: Dict[str, Any],
        action: Dict[str, Any] = None,
        result: Dict[str, Any] = None,
    ):
        frame = ReplayFrame(
            frame_id=len(self.frames),
            timestamp=datetime.utcnow(),
            step_number=step_number,
            phase=phase,
            agent_state=copy.deepcopy(agent_state),
            environment_state=copy.deepcopy(environment_state),
            memory_snapshot=copy.deepcopy(memory_snapshot),
            action=copy.deepcopy(action) if action else None,
            result=copy.deepcopy(result) if result else None,
        )
        self.frames.append(frame)
    
    def get_frame(self, frame_id: int) -> Optional[ReplayFrame]:
        if 0 <= frame_id < len(self.frames):
            return self.frames[frame_id]
        return None
    
    def get_frames_by_step(self, step_number: int) -> List[ReplayFrame]:
        return [f for f in self.frames if f.step_number == step_number]
    
    def get_frames_by_phase(self, phase: str) -> List[ReplayFrame]:
        return [f for f in self.frames if f.phase == phase]
    
    @property
    def total_steps(self) -> int:
        if not self.frames:
            return 0
        return max(f.step_number for f in self.frames) + 1
    
    @property
    def duration_seconds(self) -> float:
        if len(self.frames) < 2:
            return 0
        return (self.frames[-1].timestamp - self.frames[0].timestamp).total_seconds()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "sandbox_id": self.sandbox_id,
            "initial_goal": self.initial_goal,
            "created_at": self.created_at.isoformat(),
            "total_frames": len(self.frames),
            "total_steps": self.total_steps,
            "duration_seconds": self.duration_seconds,
            "metadata": self.metadata,
            "frames": [f.to_dict() for f in self.frames],
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_json(cls, json_str: str) -> "ExecutionReplay":
        data = json.loads(json_str)
        replay = cls(
            run_id=data["run_id"],
            sandbox_id=data["sandbox_id"],
            initial_goal=data["initial_goal"],
            metadata=data.get("metadata", {}),
        )
        for frame_data in data.get("frames", []):
            replay.frames.append(ReplayFrame(
                frame_id=frame_data["frame_id"],
                timestamp=datetime.fromisoformat(frame_data["timestamp"]),
                step_number=frame_data["step_number"],
                phase=frame_data["phase"],
                agent_state=frame_data["agent_state"],
                environment_state=frame_data["environment_state"],
                memory_snapshot=frame_data["memory_snapshot"],
                action=frame_data.get("action"),
                result=frame_data.get("result"),
            ))
        return replay


class ReplayController:
    """Controls replay playback for debugging."""
    
    def __init__(self, replay: ExecutionReplay):
        self.replay = replay
        self.current_frame = 0
        self.is_playing = False
        self.playback_speed = 1.0
    
    def play(self):
        self.is_playing = True
    
    def pause(self):
        self.is_playing = False
    
    def stop(self):
        self.is_playing = False
        self.current_frame = 0
    
    def step_forward(self) -> Optional[ReplayFrame]:
        if self.current_frame < len(self.replay.frames) - 1:
            self.current_frame += 1
            return self.get_current_frame()
        return None
    
    def step_backward(self) -> Optional[ReplayFrame]:
        if self.current_frame > 0:
            self.current_frame -= 1
            return self.get_current_frame()
        return None
    
    def jump_to_frame(self, frame_id: int) -> Optional[ReplayFrame]:
        if 0 <= frame_id < len(self.replay.frames):
            self.current_frame = frame_id
            return self.get_current_frame()
        return None
    
    def jump_to_step(self, step_number: int) -> Optional[ReplayFrame]:
        for i, frame in enumerate(self.replay.frames):
            if frame.step_number == step_number:
                self.current_frame = i
                return frame
        return None
    
    def get_current_frame(self) -> Optional[ReplayFrame]:
        return self.replay.get_frame(self.current_frame)
    
    def set_speed(self, speed: float):
        self.playback_speed = max(0.1, min(10.0, speed))
    
    def get_progress(self) -> Dict[str, Any]:
        return {
            "current_frame": self.current_frame,
            "total_frames": len(self.replay.frames),
            "progress_percent": (self.current_frame / len(self.replay.frames) * 100) if self.replay.frames else 0,
            "is_playing": self.is_playing,
            "playback_speed": self.playback_speed,
        }


class DiffGenerator:
    """Generate diffs between replay frames."""
    
    @staticmethod
    def diff_states(state1: Dict[str, Any], state2: Dict[str, Any]) -> Dict[str, Any]:
        """Generate diff between two states."""
        added = {}
        removed = {}
        changed = {}
        
        all_keys = set(state1.keys()) | set(state2.keys())
        
        for key in all_keys:
            if key not in state1:
                added[key] = state2[key]
            elif key not in state2:
                removed[key] = state1[key]
            elif state1[key] != state2[key]:
                changed[key] = {"from": state1[key], "to": state2[key]}
        
        return {
            "added": added,
            "removed": removed,
            "changed": changed,
            "has_changes": bool(added or removed or changed),
        }
    
    @staticmethod
    def diff_frames(frame1: ReplayFrame, frame2: ReplayFrame) -> Dict[str, Any]:
        """Generate comprehensive diff between two frames."""
        return {
            "frame_ids": [frame1.frame_id, frame2.frame_id],
            "time_delta_ms": int((frame2.timestamp - frame1.timestamp).total_seconds() * 1000),
            "agent_state_diff": DiffGenerator.diff_states(frame1.agent_state, frame2.agent_state),
            "environment_diff": DiffGenerator.diff_states(frame1.environment_state, frame2.environment_state),
            "memory_diff": DiffGenerator.diff_states(frame1.memory_snapshot, frame2.memory_snapshot),
        }
