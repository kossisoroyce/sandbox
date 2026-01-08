from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "SBaaS Control Plane"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    
    # Database
    database_url: str = "sqlite:///./sbaas.db"
    redis_url: str = "redis://localhost:6379/0"
    
    # Authentication
    jwt_secret: str = "super-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24
    api_key_header: str = "X-API-Key"
    
    # Orchestrator
    orchestrator_url: str = "http://orchestrator:8001"
    orchestrator_timeout: int = 30
    
    # Limits
    max_sandboxes_per_org: int = 100
    max_concurrent_runs: int = 10
    default_run_timeout: int = 3600
    
    # Observability
    log_level: str = "INFO"
    enable_tracing: bool = True
    jaeger_endpoint: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_prefix = "SBAAS_"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
