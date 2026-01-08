from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum
import uuid


class SandboxStatus(str, Enum):
    CREATED = "CREATED"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TERMINATED = "TERMINATED"


class RunStatus(str, Enum):
    PENDING = "PENDING"
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"


class IsolationLevel(str, Enum):
    L1_PROCESS = "L1_PROCESS"
    L2_CONTAINER = "L2_CONTAINER"
    L3_GVISOR = "L3_GVISOR"
    L4_FIRECRACKER = "L4_FIRECRACKER"


class MemoryPolicy(str, Enum):
    DEFAULT = "default"
    MINIMAL = "minimal"
    EXTENDED = "extended"
    PERSISTENT = "persistent"


class ToolPolicy(str, Enum):
    RESTRICTED = "restricted"
    STANDARD = "standard"
    PERMISSIVE = "permissive"
    CUSTOM = "custom"


def generate_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class TimestampMixin(BaseModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ResourceLimits(BaseModel):
    cpu_cores: float = Field(default=1.0, ge=0.1, le=16.0)
    memory_mb: int = Field(default=2048, ge=256, le=65536)
    disk_mb: int = Field(default=1024, ge=128, le=102400)
    max_processes: int = Field(default=64, ge=1, le=1024)
    network_enabled: bool = Field(default=False)


class RunConfig(BaseModel):
    max_steps: int = Field(default=500, ge=1, le=100000)
    max_tokens: int = Field(default=250000, ge=1000, le=10000000)
    max_duration_seconds: int = Field(default=3600, ge=10, le=86400)
    time_dilation: float = Field(default=1.0, ge=0.1, le=100.0)
    memory_policy: MemoryPolicy = MemoryPolicy.DEFAULT
    tool_policy: ToolPolicy = ToolPolicy.RESTRICTED
    allowed_tools: Optional[List[str]] = None
    blocked_tools: Optional[List[str]] = None
    checkpoint_interval: int = Field(default=50, ge=1, le=1000)
    enable_reflection: bool = True
    enable_planning: bool = True


class SandboxCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    description: Optional[str] = Field(None, max_length=1024)
    template_id: Optional[str] = None
    isolation_level: IsolationLevel = IsolationLevel.L2_CONTAINER
    resources: ResourceLimits = Field(default_factory=ResourceLimits)
    environment_config: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, str] = Field(default_factory=dict)


class Sandbox(TimestampMixin):
    id: str
    name: str
    description: Optional[str]
    template_id: Optional[str]
    org_id: str
    user_id: str
    status: SandboxStatus
    isolation_level: IsolationLevel
    resources: ResourceLimits
    environment_config: Dict[str, Any]
    metadata: Dict[str, str]
    container_id: Optional[str] = None
    endpoint: Optional[str] = None


class RunCreate(BaseModel):
    agent_id: str
    config: RunConfig = Field(default_factory=RunConfig)
    initial_goal: str = Field(..., min_length=1, max_length=4096)
    context: Dict[str, Any] = Field(default_factory=dict)


class Run(TimestampMixin):
    id: str
    sandbox_id: str
    agent_id: str
    org_id: str
    user_id: str
    config: RunConfig
    initial_goal: str
    context: Dict[str, Any]
    status: RunStatus
    current_step: int = 0
    total_tokens: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    result: Optional[Dict[str, Any]] = None


class AgentType(str, Enum):
    REACTIVE = "reactive"
    PLANNER = "planner"
    REACT = "react"
    GRAPH = "graph"
    MULTI_ROLE = "multi_role"


class AgentCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    agent_type: AgentType = AgentType.REACT
    model_config: Dict[str, Any] = Field(default_factory=dict)
    system_prompt: Optional[str] = None
    tools: List[str] = Field(default_factory=list)
    metadata: Dict[str, str] = Field(default_factory=dict)


class Agent(TimestampMixin):
    id: str
    name: str
    org_id: str
    user_id: str
    agent_type: AgentType
    model_config: Dict[str, Any]
    system_prompt: Optional[str]
    tools: List[str]
    metadata: Dict[str, str]
