"""
Cybersecurity Environment Template

Simulates security operations with:
- Threat detection and response
- Vulnerability management
- Security incident handling
- Access control monitoring
- Compliance auditing
"""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, Set

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class CybersecurityEnvironment(BaseEnvironment):
    """Simulated security operations center (SOC) environment."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Cybersecurity SOC",
            description="Threat detection, incident response, and security monitoring",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_alerts = self.config.get("num_alerts", 25)
        num_vulnerabilities = self.config.get("num_vulnerabilities", 15)
        
        threat_types = ["malware", "phishing", "brute_force", "data_exfiltration", "ransomware", "insider_threat"]
        severities = ["critical", "high", "medium", "low", "info"]
        
        alerts = {}
        for i in range(num_alerts):
            aid = f"ALT-{uuid.uuid4().hex[:6].upper()}"
            alerts[aid] = {
                "id": aid,
                "type": self._rng.choice(threat_types),
                "severity": self._rng.choice(severities),
                "status": self._rng.choice(["new", "investigating", "contained", "resolved"]),
                "source_ip": f"192.168.{self._rng.randint(1,255)}.{self._rng.randint(1,255)}",
                "target": f"server-{self._rng.randint(1,50)}",
                "detected_at": (datetime.now() - timedelta(hours=self._rng.randint(1, 72))).isoformat(),
                "ioc_count": self._rng.randint(1, 10),
                "assignee": f"analyst-{self._rng.randint(1, 5)}" if self._rng.random() > 0.3 else None,
            }
        
        vulnerabilities = {}
        for i in range(num_vulnerabilities):
            vid = f"VUL-{uuid.uuid4().hex[:6].upper()}"
            vulnerabilities[vid] = {
                "id": vid,
                "cve": f"CVE-2024-{self._rng.randint(1000, 9999)}",
                "severity": self._rng.choice(["critical", "high", "medium", "low"]),
                "cvss_score": round(self._rng.uniform(4.0, 10.0), 1),
                "affected_assets": self._rng.randint(1, 50),
                "status": self._rng.choice(["open", "patching", "mitigated", "accepted"]),
                "discovered_at": (datetime.now() - timedelta(days=self._rng.randint(1, 30))).isoformat()[:10],
                "exploit_available": self._rng.random() > 0.7,
            }
        
        assets = {}
        for i in range(20):
            asid = f"AST-{uuid.uuid4().hex[:6].upper()}"
            assets[asid] = {
                "id": asid,
                "name": f"server-{i+1}",
                "type": self._rng.choice(["server", "workstation", "network_device", "database"]),
                "criticality": self._rng.choice(["critical", "high", "medium", "low"]),
                "last_scan": (datetime.now() - timedelta(days=self._rng.randint(1, 14))).isoformat()[:10],
                "vulnerabilities_count": self._rng.randint(0, 10),
            }
        
        self.state = EnvironmentState(
            step=0,
            data={
                "alerts": alerts,
                "vulnerabilities": vulnerabilities,
                "assets": assets,
                "incidents": {},
                "blocked_ips": [],
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        alerts = self.state.data["alerts"]
        vulns = self.state.data["vulnerabilities"]
        
        critical_alerts = [a for a in alerts.values() if a["severity"] == "critical" and a["status"] == "new"]
        unassigned = [a for a in alerts.values() if a["status"] == "new" and not a["assignee"]]
        critical_vulns = [v for v in vulns.values() if v["severity"] == "critical" and v["status"] == "open"]
        
        return Observation(
            visible_state={
                "total_alerts": len(alerts),
                "critical_alerts": len(critical_alerts),
                "unassigned_alerts": len(unassigned),
                "open_vulnerabilities": len([v for v in vulns.values() if v["status"] == "open"]),
                "critical_vulnerabilities": len(critical_vulns),
                "blocked_ips": len(self.state.data["blocked_ips"]),
            },
            events=[],
            messages=[f"CRITICAL: {len(critical_alerts)} critical alerts require attention"] if critical_alerts else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_alert", "investigate_alert", "contain_threat", "resolve_alert",
            "block_ip", "unblock_ip", "view_vulnerability", "patch_vulnerability",
            "scan_asset", "create_incident", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_alert(self, params: Dict) -> ActionOutcome:
        alert_id = params.get("alert_id")
        alert = self.state.data["alerts"].get(alert_id)
        if not alert:
            return ActionOutcome(success=False, error=f"Alert {alert_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "alert_details", "alert": alert}])
    
    def _action_investigate_alert(self, params: Dict) -> ActionOutcome:
        alert_id = params.get("alert_id")
        analyst = params.get("analyst", "analyst-1")
        alert = self.state.data["alerts"].get(alert_id)
        if not alert:
            return ActionOutcome(success=False, error=f"Alert {alert_id} not found")
        alert["status"] = "investigating"
        alert["assignee"] = analyst
        alert["investigation_started"] = datetime.now().isoformat()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "investigation_started"}])
    
    def _action_contain_threat(self, params: Dict) -> ActionOutcome:
        alert_id = params.get("alert_id")
        action_taken = params.get("action", "isolate")
        alert = self.state.data["alerts"].get(alert_id)
        if not alert:
            return ActionOutcome(success=False, error=f"Alert {alert_id} not found")
        alert["status"] = "contained"
        alert["containment_action"] = action_taken
        if alert["source_ip"] not in self.state.data["blocked_ips"]:
            self.state.data["blocked_ips"].append(alert["source_ip"])
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "threat_contained", "ip_blocked": alert["source_ip"]}])
    
    def _action_resolve_alert(self, params: Dict) -> ActionOutcome:
        alert_id = params.get("alert_id")
        resolution = params.get("resolution", "Threat eliminated")
        alert = self.state.data["alerts"].get(alert_id)
        if not alert:
            return ActionOutcome(success=False, error=f"Alert {alert_id} not found")
        alert["status"] = "resolved"
        alert["resolution"] = resolution
        alert["resolved_at"] = datetime.now().isoformat()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "alert_resolved"}])
    
    def _action_block_ip(self, params: Dict) -> ActionOutcome:
        ip = params.get("ip")
        reason = params.get("reason", "Malicious activity")
        if ip in self.state.data["blocked_ips"]:
            return ActionOutcome(success=False, error="IP already blocked")
        self.state.data["blocked_ips"].append(ip)
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "ip_blocked", "ip": ip}])
    
    def _action_unblock_ip(self, params: Dict) -> ActionOutcome:
        ip = params.get("ip")
        if ip not in self.state.data["blocked_ips"]:
            return ActionOutcome(success=False, error="IP not in blocklist")
        self.state.data["blocked_ips"].remove(ip)
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "ip_unblocked", "ip": ip}])
    
    def _action_view_vulnerability(self, params: Dict) -> ActionOutcome:
        vuln_id = params.get("vulnerability_id")
        vuln = self.state.data["vulnerabilities"].get(vuln_id)
        if not vuln:
            return ActionOutcome(success=False, error=f"Vulnerability {vuln_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "vulnerability_details", "vulnerability": vuln}])
    
    def _action_patch_vulnerability(self, params: Dict) -> ActionOutcome:
        vuln_id = params.get("vulnerability_id")
        vuln = self.state.data["vulnerabilities"].get(vuln_id)
        if not vuln:
            return ActionOutcome(success=False, error=f"Vulnerability {vuln_id} not found")
        vuln["status"] = "mitigated"
        vuln["patched_at"] = datetime.now().isoformat()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "vulnerability_patched"}])
    
    def _action_create_incident(self, params: Dict) -> ActionOutcome:
        alert_ids = params.get("alert_ids", [])
        title = params.get("title", "Security Incident")
        severity = params.get("severity", "high")
        
        inc_id = f"INC-{uuid.uuid4().hex[:6].upper()}"
        self.state.data["incidents"][inc_id] = {
            "id": inc_id,
            "title": title,
            "severity": severity,
            "status": "open",
            "related_alerts": alert_ids,
            "created_at": datetime.now().isoformat(),
        }
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "incident_created", "incident_id": inc_id}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        alerts = self.state.data["alerts"]
        vulns = self.state.data["vulnerabilities"]
        
        by_severity = {}
        for a in alerts.values():
            by_severity[a["severity"]] = by_severity.get(a["severity"], 0) + 1
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "security_report",
                "total_alerts": len(alerts),
                "alerts_by_severity": by_severity,
                "open_vulnerabilities": len([v for v in vulns.values() if v["status"] == "open"]),
                "blocked_ips": len(self.state.data["blocked_ips"]),
                "incidents": len(self.state.data["incidents"]),
            }],
        )
