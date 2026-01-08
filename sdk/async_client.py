import httpx
from typing import Dict, Any, List, Optional, AsyncIterator
from dataclasses import dataclass
from datetime import datetime
import asyncio
import json


@dataclass
class APIResponse:
    status_code: int
    data: Any
    headers: Dict[str, str]
    
    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 300


class SBaaSError(Exception):
    """Base exception for SBaaS SDK errors."""
    def __init__(self, message: str, code: str = None, details: Dict = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(message)


class AuthenticationError(SBaaSError):
    """Authentication failed."""
    pass


class NotFoundError(SBaaSError):
    """Resource not found."""
    pass


class ValidationError(SBaaSError):
    """Validation error."""
    pass


class AsyncSBaaSClient:
    """
    Async client for the SBaaS Control Plane API.
    
    Usage:
        async with AsyncSBaaSClient(api_key="...") as client:
            sandbox = await client.sandboxes.create(name="test")
            await client.sandboxes.start(sandbox.id)
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: Optional[str] = None,
        token: Optional[str] = None,
        timeout: float = 30.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.token = token
        self.timeout = timeout
        self._client: Optional[httpx.AsyncClient] = None
        
        self.sandboxes = SandboxResource(self)
        self.agents = AgentResource(self)
        self.runs = RunResource(self)
    
    async def __aenter__(self):
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def connect(self):
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=self.timeout,
        )
    
    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None
    
    async def _request(
        self,
        method: str,
        path: str,
        data: Dict = None,
        params: Dict = None,
    ) -> APIResponse:
        if not self._client:
            await self.connect()
        
        try:
            response = await self._client.request(
                method=method,
                url=path,
                json=data,
                params=params,
            )
            
            result = APIResponse(
                status_code=response.status_code,
                data=response.json() if response.content else None,
                headers=dict(response.headers),
            )
            
            if not result.ok:
                self._handle_error(result)
            
            return result
            
        except httpx.TimeoutException:
            raise SBaaSError("Request timed out")
        except httpx.ConnectError:
            raise SBaaSError("Connection failed")
    
    def _handle_error(self, response: APIResponse):
        error_data = response.data or {}
        message = error_data.get("detail", "Unknown error")
        code = error_data.get("error", {}).get("code")
        
        if response.status_code == 401:
            raise AuthenticationError(message, code)
        elif response.status_code == 404:
            raise NotFoundError(message, code)
        elif response.status_code == 422:
            raise ValidationError(message, code, error_data)
        else:
            raise SBaaSError(message, code, error_data)
    
    async def health(self) -> Dict[str, Any]:
        response = await self._request("GET", "/health")
        return response.data


class BaseResource:
    """Base class for API resources."""
    
    def __init__(self, client: AsyncSBaaSClient):
        self.client = client


@dataclass
class Sandbox:
    id: str
    name: str
    status: str
    isolation_level: str
    created_at: str
    description: Optional[str] = None
    template_id: Optional[str] = None
    endpoint: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Sandbox":
        return cls(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            isolation_level=data["isolation_level"],
            created_at=data["created_at"],
            description=data.get("description"),
            template_id=data.get("template_id"),
            endpoint=data.get("endpoint"),
        )


class SandboxResource(BaseResource):
    """Sandbox management operations."""
    
    async def create(
        self,
        name: str,
        description: str = None,
        template_id: str = None,
        isolation_level: str = "L2_CONTAINER",
        resources: Dict = None,
    ) -> Sandbox:
        response = await self.client._request(
            "POST",
            "/api/v1/sandboxes",
            data={
                "name": name,
                "description": description,
                "template_id": template_id,
                "isolation_level": isolation_level,
                "resources": resources or {},
            },
        )
        return Sandbox.from_dict(response.data)
    
    async def get(self, sandbox_id: str) -> Sandbox:
        response = await self.client._request(
            "GET",
            f"/api/v1/sandboxes/{sandbox_id}",
        )
        return Sandbox.from_dict(response.data)
    
    async def list(
        self,
        status: str = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[Sandbox]:
        params = {"limit": limit, "offset": offset}
        if status:
            params["status"] = status
        
        response = await self.client._request(
            "GET",
            "/api/v1/sandboxes",
            params=params,
        )
        return [Sandbox.from_dict(s) for s in response.data]
    
    async def start(self, sandbox_id: str) -> Sandbox:
        response = await self.client._request(
            "POST",
            f"/api/v1/sandboxes/{sandbox_id}/start",
        )
        return Sandbox.from_dict(response.data)
    
    async def stop(self, sandbox_id: str) -> Sandbox:
        response = await self.client._request(
            "POST",
            f"/api/v1/sandboxes/{sandbox_id}/stop",
        )
        return Sandbox.from_dict(response.data)
    
    async def delete(self, sandbox_id: str) -> None:
        await self.client._request(
            "DELETE",
            f"/api/v1/sandboxes/{sandbox_id}",
        )


@dataclass
class Agent:
    id: str
    name: str
    agent_type: str
    created_at: str
    tools: List[str]
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Agent":
        return cls(
            id=data["id"],
            name=data["name"],
            agent_type=data["agent_type"],
            created_at=data["created_at"],
            tools=data.get("tools", []),
        )


class AgentResource(BaseResource):
    """Agent management operations."""
    
    async def create(
        self,
        name: str,
        agent_type: str = "react",
        model_config: Dict = None,
        system_prompt: str = None,
        tools: List[str] = None,
    ) -> Agent:
        response = await self.client._request(
            "POST",
            "/api/v1/agents",
            data={
                "name": name,
                "agent_type": agent_type,
                "model_config": model_config or {},
                "system_prompt": system_prompt,
                "tools": tools or [],
            },
        )
        return Agent.from_dict(response.data)
    
    async def get(self, agent_id: str) -> Agent:
        response = await self.client._request(
            "GET",
            f"/api/v1/agents/{agent_id}",
        )
        return Agent.from_dict(response.data)
    
    async def list(self, limit: int = 50, offset: int = 0) -> List[Agent]:
        response = await self.client._request(
            "GET",
            "/api/v1/agents",
            params={"limit": limit, "offset": offset},
        )
        return [Agent.from_dict(a) for a in response.data]
    
    async def delete(self, agent_id: str) -> None:
        await self.client._request(
            "DELETE",
            f"/api/v1/agents/{agent_id}",
        )


@dataclass
class Run:
    id: str
    sandbox_id: str
    agent_id: str
    status: str
    initial_goal: str
    current_step: int
    total_tokens: int
    created_at: str
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Run":
        return cls(
            id=data["id"],
            sandbox_id=data["sandbox_id"],
            agent_id=data["agent_id"],
            status=data["status"],
            initial_goal=data["initial_goal"],
            current_step=data.get("current_step", 0),
            total_tokens=data.get("total_tokens", 0),
            created_at=data["created_at"],
        )


class RunResource(BaseResource):
    """Run management operations."""
    
    async def create(
        self,
        sandbox_id: str,
        agent_id: str,
        initial_goal: str,
        config: Dict = None,
        context: Dict = None,
    ) -> Run:
        response = await self.client._request(
            "POST",
            f"/api/v1/runs/sandboxes/{sandbox_id}/runs",
            data={
                "agent_id": agent_id,
                "initial_goal": initial_goal,
                "config": config or {},
                "context": context or {},
            },
        )
        return Run.from_dict(response.data)
    
    async def get(self, run_id: str) -> Run:
        response = await self.client._request(
            "GET",
            f"/api/v1/runs/{run_id}",
        )
        return Run.from_dict(response.data)
    
    async def list(
        self,
        sandbox_id: str = None,
        status: str = None,
        limit: int = 50,
    ) -> List[Run]:
        params = {"limit": limit}
        if sandbox_id:
            params["sandbox_id"] = sandbox_id
        if status:
            params["status"] = status
        
        response = await self.client._request(
            "GET",
            "/api/v1/runs",
            params=params,
        )
        return [Run.from_dict(r) for r in response.data]
    
    async def start(self, run_id: str) -> Run:
        response = await self.client._request(
            "POST",
            f"/api/v1/runs/{run_id}/start",
        )
        return Run.from_dict(response.data)
    
    async def cancel(self, run_id: str) -> Run:
        response = await self.client._request(
            "POST",
            f"/api/v1/runs/{run_id}/cancel",
        )
        return Run.from_dict(response.data)
    
    async def get_trace(self, run_id: str) -> Dict[str, Any]:
        response = await self.client._request(
            "GET",
            f"/api/v1/runs/{run_id}/trace",
        )
        return response.data
    
    async def wait_for_completion(
        self,
        run_id: str,
        poll_interval: float = 2.0,
        timeout: float = 3600.0,
    ) -> Run:
        """Wait for a run to complete."""
        start_time = asyncio.get_event_loop().time()
        
        while True:
            run = await self.get(run_id)
            
            if run.status in ["COMPLETED", "FAILED", "CANCELLED", "TIMEOUT"]:
                return run
            
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed >= timeout:
                raise SBaaSError(f"Timeout waiting for run {run_id}")
            
            await asyncio.sleep(poll_interval)
