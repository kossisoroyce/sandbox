from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class OrchestratorSettings(BaseSettings):
    app_name: str = "SBaaS Orchestrator"
    app_version: str = "1.0.0"
    debug: bool = False
    
    host: str = "0.0.0.0"
    port: int = 8001
    
    docker_socket: str = "unix:///var/run/docker.sock"
    docker_network: str = "sbaas-network"
    
    runtime_image: str = "sbaas-runtime:latest"
    runtime_base_port: int = 9000
    
    default_cpu_limit: float = 1.0
    default_memory_limit: str = "2g"
    default_disk_limit: str = "1g"
    
    container_timeout: int = 3600
    health_check_interval: int = 30
    
    redis_url: str = "redis://localhost:6379/1"
    
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_prefix = "ORCHESTRATOR_"


@lru_cache()
def get_orchestrator_settings() -> OrchestratorSettings:
    return OrchestratorSettings()
