from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .database import Base


class SandboxStatusDB(str, enum.Enum):
    CREATED = "CREATED"
    INITIALIZING = "INITIALIZING"
    READY = "READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TERMINATED = "TERMINATED"


class RunStatusDB(str, enum.Enum):
    PENDING = "PENDING"
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TIMEOUT = "TIMEOUT"
    CANCELLED = "CANCELLED"


class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(String(64), primary_key=True)
    name = Column(String(128), nullable=False)
    plan = Column(String(32), default="free")
    max_sandboxes = Column(Integer, default=10)
    max_concurrent_runs = Column(Integer, default=5)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    users = relationship("User", back_populates="organization")
    sandboxes = relationship("SandboxDB", back_populates="organization")


class User(Base):
    __tablename__ = "users"
    
    id = Column(String(64), primary_key=True)
    org_id = Column(String(64), ForeignKey("organizations.id"), nullable=False)
    email = Column(String(256), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    name = Column(String(128))
    role = Column(String(32), default="member")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    organization = relationship("Organization", back_populates="users")
    api_keys = relationship("APIKeyDB", back_populates="user")


class APIKeyDB(Base):
    __tablename__ = "api_keys"
    
    id = Column(String(64), primary_key=True)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    org_id = Column(String(64), ForeignKey("organizations.id"), nullable=False)
    name = Column(String(128), nullable=False)
    key_hash = Column(String(256), nullable=False)
    scopes = Column(JSON, default=list)
    last_used_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="api_keys")


class SandboxDB(Base):
    __tablename__ = "sandboxes"
    
    id = Column(String(64), primary_key=True)
    org_id = Column(String(64), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    template_id = Column(String(64), nullable=True)
    status = Column(SQLEnum(SandboxStatusDB), default=SandboxStatusDB.CREATED)
    isolation_level = Column(String(32), default="L2_CONTAINER")
    resources = Column(JSON, default=dict)
    environment_config = Column(JSON, default=dict)
    metadata = Column(JSON, default=dict)
    container_id = Column(String(128), nullable=True)
    endpoint = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    organization = relationship("Organization", back_populates="sandboxes")
    runs = relationship("RunDB", back_populates="sandbox")


class AgentDB(Base):
    __tablename__ = "agents"
    
    id = Column(String(64), primary_key=True)
    org_id = Column(String(64), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    name = Column(String(128), nullable=False)
    agent_type = Column(String(32), default="react")
    model_config = Column(JSON, default=dict)
    system_prompt = Column(Text, nullable=True)
    tools = Column(JSON, default=list)
    metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    runs = relationship("RunDB", back_populates="agent")


class RunDB(Base):
    __tablename__ = "runs"
    
    id = Column(String(64), primary_key=True)
    sandbox_id = Column(String(64), ForeignKey("sandboxes.id"), nullable=False)
    agent_id = Column(String(64), ForeignKey("agents.id"), nullable=False)
    org_id = Column(String(64), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(String(64), ForeignKey("users.id"), nullable=False)
    config = Column(JSON, default=dict)
    initial_goal = Column(Text, nullable=False)
    context = Column(JSON, default=dict)
    status = Column(SQLEnum(RunStatusDB), default=RunStatusDB.PENDING)
    current_step = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    sandbox = relationship("SandboxDB", back_populates="runs")
    agent = relationship("AgentDB", back_populates="runs")
    steps = relationship("StepDB", back_populates="run")


class StepDB(Base):
    __tablename__ = "steps"
    
    id = Column(String(64), primary_key=True)
    run_id = Column(String(64), ForeignKey("runs.id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    phase = Column(String(32), nullable=False)  # observe, think, plan, act, reflect
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    tokens_used = Column(Integer, default=0)
    duration_ms = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    run = relationship("RunDB", back_populates="steps")
