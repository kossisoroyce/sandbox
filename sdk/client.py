"""
SBaaS Python SDK

Synchronous client for the SBaaS Control Plane API.
For async operations, use AsyncSBaaSClient from async_client module.
"""

import requests
from typing import Dict, Any, Optional, List
from dataclasses import dataclass


class SBaaSError(Exception):
    """Base exception for SBaaS SDK errors."""
    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


@dataclass
class Sandbox:
    id: str
    name: str
    status: str
    isolation_level: str
    description: Optional[str] = None
    endpoint: Optional[str] = None


@dataclass  
class Agent:
    id: str
    name: str
    agent_type: str
    tools: List[str]


@dataclass
class Run:
    id: str
    sandbox_id: str
    agent_id: str
    status: str
    initial_goal: str
    current_step: int = 0
    total_tokens: int = 0


class SBaaSClient:
    """
    Synchronous client for the SBaaS Control Plane API.
    
    Usage:
        client = SBaaSClient(api_key="your-api-key")
        sandbox = client.create_sandbox(name="test")
        client.start_sandbox(sandbox.id)
    """
    
    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        api_key: str = None,
        token: str = None,
        timeout: float = 30.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = {"Content-Type": "application/json"}
        
        if api_key:
            self.headers["X-API-Key"] = api_key
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
    
    def _request(
        self,
        method: str,
        path: str,
        data: Dict = None,
        params: Dict = None,
    ) -> Dict:
        url = f"{self.base_url}{path}"
        
        try:
            response = requests.request(
                method=method,
                url=url,
                json=data,
                params=params,
                headers=self.headers,
                timeout=self.timeout,
            )
            
            if not response.ok:
                error_msg = response.json().get("detail", response.text)
                raise SBaaSError(error_msg, response.status_code)
            
            return response.json() if response.content else {}
            
        except requests.RequestException as e:
            raise SBaaSError(str(e))
    
    # Health
    def health(self) -> Dict:
        return self._request("GET", "/health")
    
    # Sandboxes
    def create_sandbox(
        self,
        name: str,
        description: str = None,
        template_id: str = None,
        isolation_level: str = "L2_CONTAINER",
    ) -> Sandbox:
        data = self._request("POST", "/api/v1/sandboxes", {
            "name": name,
            "description": description,
            "template_id": template_id,
            "isolation_level": isolation_level,
        })
        return Sandbox(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            isolation_level=data["isolation_level"],
            description=data.get("description"),
            endpoint=data.get("endpoint"),
        )
    
    def get_sandbox(self, sandbox_id: str) -> Sandbox:
        data = self._request("GET", f"/api/v1/sandboxes/{sandbox_id}")
        return Sandbox(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            isolation_level=data["isolation_level"],
            description=data.get("description"),
            endpoint=data.get("endpoint"),
        )
    
    def list_sandboxes(self, status: str = None, limit: int = 50) -> List[Sandbox]:
        params = {"limit": limit}
        if status:
            params["status"] = status
        data = self._request("GET", "/api/v1/sandboxes", params=params)
        return [
            Sandbox(
                id=s["id"],
                name=s["name"],
                status=s["status"],
                isolation_level=s["isolation_level"],
            )
            for s in data
        ]
    
    def start_sandbox(self, sandbox_id: str) -> Sandbox:
        data = self._request("POST", f"/api/v1/sandboxes/{sandbox_id}/start")
        return Sandbox(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            isolation_level=data["isolation_level"],
            endpoint=data.get("endpoint"),
        )
    
    def stop_sandbox(self, sandbox_id: str) -> Sandbox:
        data = self._request("POST", f"/api/v1/sandboxes/{sandbox_id}/stop")
        return Sandbox(
            id=data["id"],
            name=data["name"],
            status=data["status"],
            isolation_level=data["isolation_level"],
        )
    
    def delete_sandbox(self, sandbox_id: str) -> None:
        self._request("DELETE", f"/api/v1/sandboxes/{sandbox_id}")
    
    # Agents
    def create_agent(
        self,
        name: str,
        agent_type: str = "react",
        tools: List[str] = None,
    ) -> Agent:
        data = self._request("POST", "/api/v1/agents", {
            "name": name,
            "agent_type": agent_type,
            "tools": tools or [],
        })
        return Agent(
            id=data["id"],
            name=data["name"],
            agent_type=data["agent_type"],
            tools=data.get("tools", []),
        )
    
    def get_agent(self, agent_id: str) -> Agent:
        data = self._request("GET", f"/api/v1/agents/{agent_id}")
        return Agent(
            id=data["id"],
            name=data["name"],
            agent_type=data["agent_type"],
            tools=data.get("tools", []),
        )
    
    def list_agents(self, limit: int = 50) -> List[Agent]:
        data = self._request("GET", "/api/v1/agents", params={"limit": limit})
        return [
            Agent(id=a["id"], name=a["name"], agent_type=a["agent_type"], tools=a.get("tools", []))
            for a in data
        ]
    
    # Runs
    def create_run(
        self,
        sandbox_id: str,
        agent_id: str,
        initial_goal: str,
        config: Dict[str, Any] = None,
    ) -> Run:
        data = self._request("POST", f"/api/v1/runs/sandboxes/{sandbox_id}/runs", {
            "agent_id": agent_id,
            "initial_goal": initial_goal,
            "config": config or {},
        })
        return Run(
            id=data["id"],
            sandbox_id=data["sandbox_id"],
            agent_id=data["agent_id"],
            status=data["status"],
            initial_goal=data["initial_goal"],
            current_step=data.get("current_step", 0),
            total_tokens=data.get("total_tokens", 0),
        )
    
    def get_run(self, run_id: str) -> Run:
        data = self._request("GET", f"/api/v1/runs/{run_id}")
        return Run(
            id=data["id"],
            sandbox_id=data["sandbox_id"],
            agent_id=data["agent_id"],
            status=data["status"],
            initial_goal=data["initial_goal"],
            current_step=data.get("current_step", 0),
            total_tokens=data.get("total_tokens", 0),
        )
    
    def start_run(self, run_id: str) -> Run:
        data = self._request("POST", f"/api/v1/runs/{run_id}/start")
        return Run(
            id=data["id"],
            sandbox_id=data["sandbox_id"],
            agent_id=data["agent_id"],
            status=data["status"],
            initial_goal=data["initial_goal"],
        )
    
    def cancel_run(self, run_id: str) -> Run:
        data = self._request("POST", f"/api/v1/runs/{run_id}/cancel")
        return Run(
            id=data["id"],
            sandbox_id=data["sandbox_id"],
            agent_id=data["agent_id"],
            status=data["status"],
            initial_goal=data["initial_goal"],
        )
    
    def get_run_trace(self, run_id: str) -> Dict:
        return self._request("GET", f"/api/v1/runs/{run_id}/trace")
