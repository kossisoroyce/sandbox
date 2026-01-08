import asyncio
import logging
from typing import Dict, Callable, Any
from datetime import datetime, timedelta
import httpx

from ..isolation import DockerManager, ContainerState

logger = logging.getLogger(__name__)


class HealthMonitor:
    def __init__(
        self,
        docker_manager: DockerManager,
        check_interval: int = 30,
        on_unhealthy: Callable[[str], Any] = None,
    ):
        self.docker_manager = docker_manager
        self.check_interval = check_interval
        self.on_unhealthy = on_unhealthy
        self._running = False
        self._last_check: Dict[str, datetime] = {}
        self._health_status: Dict[str, bool] = {}
    
    async def start(self):
        self._running = True
        logger.info("Health monitor started")
        asyncio.create_task(self._monitor_loop())
    
    async def stop(self):
        self._running = False
        logger.info("Health monitor stopped")
    
    async def _monitor_loop(self):
        while self._running:
            try:
                await self._check_all_containers()
            except Exception as e:
                logger.error(f"Health check error: {e}")
            
            await asyncio.sleep(self.check_interval)
    
    async def _check_all_containers(self):
        containers = self.docker_manager.list_containers()
        
        for sandbox_id, info in containers.items():
            is_healthy = await self._check_container_health(sandbox_id, info)
            
            previous_status = self._health_status.get(sandbox_id, True)
            self._health_status[sandbox_id] = is_healthy
            self._last_check[sandbox_id] = datetime.utcnow()
            
            if previous_status and not is_healthy:
                logger.warning(f"Container {sandbox_id} became unhealthy")
                if self.on_unhealthy:
                    await self.on_unhealthy(sandbox_id)
    
    async def _check_container_health(self, sandbox_id: str, info) -> bool:
        status = await self.docker_manager.get_container_status(sandbox_id)
        
        if not status or status.state != ContainerState.RUNNING:
            return False
        
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{info.endpoint}/health")
                return response.status_code == 200
        except Exception:
            return False
    
    def get_health_status(self, sandbox_id: str) -> Dict[str, Any]:
        return {
            "sandbox_id": sandbox_id,
            "healthy": self._health_status.get(sandbox_id, False),
            "last_check": self._last_check.get(sandbox_id),
        }
