"""
Legal Contracts Environment Template

Simulates a legal document management system with:
- Contract lifecycle management
- Clause analysis and extraction
- Risk assessment
- Compliance checking
- Approval workflows
- Document comparison
"""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class LegalEnvironment(BaseEnvironment):
    """
    Simulated legal document management system for
    contract review, risk assessment, and compliance agents.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Legal Contract Management",
            description="Contract lifecycle, review, and compliance management",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_contracts = self.config.get("num_contracts", 25)
        
        contract_types = [
            "NDA", "SaaS Agreement", "Employment Contract", "Vendor Agreement",
            "Licensing Agreement", "Consulting Agreement", "Partnership Agreement",
            "Lease Agreement", "Service Level Agreement", "Master Service Agreement",
        ]
        
        statuses = ["draft", "under_review", "pending_approval", "approved", "executed", "expired"]
        risk_levels = ["low", "medium", "high", "critical"]
        
        departments = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Legal", "Operations"]
        
        risky_clauses = [
            {"type": "unlimited_liability", "risk": "high", "description": "No cap on liability"},
            {"type": "auto_renewal", "risk": "medium", "description": "Automatic renewal clause"},
            {"type": "non_compete", "risk": "medium", "description": "Non-compete restrictions"},
            {"type": "ip_assignment", "risk": "high", "description": "Broad IP assignment"},
            {"type": "termination_penalty", "risk": "medium", "description": "Early termination penalties"},
            {"type": "indemnification", "risk": "high", "description": "Broad indemnification"},
            {"type": "jurisdiction", "risk": "low", "description": "Foreign jurisdiction"},
            {"type": "data_retention", "risk": "medium", "description": "Extended data retention"},
        ]
        
        contracts = {}
        for i in range(num_contracts):
            cid = f"CTR-{uuid.uuid4().hex[:8].upper()}"
            contract_type = self._rng.choice(contract_types)
            status = self._rng.choice(statuses)
            
            num_clauses = self._rng.randint(0, 4)
            flagged_clauses = self._rng.sample(risky_clauses, min(num_clauses, len(risky_clauses)))
            
            risk_score = 0
            for clause in flagged_clauses:
                if clause["risk"] == "critical":
                    risk_score += 40
                elif clause["risk"] == "high":
                    risk_score += 25
                elif clause["risk"] == "medium":
                    risk_score += 10
                else:
                    risk_score += 5
            
            overall_risk = "low"
            if risk_score >= 60:
                overall_risk = "critical"
            elif risk_score >= 40:
                overall_risk = "high"
            elif risk_score >= 20:
                overall_risk = "medium"
            
            value = round(self._rng.uniform(10000, 5000000), 2)
            
            contracts[cid] = {
                "id": cid,
                "title": f"{contract_type} - Party {i+1}",
                "type": contract_type,
                "status": status,
                "counterparty": f"Company {chr(65 + (i % 26))}{i // 26 + 1}",
                "department": self._rng.choice(departments),
                "value": value,
                "currency": "USD",
                "start_date": (datetime.now() + timedelta(days=self._rng.randint(-180, 30))).isoformat()[:10],
                "end_date": (datetime.now() + timedelta(days=self._rng.randint(30, 730))).isoformat()[:10],
                "created_at": (datetime.now() - timedelta(days=self._rng.randint(1, 90))).isoformat(),
                "flagged_clauses": flagged_clauses,
                "risk_score": risk_score,
                "overall_risk": overall_risk,
                "compliance_status": self._rng.choice(["compliant", "review_needed", "non_compliant"]),
                "assigned_reviewer": f"Lawyer {self._rng.randint(1, 5)}",
                "approval_chain": [],
                "comments": [],
                "version": self._rng.randint(1, 5),
                "attachments": self._rng.randint(0, 5),
            }
        
        compliance_rules = [
            {"id": "GDPR-001", "name": "GDPR Data Protection", "category": "privacy"},
            {"id": "SOX-001", "name": "SOX Compliance", "category": "financial"},
            {"id": "HIPAA-001", "name": "HIPAA Requirements", "category": "healthcare"},
            {"id": "PCI-001", "name": "PCI DSS Compliance", "category": "payment"},
            {"id": "CCPA-001", "name": "CCPA Privacy Rights", "category": "privacy"},
        ]
        
        self.state = EnvironmentState(
            step=0,
            data={
                "contracts": contracts,
                "compliance_rules": compliance_rules,
                "clause_library": risky_clauses,
                "pending_approvals": [c["id"] for c in contracts.values() if c["status"] == "pending_approval"],
                "expiring_soon": [],
                "audit_log": [],
            },
        )
        
        expiring = []
        for c in contracts.values():
            try:
                end = datetime.fromisoformat(c["end_date"])
                if end - datetime.now() < timedelta(days=30):
                    expiring.append(c["id"])
            except:
                pass
        self.state.data["expiring_soon"] = expiring
        
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        contracts = self.state.data["contracts"]
        
        high_risk = [c for c in contracts.values() if c["overall_risk"] in ["high", "critical"]]
        pending = [c for c in contracts.values() if c["status"] == "pending_approval"]
        under_review = [c for c in contracts.values() if c["status"] == "under_review"]
        
        total_value = sum(c["value"] for c in contracts.values() if c["status"] in ["approved", "executed"])
        
        return Observation(
            visible_state={
                "total_contracts": len(contracts),
                "pending_approvals": len(pending),
                "under_review": len(under_review),
                "high_risk_contracts": len(high_risk),
                "expiring_soon": len(self.state.data["expiring_soon"]),
                "total_contract_value": round(total_value, 2),
            },
            events=[],
            messages=[
                f"{len(high_risk)} contracts flagged as high/critical risk",
                f"{len(pending)} contracts pending approval",
            ] if high_risk or pending else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_contract", "analyze_contract", "assess_risk",
            "check_compliance", "approve_contract", "reject_contract",
            "request_changes", "add_comment", "compare_contracts",
            "extract_clauses", "search_contracts", "generate_report",
            "assign_reviewer", "escalate_review",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        
        try:
            result = handler(action.parameters)
            self.state.data["audit_log"].append({
                "action": action.action_type,
                "params": action.parameters,
                "timestamp": datetime.now().isoformat(),
                "success": result.success,
            })
            return result
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_contract(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        return ActionOutcome(
            success=True,
            effects=[{"type": "contract_details", "contract": contract}],
        )
    
    def _action_analyze_contract(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        analysis = {
            "contract_id": contract_id,
            "type": contract["type"],
            "value_assessment": "high" if contract["value"] > 500000 else "medium" if contract["value"] > 100000 else "low",
            "flagged_clauses": contract["flagged_clauses"],
            "risk_score": contract["risk_score"],
            "overall_risk": contract["overall_risk"],
            "term_length_days": self._calculate_term_length(contract),
            "recommendations": self._generate_recommendations(contract),
        }
        
        return ActionOutcome(
            success=True,
            effects=[{"type": "contract_analysis", "analysis": analysis}],
        )
    
    def _calculate_term_length(self, contract: Dict) -> int:
        try:
            start = datetime.fromisoformat(contract["start_date"])
            end = datetime.fromisoformat(contract["end_date"])
            return (end - start).days
        except:
            return 365
    
    def _generate_recommendations(self, contract: Dict) -> List[str]:
        recs = []
        for clause in contract["flagged_clauses"]:
            if clause["risk"] in ["high", "critical"]:
                recs.append(f"Negotiate {clause['type']}: {clause['description']}")
        if contract["overall_risk"] in ["high", "critical"]:
            recs.append("Require senior legal review before approval")
        if contract["value"] > 1000000:
            recs.append("Obtain executive sign-off for high-value contract")
        return recs
    
    def _action_assess_risk(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        risk_factors = []
        for clause in contract["flagged_clauses"]:
            risk_factors.append({
                "factor": clause["type"],
                "level": clause["risk"],
                "description": clause["description"],
                "mitigation": f"Negotiate to limit or remove {clause['type']}",
            })
        
        if contract["value"] > 1000000:
            risk_factors.append({
                "factor": "high_value",
                "level": "medium",
                "description": f"Contract value ${contract['value']:,.2f} exceeds threshold",
                "mitigation": "Ensure adequate insurance and guarantees",
            })
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "risk_assessment",
                "contract_id": contract_id,
                "overall_risk": contract["overall_risk"],
                "risk_score": contract["risk_score"],
                "risk_factors": risk_factors,
            }],
        )
    
    def _action_check_compliance(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        rules = params.get("rules", [])
        
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        all_rules = self.state.data["compliance_rules"]
        if rules:
            all_rules = [r for r in all_rules if r["id"] in rules]
        
        results = []
        for rule in all_rules:
            status = self._rng.choice(["compliant", "review_needed", "non_compliant"])
            results.append({
                "rule_id": rule["id"],
                "rule_name": rule["name"],
                "status": status,
                "notes": f"Automated check for {rule['category']}",
            })
        
        overall = "compliant"
        if any(r["status"] == "non_compliant" for r in results):
            overall = "non_compliant"
        elif any(r["status"] == "review_needed" for r in results):
            overall = "review_needed"
        
        contract["compliance_status"] = overall
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{
                "type": "compliance_check",
                "contract_id": contract_id,
                "overall_status": overall,
                "results": results,
            }],
        )
    
    def _action_approve_contract(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        approver = params.get("approver", "System")
        comments = params.get("comments", "")
        
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        if contract["status"] not in ["under_review", "pending_approval"]:
            return ActionOutcome(success=False, error=f"Contract is {contract['status']}, cannot approve")
        
        if contract["overall_risk"] in ["high", "critical"]:
            return ActionOutcome(
                success=False,
                error="High/critical risk contracts require executive approval",
            )
        
        contract["status"] = "approved"
        contract["approval_chain"].append({
            "approver": approver,
            "action": "approved",
            "timestamp": datetime.now().isoformat(),
            "comments": comments,
        })
        self.state.version += 1
        
        if contract_id in self.state.data["pending_approvals"]:
            self.state.data["pending_approvals"].remove(contract_id)
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "contract_approved", "contract_id": contract_id, "approver": approver}],
        )
    
    def _action_reject_contract(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        reason = params.get("reason", "Does not meet requirements")
        
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        contract["status"] = "draft"
        contract["approval_chain"].append({
            "approver": params.get("reviewer", "System"),
            "action": "rejected",
            "timestamp": datetime.now().isoformat(),
            "reason": reason,
        })
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "contract_rejected", "contract_id": contract_id, "reason": reason}],
        )
    
    def _action_request_changes(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        changes = params.get("changes", [])
        
        contract = self.state.data["contracts"].get(contract_id)
        
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        contract["status"] = "under_review"
        contract["comments"].append({
            "type": "change_request",
            "changes": changes,
            "timestamp": datetime.now().isoformat(),
        })
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "changes_requested", "contract_id": contract_id, "changes": changes}],
        )
    
    def _action_search_contracts(self, params: Dict) -> ActionOutcome:
        query = params.get("query", "").lower()
        contract_type = params.get("type")
        status = params.get("status")
        risk_level = params.get("risk_level")
        
        contracts = self.state.data["contracts"]
        results = []
        
        for c in contracts.values():
            if query and query not in c["title"].lower() and query not in c["counterparty"].lower():
                continue
            if contract_type and c["type"] != contract_type:
                continue
            if status and c["status"] != status:
                continue
            if risk_level and c["overall_risk"] != risk_level:
                continue
            results.append({
                "id": c["id"],
                "title": c["title"],
                "type": c["type"],
                "status": c["status"],
                "risk": c["overall_risk"],
                "value": c["value"],
            })
        
        return ActionOutcome(
            success=True,
            effects=[{"type": "search_results", "count": len(results), "contracts": results[:20]}],
        )
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        report_type = params.get("report_type", "summary")
        contracts = self.state.data["contracts"]
        
        if report_type == "risk":
            by_risk = {"low": 0, "medium": 0, "high": 0, "critical": 0}
            for c in contracts.values():
                by_risk[c["overall_risk"]] += 1
            return ActionOutcome(
                success=True,
                effects=[{"type": "risk_report", "distribution": by_risk}],
            )
        
        elif report_type == "compliance":
            by_status = {"compliant": 0, "review_needed": 0, "non_compliant": 0}
            for c in contracts.values():
                by_status[c["compliance_status"]] += 1
            return ActionOutcome(
                success=True,
                effects=[{"type": "compliance_report", "distribution": by_status}],
            )
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "summary_report",
                "total_contracts": len(contracts),
                "total_value": sum(c["value"] for c in contracts.values()),
                "pending": len([c for c in contracts.values() if c["status"] == "pending_approval"]),
            }],
        )
    
    def _action_add_comment(self, params: Dict) -> ActionOutcome:
        contract_id = params.get("contract_id")
        comment = params.get("comment", "")
        
        contract = self.state.data["contracts"].get(contract_id)
        if not contract:
            return ActionOutcome(success=False, error=f"Contract {contract_id} not found")
        
        contract["comments"].append({
            "text": comment,
            "author": params.get("author", "System"),
            "timestamp": datetime.now().isoformat(),
        })
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "comment_added", "contract_id": contract_id}],
        )
