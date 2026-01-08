import docker
from docker.errors import NotFound, APIError
from typing import Dict, Any, Optional
import logging
import asyncio
from dataclasses import dataclass
from enum import Enum

from ..core.config import get_orchestrator_settings

settings = get_orchestrator_settings()
logger = logging.getLogger(__name__)


class ContainerState(str, Enum):
    CREATING = "creating"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    FAILED = "failed"


@dataclass
class ContainerInfo:
    container_id: str
    sandbox_id: str
    state: ContainerState
    endpoint: Optional[str]
    port: int
    resources: Dict[str, Any]


class DockerManager:
    def __init__(self):
        self.client = docker.from_env()
        self._port_counter = settings.runtime_base_port
        self._containers: Dict[str, ContainerInfo] = {}
        self._ensure_network()
    
    def _ensure_network(self):
        try:
            self.client.networks.get(settings.docker_network)
        except NotFound:
            self.client.networks.create(
                settings.docker_network,
                driver="bridge",
                internal=False,
            )
            logger.info(f"Created network: {settings.docker_network}")
    
    def _allocate_port(self) -> int:
        port = self._port_counter
        self._port_counter += 1
        return port
    
    async def create_container(
        self,
        sandbox_id: str,
        isolation_level: str,
        resources: Dict[str, Any],
        environment_config: Dict[str, Any],
    ) -> ContainerInfo:
        port = self._allocate_port()
        
        cpu_limit = resources.get("cpu_cores", settings.default_cpu_limit)
        memory_limit = f"{resources.get('memory_mb', 2048)}m"
        
        env_vars = {
            "SANDBOX_ID": sandbox_id,
            "SANDBOX_PORT": str(port),
            "ISOLATION_LEVEL": isolation_level,
            **{f"ENV_{k.upper()}": str(v) for k, v in environment_config.items()}
        }
        
        security_opts = []
        if isolation_level in ["L3_GVISOR", "L4_FIRECRACKER"]:
            security_opts.append("no-new-privileges:true")
        
        try:
            container = self.client.containers.run(
                settings.runtime_image,
                detach=True,
                name=f"sbaas-{sandbox_id}",
                environment=env_vars,
                ports={f"{port}/tcp": port},
                network=settings.docker_network,
                cpu_period=100000,
                cpu_quota=int(cpu_limit * 100000),
                mem_limit=memory_limit,
                read_only=isolation_level != "L1_PROCESS",
                security_opt=security_opts if security_opts else None,
                labels={
                    "sbaas.sandbox_id": sandbox_id,
                    "sbaas.isolation_level": isolation_level,
                },
                restart_policy={"Name": "no"},
            )
            
            info = ContainerInfo(
                container_id=container.id,
                sandbox_id=sandbox_id,
                state=ContainerState.RUNNING,
                endpoint=f"http://localhost:{port}",
                port=port,
                resources=resources,
            )
            
            self._containers[sandbox_id] = info
            logger.info(f"Created container {container.id[:12]} for sandbox {sandbox_id}")
            
            return info
            
        except APIError as e:
            logger.error(f"Failed to create container: {e}")
            raise RuntimeError(f"Container creation failed: {e}")
    
    async def stop_container(self, sandbox_id: str) -> bool:
        if sandbox_id not in self._containers:
            return False
        
        info = self._containers[sandbox_id]
        
        try:
            container = self.client.containers.get(info.container_id)
            container.stop(timeout=10)
            container.remove(force=True)
            
            del self._containers[sandbox_id]
            logger.info(f"Stopped and removed container for sandbox {sandbox_id}")
            return True
            
        except NotFound:
            del self._containers[sandbox_id]
            return True
        except APIError as e:
            logger.error(f"Failed to stop container: {e}")
            return False
    
    async def get_container_status(self, sandbox_id: str) -> Optional[ContainerInfo]:
        if sandbox_id not in self._containers:
            return None
        
        info = self._containers[sandbox_id]
        
        try:
            container = self.client.containers.get(info.container_id)
            status = container.status
            
            if status == "running":
                info.state = ContainerState.RUNNING
            elif status == "paused":
                info.state = ContainerState.PAUSED
            elif status == "exited":
                info.state = ContainerState.STOPPED
            else:
                info.state = ContainerState.FAILED
            
            return info
            
        except NotFound:
            info.state = ContainerState.STOPPED
            return info
    
    async def pause_container(self, sandbox_id: str) -> bool:
        if sandbox_id not in self._containers:
            return False
        
        info = self._containers[sandbox_id]
        
        try:
            container = self.client.containers.get(info.container_id)
            container.pause()
            info.state = ContainerState.PAUSED
            return True
        except (NotFound, APIError) as e:
            logger.error(f"Failed to pause container: {e}")
            return False
    
    async def unpause_container(self, sandbox_id: str) -> bool:
        if sandbox_id not in self._containers:
            return False
        
        info = self._containers[sandbox_id]
        
        try:
            container = self.client.containers.get(info.container_id)
            container.unpause()
            info.state = ContainerState.RUNNING
            return True
        except (NotFound, APIError) as e:
            logger.error(f"Failed to unpause container: {e}")
            return False
    
    async def get_container_logs(self, sandbox_id: str, tail: int = 100) -> Optional[str]:
        if sandbox_id not in self._containers:
            return None
        
        info = self._containers[sandbox_id]
        
        try:
            container = self.client.containers.get(info.container_id)
            return container.logs(tail=tail).decode("utf-8")
        except (NotFound, APIError):
            return None
    
    def list_containers(self) -> Dict[str, ContainerInfo]:
        return self._containers.copy()
    
    async def cleanup_stale_containers(self):
        containers = self.client.containers.list(
            all=True,
            filters={"label": "sbaas.sandbox_id"}
        )
        
        for container in containers:
            sandbox_id = container.labels.get("sbaas.sandbox_id")
            if sandbox_id and sandbox_id not in self._containers:
                try:
                    container.remove(force=True)
                    logger.info(f"Cleaned up stale container for {sandbox_id}")
                except APIError:
                    pass
