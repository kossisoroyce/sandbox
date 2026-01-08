from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class RunConfig(BaseModel):
    max_steps: int = 500
    max_tokens: int = 250000
    time_dilation: float = 1.0
    memory_policy: str = "default"
    tool_policy: str = "restricted"

class SandboxCreate(BaseModel):
    name: str
    template_id: Optional[str] = None
    description: Optional[str] = None

class Sandbox(BaseModel):
    id: str
    name: str
    template_id: Optional[str]
    description: Optional[str]
    status: str

class RunCreate(BaseModel):
    config: RunConfig

class Run(BaseModel):
    id: str
    sandbox_id: str
    config: RunConfig
    status: str
