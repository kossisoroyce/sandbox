from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging

from .core.config import get_orchestrator_settings
from .isolation import DockerManager, ContainerInfo, ContainerState
from .monitoring import HealthMonitor

settings = get_orchestrator_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="SBaaS Orchestrator - Container Lifecycle Management",
)

docker_manager = DockerManager()
health_monitor = HealthMonitor(docker_manager, settings.health_check_interval)


class ScheduleRequest(BaseModel):
    id: str
    isolation_level: str = "L2_CONTAINER"
    resources: Dict[str, Any] = {}
    environment_config: Dict[str, Any] = {}


class ScheduleResponse(BaseModel):
    sandbox_id: str
    container_id: str
    state: str
    endpoint: Optional[str]
    port: int


class StatusResponse(BaseModel):
    sandbox_id: str
    container_id: str
    state: str
    endpoint: Optional[str]
    healthy: bool


@app.on_event("startup")
async def startup():
    logger.info("Starting Orchestrator...")
    await docker_manager.cleanup_stale_containers()
    await health_monitor.start()


@app.on_event("shutdown")
async def shutdown():
    logger.info("Shutting down Orchestrator...")
    await health_monitor.stop()
    
    for sandbox_id in list(docker_manager.list_containers().keys()):
        await docker_manager.stop_container(sandbox_id)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "orchestrator"}


@app.post("/schedule", response_model=ScheduleResponse)
async def schedule_sandbox(request: ScheduleRequest):
    """Schedule a new sandbox container."""
    try:
        info = await docker_manager.create_container(
            sandbox_id=request.id,
            isolation_level=request.isolation_level,
            resources=request.resources,
            environment_config=request.environment_config,
        )
        
        return ScheduleResponse(
            sandbox_id=info.sandbox_id,
            container_id=info.container_id,
            state=info.state.value,
            endpoint=info.endpoint,
            port=info.port,
        )
    except Exception as e:
        logger.error(f"Failed to schedule sandbox: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/terminate/{sandbox_id}")
async def terminate_sandbox(sandbox_id: str):
    """Terminate a sandbox container."""
    success = await docker_manager.stop_container(sandbox_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    
    return {"status": "terminated", "sandbox_id": sandbox_id}


@app.get("/status/{sandbox_id}", response_model=StatusResponse)
async def get_sandbox_status(sandbox_id: str):
    """Get sandbox container status."""
    info = await docker_manager.get_container_status(sandbox_id)
    
    if not info:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    
    health = health_monitor.get_health_status(sandbox_id)
    
    return StatusResponse(
        sandbox_id=info.sandbox_id,
        container_id=info.container_id,
        state=info.state.value,
        endpoint=info.endpoint,
        healthy=health["healthy"],
    )


@app.post("/pause/{sandbox_id}")
async def pause_sandbox(sandbox_id: str):
    """Pause a sandbox container."""
    success = await docker_manager.pause_container(sandbox_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Sandbox not found or cannot be paused")
    
    return {"status": "paused", "sandbox_id": sandbox_id}


@app.post("/unpause/{sandbox_id}")
async def unpause_sandbox(sandbox_id: str):
    """Unpause a sandbox container."""
    success = await docker_manager.unpause_container(sandbox_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Sandbox not found or cannot be unpaused")
    
    return {"status": "running", "sandbox_id": sandbox_id}


@app.get("/logs/{sandbox_id}")
async def get_sandbox_logs(sandbox_id: str, tail: int = 100):
    """Get container logs."""
    logs = await docker_manager.get_container_logs(sandbox_id, tail)
    
    if logs is None:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    
    return {"sandbox_id": sandbox_id, "logs": logs}


@app.get("/containers")
async def list_containers():
    """List all managed containers."""
    containers = docker_manager.list_containers()
    
    return {
        "count": len(containers),
        "containers": [
            {
                "sandbox_id": info.sandbox_id,
                "container_id": info.container_id,
                "state": info.state.value,
                "endpoint": info.endpoint,
            }
            for info in containers.values()
        ]
    }
