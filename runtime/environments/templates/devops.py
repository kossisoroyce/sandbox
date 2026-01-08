"""
DevOps Environment Template

Simulates infrastructure management with:
- Service deployment and scaling
- Incident response
- Resource monitoring
- Configuration management
- CI/CD pipeline operations
"""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Set

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class DevOpsEnvironment(BaseEnvironment):
    """Simulated infrastructure and DevOps management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="DevOps Infrastructure",
            description="Infrastructure management, deployments, and incident response",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_services = self.config.get("num_services", 15)
        num_incidents = self.config.get("num_incidents", 5)
        
        services = {}
        service_names = [
            "api-gateway", "auth-service", "user-service", "payment-service",
            "notification-service", "search-service", "analytics-service",
            "media-service", "cache-layer", "message-queue", "database-primary",
            "database-replica", "load-balancer", "cdn-edge", "monitoring-stack",
        ]
        
        for i, name in enumerate(service_names[:num_services]):
            sid = f"SVC-{uuid.uuid4().hex[:6].upper()}"
            services[sid] = {
                "id": sid,
                "name": name,
                "status": self._rng.choice(["healthy", "healthy", "healthy", "degraded", "down"]),
                "version": f"v{self._rng.randint(1,5)}.{self._rng.randint(0,9)}.{self._rng.randint(0,99)}",
                "replicas": self._rng.randint(1, 10),
                "desired_replicas": self._rng.randint(2, 10),
                "cpu_usage": round(self._rng.uniform(10, 95), 1),
                "memory_usage": round(self._rng.uniform(20, 90), 1),
                "requests_per_sec": self._rng.randint(100, 10000),
                "error_rate": round(self._rng.uniform(0, 5), 2),
                "latency_p99_ms": self._rng.randint(10, 500),
                "last_deployed": (datetime.now() - timedelta(days=self._rng.randint(0, 30))).isoformat(),
                "environment": self._rng.choice(["production", "staging", "development"]),
            }
        
        incidents = {}
        severities = ["critical", "high", "medium", "low"]
        for i in range(num_incidents):
            iid = f"INC-{uuid.uuid4().hex[:6].upper()}"
            incidents[iid] = {
                "id": iid,
                "title": f"Incident {i+1}: {self._rng.choice(['High latency', 'Service down', 'Memory leak', 'Connection timeout'])}",
                "severity": self._rng.choice(severities),
                "status": self._rng.choice(["open", "investigating", "mitigating", "resolved"]),
                "affected_services": self._rng.sample(list(services.keys()), min(3, len(services))),
                "created_at": (datetime.now() - timedelta(hours=self._rng.randint(1, 48))).isoformat(),
                "assignee": f"oncall-{self._rng.randint(1, 5)}",
                "timeline": [],
            }
        
        pipelines = {}
        for i in range(5):
            pid = f"PL-{uuid.uuid4().hex[:6].upper()}"
            pipelines[pid] = {
                "id": pid,
                "name": f"deploy-{list(services.values())[i % len(services)]['name']}",
                "status": self._rng.choice(["success", "running", "failed", "pending"]),
                "branch": self._rng.choice(["main", "develop", "feature/new-feature"]),
                "commit": uuid.uuid4().hex[:7],
                "started_at": (datetime.now() - timedelta(minutes=self._rng.randint(5, 120))).isoformat(),
                "stages": ["build", "test", "deploy-staging", "deploy-prod"],
                "current_stage": self._rng.randint(0, 3),
            }
        
        self.state = EnvironmentState(
            step=0,
            data={
                "services": services,
                "incidents": incidents,
                "pipelines": pipelines,
                "alerts": [],
                "deployments_today": self._rng.randint(5, 20),
                "uptime_percentage": round(self._rng.uniform(99.0, 99.99), 2),
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        services = self.state.data["services"]
        incidents = self.state.data["incidents"]
        
        unhealthy = [s for s in services.values() if s["status"] != "healthy"]
        open_incidents = [i for i in incidents.values() if i["status"] != "resolved"]
        critical = [i for i in open_incidents if i["severity"] == "critical"]
        
        return Observation(
            visible_state={
                "total_services": len(services),
                "healthy_services": len(services) - len(unhealthy),
                "open_incidents": len(open_incidents),
                "critical_incidents": len(critical),
                "uptime": self.state.data["uptime_percentage"],
                "deployments_today": self.state.data["deployments_today"],
            },
            events=[],
            messages=[f"CRITICAL: {len(critical)} critical incidents"] if critical else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "get_service_status", "scale_service", "restart_service", "rollback_service",
            "view_incident", "acknowledge_incident", "resolve_incident", "escalate_incident",
            "view_pipeline", "trigger_pipeline", "cancel_pipeline",
            "get_metrics", "check_health", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_get_service_status(self, params: Dict) -> ActionOutcome:
        service_id = params.get("service_id")
        service = self.state.data["services"].get(service_id)
        if not service:
            return ActionOutcome(success=False, error=f"Service {service_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "service_status", "service": service}])
    
    def _action_scale_service(self, params: Dict) -> ActionOutcome:
        service_id = params.get("service_id")
        replicas = params.get("replicas", 1)
        service = self.state.data["services"].get(service_id)
        if not service:
            return ActionOutcome(success=False, error=f"Service {service_id} not found")
        old_replicas = service["replicas"]
        service["desired_replicas"] = replicas
        service["replicas"] = replicas
        self.state.version += 1
        return ActionOutcome(
            success=True, state_changed=True,
            effects=[{"type": "service_scaled", "service_id": service_id, "from": old_replicas, "to": replicas}],
        )
    
    def _action_restart_service(self, params: Dict) -> ActionOutcome:
        service_id = params.get("service_id")
        service = self.state.data["services"].get(service_id)
        if not service:
            return ActionOutcome(success=False, error=f"Service {service_id} not found")
        service["status"] = "healthy"
        service["cpu_usage"] = round(self._rng.uniform(10, 40), 1)
        service["memory_usage"] = round(self._rng.uniform(20, 50), 1)
        self.state.version += 1
        return ActionOutcome(
            success=True, state_changed=True,
            effects=[{"type": "service_restarted", "service_id": service_id}],
        )
    
    def _action_rollback_service(self, params: Dict) -> ActionOutcome:
        service_id = params.get("service_id")
        service = self.state.data["services"].get(service_id)
        if not service:
            return ActionOutcome(success=False, error=f"Service {service_id} not found")
        old_version = service["version"]
        parts = old_version.split(".")
        parts[-1] = str(max(0, int(parts[-1]) - 1))
        service["version"] = ".".join(parts)
        service["status"] = "healthy"
        self.state.version += 1
        return ActionOutcome(
            success=True, state_changed=True,
            effects=[{"type": "service_rolled_back", "from": old_version, "to": service["version"]}],
        )
    
    def _action_view_incident(self, params: Dict) -> ActionOutcome:
        incident_id = params.get("incident_id")
        incident = self.state.data["incidents"].get(incident_id)
        if not incident:
            return ActionOutcome(success=False, error=f"Incident {incident_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "incident_details", "incident": incident}])
    
    def _action_acknowledge_incident(self, params: Dict) -> ActionOutcome:
        incident_id = params.get("incident_id")
        incident = self.state.data["incidents"].get(incident_id)
        if not incident:
            return ActionOutcome(success=False, error=f"Incident {incident_id} not found")
        incident["status"] = "investigating"
        incident["timeline"].append({"action": "acknowledged", "timestamp": datetime.now().isoformat()})
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "incident_acknowledged"}])
    
    def _action_resolve_incident(self, params: Dict) -> ActionOutcome:
        incident_id = params.get("incident_id")
        resolution = params.get("resolution", "Issue resolved")
        incident = self.state.data["incidents"].get(incident_id)
        if not incident:
            return ActionOutcome(success=False, error=f"Incident {incident_id} not found")
        incident["status"] = "resolved"
        incident["resolution"] = resolution
        incident["resolved_at"] = datetime.now().isoformat()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "incident_resolved"}])
    
    def _action_get_metrics(self, params: Dict) -> ActionOutcome:
        service_id = params.get("service_id")
        service = self.state.data["services"].get(service_id)
        if not service:
            return ActionOutcome(success=False, error=f"Service {service_id} not found")
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "service_metrics",
                "cpu": service["cpu_usage"],
                "memory": service["memory_usage"],
                "requests_per_sec": service["requests_per_sec"],
                "error_rate": service["error_rate"],
                "latency_p99": service["latency_p99_ms"],
            }],
        )
    
    def _action_check_health(self, params: Dict) -> ActionOutcome:
        services = self.state.data["services"]
        health_report = []
        for s in services.values():
            health_report.append({
                "id": s["id"], "name": s["name"], "status": s["status"],
                "cpu": s["cpu_usage"], "memory": s["memory_usage"],
            })
        return ActionOutcome(success=True, effects=[{"type": "health_check", "services": health_report}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        services = self.state.data["services"]
        incidents = self.state.data["incidents"]
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "ops_report",
                "total_services": len(services),
                "healthy": len([s for s in services.values() if s["status"] == "healthy"]),
                "total_incidents": len(incidents),
                "resolved": len([i for i in incidents.values() if i["status"] == "resolved"]),
                "uptime": self.state.data["uptime_percentage"],
            }],
        )
