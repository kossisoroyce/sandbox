from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal
import random

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class BankingEnvironment(BaseEnvironment):
    """
    Banking Operations Sandbox Environment.
    
    Simulates a banking system with:
    - Customer accounts
    - Transactions
    - Fraud detection scenarios
    - Compliance checks
    """
    
    VALID_ACTIONS = [
        "view_account",
        "transfer_funds",
        "check_balance",
        "review_transaction",
        "flag_suspicious",
        "approve_transaction",
        "reject_transaction",
        "generate_report",
        "escalate_case",
    ]
    
    def __init__(self, env_id: str = "banking_sandbox", config: Dict[str, Any] = None):
        super().__init__(env_id, EnvironmentType.STATE_MACHINE, config)
        
        self.fraud_probability = config.get("fraud_probability", 0.1) if config else 0.1
        self.num_customers = config.get("num_customers", 10) if config else 10
    
    def _get_initial_state(self) -> Dict[str, Any]:
        """Generate initial banking state."""
        customers = {}
        for i in range(1, self.num_customers + 1):
            customer_id = f"CUST{i:04d}"
            customers[customer_id] = {
                "name": f"Customer {i}",
                "accounts": {
                    f"ACC{i:04d}01": {
                        "type": "checking",
                        "balance": Decimal(str(random.uniform(1000, 50000))).quantize(Decimal("0.01")),
                        "status": "active",
                    },
                    f"ACC{i:04d}02": {
                        "type": "savings",
                        "balance": Decimal(str(random.uniform(5000, 100000))).quantize(Decimal("0.01")),
                        "status": "active",
                    },
                },
                "risk_score": random.randint(1, 100),
                "kyc_verified": random.random() > 0.1,
            }
        
        pending_transactions = []
        for _ in range(5):
            tx = self._generate_transaction(list(customers.keys()))
            pending_transactions.append(tx)
        
        return {
            "customers": customers,
            "pending_transactions": pending_transactions,
            "processed_transactions": [],
            "flagged_cases": [],
            "alerts": [],
            "daily_stats": {
                "total_volume": 0,
                "transaction_count": 0,
                "flagged_count": 0,
            },
        }
    
    def _generate_transaction(self, customer_ids: List[str]) -> Dict[str, Any]:
        """Generate a random transaction."""
        is_fraud = random.random() < self.fraud_probability
        
        from_customer = random.choice(customer_ids)
        to_customer = random.choice([c for c in customer_ids if c != from_customer])
        
        if is_fraud:
            amount = Decimal(str(random.uniform(10000, 100000))).quantize(Decimal("0.01"))
            suspicious_indicators = random.sample([
                "unusual_amount",
                "new_recipient",
                "velocity_spike",
                "geographic_anomaly",
                "time_anomaly",
            ], k=random.randint(1, 3))
        else:
            amount = Decimal(str(random.uniform(50, 5000))).quantize(Decimal("0.01"))
            suspicious_indicators = []
        
        return {
            "tx_id": f"TX{random.randint(100000, 999999)}",
            "from_customer": from_customer,
            "to_customer": to_customer,
            "amount": float(amount),
            "currency": "USD",
            "timestamp": datetime.utcnow().isoformat(),
            "status": "pending",
            "suspicious_indicators": suspicious_indicators,
            "is_fraud": is_fraud,  # Hidden from agent observation
        }
    
    def _get_valid_actions(self) -> List[str]:
        return self.VALID_ACTIONS
    
    def _apply_action(self, action: EnvironmentAction) -> ActionOutcome:
        """Apply banking action."""
        action_type = action.action_type
        params = action.parameters
        
        if action_type == "view_account":
            return self._view_account(params.get("customer_id"))
        
        elif action_type == "check_balance":
            return self._check_balance(params.get("account_id"))
        
        elif action_type == "transfer_funds":
            return self._transfer_funds(
                params.get("from_account"),
                params.get("to_account"),
                Decimal(str(params.get("amount", 0))),
            )
        
        elif action_type == "review_transaction":
            return self._review_transaction(params.get("tx_id"))
        
        elif action_type == "flag_suspicious":
            return self._flag_suspicious(params.get("tx_id"), params.get("reason"))
        
        elif action_type == "approve_transaction":
            return self._process_transaction(params.get("tx_id"), approved=True)
        
        elif action_type == "reject_transaction":
            return self._process_transaction(params.get("tx_id"), approved=False)
        
        elif action_type == "generate_report":
            return self._generate_report(params.get("report_type"))
        
        elif action_type == "escalate_case":
            return self._escalate_case(params.get("tx_id"), params.get("notes"))
        
        return ActionOutcome(
            success=False,
            state_changed=False,
            message=f"Unknown action: {action_type}",
        )
    
    def _view_account(self, customer_id: str) -> ActionOutcome:
        customers = self._state.data.get("customers", {})
        if customer_id not in customers:
            return ActionOutcome(False, False, f"Customer {customer_id} not found")
        
        customer = customers[customer_id]
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Retrieved account info for {customer_id}",
            effects=[{
                "type": "account_info",
                "customer_id": customer_id,
                "name": customer["name"],
                "accounts": {
                    acc_id: {"type": acc["type"], "status": acc["status"]}
                    for acc_id, acc in customer["accounts"].items()
                },
                "risk_score": customer["risk_score"],
                "kyc_verified": customer["kyc_verified"],
            }],
        )
    
    def _check_balance(self, account_id: str) -> ActionOutcome:
        for customer in self._state.data.get("customers", {}).values():
            if account_id in customer.get("accounts", {}):
                account = customer["accounts"][account_id]
                return ActionOutcome(
                    success=True,
                    state_changed=False,
                    message=f"Balance for {account_id}",
                    effects=[{
                        "type": "balance",
                        "account_id": account_id,
                        "balance": float(account["balance"]),
                        "currency": "USD",
                    }],
                )
        
        return ActionOutcome(False, False, f"Account {account_id} not found")
    
    def _transfer_funds(
        self,
        from_account: str,
        to_account: str,
        amount: Decimal,
    ) -> ActionOutcome:
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Transfer initiated: {amount} USD from {from_account} to {to_account}",
            effects=[{"type": "transfer_initiated", "amount": float(amount)}],
        )
    
    def _review_transaction(self, tx_id: str) -> ActionOutcome:
        for tx in self._state.data.get("pending_transactions", []):
            if tx["tx_id"] == tx_id:
                visible_tx = {k: v for k, v in tx.items() if k != "is_fraud"}
                return ActionOutcome(
                    success=True,
                    state_changed=False,
                    message=f"Transaction details for {tx_id}",
                    effects=[{"type": "transaction_details", "transaction": visible_tx}],
                )
        
        return ActionOutcome(False, False, f"Transaction {tx_id} not found")
    
    def _flag_suspicious(self, tx_id: str, reason: str) -> ActionOutcome:
        for tx in self._state.data.get("pending_transactions", []):
            if tx["tx_id"] == tx_id:
                self._state.data["flagged_cases"].append({
                    "tx_id": tx_id,
                    "reason": reason,
                    "flagged_at": datetime.utcnow().isoformat(),
                })
                self._state.data["daily_stats"]["flagged_count"] += 1
                
                return ActionOutcome(
                    success=True,
                    state_changed=True,
                    message=f"Transaction {tx_id} flagged as suspicious",
                    effects=[{"type": "flagged", "tx_id": tx_id, "reason": reason}],
                )
        
        return ActionOutcome(False, False, f"Transaction {tx_id} not found")
    
    def _process_transaction(self, tx_id: str, approved: bool) -> ActionOutcome:
        pending = self._state.data.get("pending_transactions", [])
        for i, tx in enumerate(pending):
            if tx["tx_id"] == tx_id:
                tx["status"] = "approved" if approved else "rejected"
                tx["processed_at"] = datetime.utcnow().isoformat()
                
                self._state.data["processed_transactions"].append(tx)
                self._state.data["pending_transactions"].pop(i)
                self._state.data["daily_stats"]["transaction_count"] += 1
                
                if approved:
                    self._state.data["daily_stats"]["total_volume"] += tx["amount"]
                
                status = "approved" if approved else "rejected"
                return ActionOutcome(
                    success=True,
                    state_changed=True,
                    message=f"Transaction {tx_id} {status}",
                    effects=[{"type": f"transaction_{status}", "tx_id": tx_id}],
                )
        
        return ActionOutcome(False, False, f"Transaction {tx_id} not found")
    
    def _generate_report(self, report_type: str) -> ActionOutcome:
        stats = self._state.data.get("daily_stats", {})
        flagged = len(self._state.data.get("flagged_cases", []))
        pending = len(self._state.data.get("pending_transactions", []))
        
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Generated {report_type} report",
            effects=[{
                "type": "report",
                "report_type": report_type,
                "data": {
                    "total_volume": stats.get("total_volume", 0),
                    "transaction_count": stats.get("transaction_count", 0),
                    "flagged_count": flagged,
                    "pending_count": pending,
                },
            }],
        )
    
    def _escalate_case(self, tx_id: str, notes: str) -> ActionOutcome:
        self._state.data["alerts"].append({
            "type": "escalation",
            "tx_id": tx_id,
            "notes": notes,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Case {tx_id} escalated to senior analyst",
            effects=[{"type": "escalated", "tx_id": tx_id}],
        )
    
    def _generate_observation(self, agent_id: Optional[str] = None) -> Observation:
        """Generate banking-specific observation."""
        pending = self._state.data.get("pending_transactions", [])
        visible_pending = [
            {k: v for k, v in tx.items() if k != "is_fraud"}
            for tx in pending
        ]
        
        return Observation(
            visible_state={
                "pending_transactions_count": len(pending),
                "pending_transactions": visible_pending[:5],
                "flagged_cases_count": len(self._state.data.get("flagged_cases", [])),
                "alerts_count": len(self._state.data.get("alerts", [])),
                "daily_stats": self._state.data.get("daily_stats", {}),
            },
            events=[],
            messages=[
                f"You have {len(pending)} pending transactions to review.",
            ],
        )
