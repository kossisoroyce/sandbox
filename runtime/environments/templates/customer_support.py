from typing import Dict, Any, List, Optional
from datetime import datetime
import random

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class CustomerSupportEnvironment(BaseEnvironment):
    """
    Customer Support Sandbox Environment.
    
    Simulates a customer support system with:
    - Support tickets
    - Customer interactions
    - Knowledge base
    - Escalation workflows
    """
    
    VALID_ACTIONS = [
        "view_ticket",
        "respond_to_customer",
        "search_knowledge_base",
        "escalate_ticket",
        "resolve_ticket",
        "transfer_ticket",
        "add_internal_note",
        "request_info",
        "apply_refund",
        "create_followup",
    ]
    
    ISSUE_TEMPLATES = [
        {
            "category": "billing",
            "issues": [
                "Unexpected charge on account",
                "Double billing issue",
                "Refund not processed",
                "Subscription cancellation",
            ],
        },
        {
            "category": "technical",
            "issues": [
                "Cannot log in to account",
                "Feature not working",
                "App crashes on startup",
                "Slow performance",
            ],
        },
        {
            "category": "general",
            "issues": [
                "How to change password",
                "Update account information",
                "Request account deletion",
                "Shipping status inquiry",
            ],
        },
    ]
    
    KNOWLEDGE_BASE = {
        "password_reset": "Guide customers to Settings > Security > Reset Password",
        "refund_policy": "Refunds available within 30 days. Process via Billing > Refunds",
        "subscription_cancel": "Subscriptions can be cancelled anytime. No prorated refunds.",
        "login_issues": "1. Clear cache 2. Reset password 3. Check email verification",
        "app_crashes": "1. Update to latest version 2. Clear app data 3. Reinstall",
    }
    
    def __init__(self, env_id: str = "support_sandbox", config: Dict[str, Any] = None):
        super().__init__(env_id, EnvironmentType.EVENT_DRIVEN, config)
        self.num_tickets = config.get("num_tickets", 8) if config else 8
    
    def _get_initial_state(self) -> Dict[str, Any]:
        """Generate initial support queue state."""
        tickets = {}
        
        for i in range(1, self.num_tickets + 1):
            ticket_id = f"TKT{i:05d}"
            
            template = random.choice(self.ISSUE_TEMPLATES)
            issue = random.choice(template["issues"])
            
            sentiment = random.choice(["positive", "neutral", "negative", "frustrated"])
            
            tickets[ticket_id] = {
                "customer_id": f"C{random.randint(1000, 9999)}",
                "customer_name": f"Customer {i}",
                "category": template["category"],
                "subject": issue,
                "description": f"Customer reported: {issue}. Please assist.",
                "priority": random.choice(["low", "medium", "high", "urgent"]),
                "status": "open",
                "sentiment": sentiment,
                "created_at": datetime.utcnow().isoformat(),
                "messages": [
                    {
                        "from": "customer",
                        "text": f"Hi, I need help with: {issue}",
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                ],
                "internal_notes": [],
                "resolution": None,
                "satisfaction_score": None,
            }
        
        return {
            "tickets": tickets,
            "queue": list(tickets.keys()),
            "resolved_tickets": [],
            "escalated_tickets": [],
            "metrics": {
                "avg_response_time_minutes": 0,
                "resolution_rate": 0,
                "customer_satisfaction": 0,
            },
        }
    
    def _get_valid_actions(self) -> List[str]:
        return self.VALID_ACTIONS
    
    def _apply_action(self, action: EnvironmentAction) -> ActionOutcome:
        """Apply support action."""
        action_type = action.action_type
        params = action.parameters
        
        if action_type == "view_ticket":
            return self._view_ticket(params.get("ticket_id"))
        
        elif action_type == "respond_to_customer":
            return self._respond_to_customer(
                params.get("ticket_id"),
                params.get("message"),
            )
        
        elif action_type == "search_knowledge_base":
            return self._search_knowledge_base(params.get("query"))
        
        elif action_type == "escalate_ticket":
            return self._escalate_ticket(
                params.get("ticket_id"),
                params.get("reason"),
            )
        
        elif action_type == "resolve_ticket":
            return self._resolve_ticket(
                params.get("ticket_id"),
                params.get("resolution"),
            )
        
        elif action_type == "transfer_ticket":
            return self._transfer_ticket(
                params.get("ticket_id"),
                params.get("department"),
            )
        
        elif action_type == "add_internal_note":
            return self._add_internal_note(
                params.get("ticket_id"),
                params.get("note"),
            )
        
        elif action_type == "request_info":
            return self._request_info(
                params.get("ticket_id"),
                params.get("info_needed"),
            )
        
        elif action_type == "apply_refund":
            return self._apply_refund(
                params.get("ticket_id"),
                params.get("amount"),
                params.get("reason"),
            )
        
        elif action_type == "create_followup":
            return self._create_followup(
                params.get("ticket_id"),
                params.get("followup_date"),
            )
        
        return ActionOutcome(False, False, f"Unknown action: {action_type}")
    
    def _view_ticket(self, ticket_id: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        ticket = tickets[ticket_id]
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Ticket details for {ticket_id}",
            effects=[{
                "type": "ticket_details",
                "ticket_id": ticket_id,
                "customer_name": ticket["customer_name"],
                "category": ticket["category"],
                "subject": ticket["subject"],
                "description": ticket["description"],
                "priority": ticket["priority"],
                "status": ticket["status"],
                "sentiment": ticket["sentiment"],
                "messages": ticket["messages"],
            }],
        )
    
    def _respond_to_customer(self, ticket_id: str, message: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["messages"].append({
            "from": "agent",
            "text": message,
            "timestamp": datetime.utcnow().isoformat(),
        })
        tickets[ticket_id]["status"] = "in_progress"
        
        if tickets[ticket_id]["sentiment"] == "frustrated":
            if any(word in message.lower() for word in ["sorry", "apologize", "understand"]):
                tickets[ticket_id]["sentiment"] = "neutral"
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Response sent to customer for {ticket_id}",
            effects=[{"type": "response_sent", "ticket_id": ticket_id}],
        )
    
    def _search_knowledge_base(self, query: str) -> ActionOutcome:
        results = []
        query_lower = query.lower()
        
        for key, content in self.KNOWLEDGE_BASE.items():
            if any(word in key or word in content.lower() for word in query_lower.split()):
                results.append({"topic": key, "content": content})
        
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Found {len(results)} knowledge base results",
            effects=[{
                "type": "kb_results",
                "query": query,
                "results": results[:5],
            }],
        )
    
    def _escalate_ticket(self, ticket_id: str, reason: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["status"] = "escalated"
        tickets[ticket_id]["internal_notes"].append({
            "type": "escalation",
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        self._state.data["escalated_tickets"].append(ticket_id)
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Ticket {ticket_id} escalated",
            effects=[{"type": "ticket_escalated", "reason": reason}],
        )
    
    def _resolve_ticket(self, ticket_id: str, resolution: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["status"] = "resolved"
        tickets[ticket_id]["resolution"] = resolution
        
        sentiment = tickets[ticket_id]["sentiment"]
        if sentiment == "positive":
            score = random.randint(4, 5)
        elif sentiment == "neutral":
            score = random.randint(3, 5)
        elif sentiment == "negative":
            score = random.randint(2, 4)
        else:
            score = random.randint(1, 3)
        
        tickets[ticket_id]["satisfaction_score"] = score
        
        self._state.data["resolved_tickets"].append(ticket_id)
        if ticket_id in self._state.data["queue"]:
            self._state.data["queue"].remove(ticket_id)
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Ticket {ticket_id} resolved",
            effects=[{
                "type": "ticket_resolved",
                "satisfaction_score": score,
            }],
        )
    
    def _transfer_ticket(self, ticket_id: str, department: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        valid_depts = ["billing", "technical", "sales", "management"]
        if department not in valid_depts:
            return ActionOutcome(False, False, f"Invalid department: {department}")
        
        tickets[ticket_id]["status"] = "transferred"
        tickets[ticket_id]["internal_notes"].append({
            "type": "transfer",
            "to_department": department,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Ticket {ticket_id} transferred to {department}",
            effects=[{"type": "ticket_transferred", "department": department}],
        )
    
    def _add_internal_note(self, ticket_id: str, note: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["internal_notes"].append({
            "type": "note",
            "content": note,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Internal note added to {ticket_id}",
            effects=[{"type": "note_added"}],
        )
    
    def _request_info(self, ticket_id: str, info_needed: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["messages"].append({
            "from": "agent",
            "text": f"To assist you better, could you please provide: {info_needed}",
            "timestamp": datetime.utcnow().isoformat(),
        })
        tickets[ticket_id]["status"] = "waiting_for_customer"
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Information requested from customer",
            effects=[{"type": "info_requested", "info_needed": info_needed}],
        )
    
    def _apply_refund(self, ticket_id: str, amount: float, reason: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        if tickets[ticket_id]["category"] != "billing":
            return ActionOutcome(False, False, "Refunds only applicable to billing tickets")
        
        tickets[ticket_id]["internal_notes"].append({
            "type": "refund",
            "amount": amount,
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Refund of ${amount} applied to {ticket_id}",
            effects=[{"type": "refund_applied", "amount": amount}],
        )
    
    def _create_followup(self, ticket_id: str, followup_date: str) -> ActionOutcome:
        tickets = self._state.data.get("tickets", {})
        if ticket_id not in tickets:
            return ActionOutcome(False, False, f"Ticket {ticket_id} not found")
        
        tickets[ticket_id]["internal_notes"].append({
            "type": "followup",
            "scheduled_for": followup_date,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Follow-up scheduled for {followup_date}",
            effects=[{"type": "followup_scheduled", "date": followup_date}],
        )
    
    def _generate_observation(self, agent_id: Optional[str] = None) -> Observation:
        """Generate support observation."""
        queue = self._state.data.get("queue", [])
        tickets = self._state.data.get("tickets", {})
        
        urgent = sum(1 for tid in queue if tickets.get(tid, {}).get("priority") == "urgent")
        frustrated = sum(1 for tid in queue if tickets.get(tid, {}).get("sentiment") == "frustrated")
        
        queue_preview = []
        for tid in queue[:5]:
            t = tickets.get(tid, {})
            queue_preview.append({
                "ticket_id": tid,
                "category": t.get("category"),
                "priority": t.get("priority"),
                "sentiment": t.get("sentiment"),
                "subject": t.get("subject", "")[:50],
            })
        
        return Observation(
            visible_state={
                "queue_length": len(queue),
                "queue": queue_preview,
                "urgent_count": urgent,
                "frustrated_customers": frustrated,
                "resolved_today": len(self._state.data.get("resolved_tickets", [])),
                "escalated_today": len(self._state.data.get("escalated_tickets", [])),
            },
            messages=[
                f"You have {len(queue)} tickets in queue.",
                f"{urgent} urgent tickets need attention." if urgent > 0 else "",
            ],
        )
