"""
Insurance Claims Environment Template

Simulates insurance operations with:
- Claims processing
- Policy management
- Fraud detection
- Underwriting
- Customer service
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


class InsuranceEnvironment(BaseEnvironment):
    """Simulated insurance claims and policy management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Insurance Claims",
            description="Claims processing, fraud detection, and policy management",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_claims = self.config.get("num_claims", 30)
        num_policies = self.config.get("num_policies", 50)
        
        policy_types = ["auto", "home", "health", "life", "business"]
        
        policies = {}
        for i in range(num_policies):
            pid = f"POL-{uuid.uuid4().hex[:6].upper()}"
            ptype = self._rng.choice(policy_types)
            policies[pid] = {
                "id": pid,
                "type": ptype,
                "holder_name": f"Customer {i+1}",
                "premium": round(self._rng.uniform(500, 5000), 2),
                "coverage": round(self._rng.uniform(50000, 500000), 2),
                "status": self._rng.choice(["active", "active", "active", "pending", "lapsed"]),
                "start_date": (datetime.now() - timedelta(days=self._rng.randint(30, 365))).isoformat()[:10],
                "risk_score": round(self._rng.uniform(1, 10), 1),
            }
        
        claims = {}
        policy_ids = list(policies.keys())
        statuses = ["submitted", "under_review", "approved", "denied", "paid"]
        
        for i in range(num_claims):
            cid = f"CLM-{uuid.uuid4().hex[:6].upper()}"
            pol_id = self._rng.choice(policy_ids)
            amount = round(self._rng.uniform(500, 50000), 2)
            fraud_score = round(self._rng.uniform(0, 1), 2)
            
            claims[cid] = {
                "id": cid,
                "policy_id": pol_id,
                "type": policies[pol_id]["type"],
                "amount": amount,
                "status": self._rng.choice(statuses[:3]),
                "description": f"Claim for {policies[pol_id]['type']} incident",
                "submitted_date": (datetime.now() - timedelta(days=self._rng.randint(1, 30))).isoformat()[:10],
                "fraud_score": fraud_score,
                "flagged": fraud_score > 0.7,
                "documents": self._rng.randint(1, 5),
                "adjuster": f"Adjuster {self._rng.randint(1, 10)}",
                "notes": [],
            }
        
        self.state = EnvironmentState(
            step=0,
            data={
                "claims": claims,
                "policies": policies,
                "total_claims_value": sum(c["amount"] for c in claims.values()),
                "approved_today": self._rng.randint(5, 15),
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        claims = self.state.data["claims"]
        
        pending = [c for c in claims.values() if c["status"] == "under_review"]
        flagged = [c for c in claims.values() if c["flagged"]]
        submitted = [c for c in claims.values() if c["status"] == "submitted"]
        
        return Observation(
            visible_state={
                "total_claims": len(claims),
                "pending_review": len(pending),
                "new_submissions": len(submitted),
                "flagged_fraud": len(flagged),
                "approved_today": self.state.data["approved_today"],
            },
            events=[],
            messages=[f"{len(flagged)} claims flagged for fraud review"] if flagged else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_claim", "review_claim", "approve_claim", "deny_claim",
            "flag_fraud", "request_documents", "view_policy",
            "calculate_payout", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_claim(self, params: Dict) -> ActionOutcome:
        claim_id = params.get("claim_id")
        claim = self.state.data["claims"].get(claim_id)
        if not claim:
            return ActionOutcome(success=False, error=f"Claim {claim_id} not found")
        policy = self.state.data["policies"].get(claim["policy_id"], {})
        return ActionOutcome(
            success=True,
            effects=[{"type": "claim_details", "claim": claim, "policy_holder": policy.get("holder_name")}],
        )
    
    def _action_review_claim(self, params: Dict) -> ActionOutcome:
        claim_id = params.get("claim_id")
        claim = self.state.data["claims"].get(claim_id)
        if not claim:
            return ActionOutcome(success=False, error=f"Claim {claim_id} not found")
        claim["status"] = "under_review"
        claim["review_started"] = datetime.now().isoformat()
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "claim_in_review"}])
    
    def _action_approve_claim(self, params: Dict) -> ActionOutcome:
        claim_id = params.get("claim_id")
        payout = params.get("payout_amount")
        claim = self.state.data["claims"].get(claim_id)
        if not claim:
            return ActionOutcome(success=False, error=f"Claim {claim_id} not found")
        if claim["flagged"]:
            return ActionOutcome(success=False, error="Cannot approve flagged claim without fraud review")
        claim["status"] = "approved"
        claim["payout_amount"] = payout or claim["amount"]
        claim["approved_date"] = datetime.now().isoformat()
        self.state.data["approved_today"] += 1
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "claim_approved", "payout": claim["payout_amount"]}])
    
    def _action_deny_claim(self, params: Dict) -> ActionOutcome:
        claim_id = params.get("claim_id")
        reason = params.get("reason", "Does not meet policy criteria")
        claim = self.state.data["claims"].get(claim_id)
        if not claim:
            return ActionOutcome(success=False, error=f"Claim {claim_id} not found")
        claim["status"] = "denied"
        claim["denial_reason"] = reason
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "claim_denied", "reason": reason}])
    
    def _action_flag_fraud(self, params: Dict) -> ActionOutcome:
        claim_id = params.get("claim_id")
        reason = params.get("reason", "Suspicious activity")
        claim = self.state.data["claims"].get(claim_id)
        if not claim:
            return ActionOutcome(success=False, error=f"Claim {claim_id} not found")
        claim["flagged"] = True
        claim["fraud_reason"] = reason
        claim["fraud_score"] = max(claim["fraud_score"], 0.8)
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "claim_flagged"}])
    
    def _action_view_policy(self, params: Dict) -> ActionOutcome:
        policy_id = params.get("policy_id")
        policy = self.state.data["policies"].get(policy_id)
        if not policy:
            return ActionOutcome(success=False, error=f"Policy {policy_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "policy_details", "policy": policy}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        claims = self.state.data["claims"]
        by_status = {}
        for c in claims.values():
            by_status[c["status"]] = by_status.get(c["status"], 0) + 1
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "claims_report",
                "total": len(claims),
                "by_status": by_status,
                "total_value": self.state.data["total_claims_value"],
                "flagged_count": len([c for c in claims.values() if c["flagged"]]),
            }],
        )
