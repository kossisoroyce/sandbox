"""
Real Estate Environment Template

Simulates property management with:
- Listing management
- Lead qualification
- Property showings
- Offer negotiation
- Transaction management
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


class RealEstateEnvironment(BaseEnvironment):
    """Simulated real estate and property management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Real Estate",
            description="Property listings, leads, and transaction management",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_listings = self.config.get("num_listings", 20)
        num_leads = self.config.get("num_leads", 30)
        
        property_types = ["single_family", "condo", "townhouse", "multi_family", "land", "commercial"]
        
        listings = {}
        for i in range(num_listings):
            lid = f"LST-{uuid.uuid4().hex[:6].upper()}"
            ptype = self._rng.choice(property_types)
            price = round(self._rng.uniform(150000, 2000000), -3)
            listings[lid] = {
                "id": lid,
                "address": f"{self._rng.randint(100, 9999)} {self._rng.choice(['Oak', 'Maple', 'Main', 'First'])} {self._rng.choice(['St', 'Ave', 'Blvd'])}",
                "type": ptype,
                "price": price,
                "bedrooms": self._rng.randint(1, 6),
                "bathrooms": self._rng.randint(1, 4),
                "sqft": self._rng.randint(800, 5000),
                "status": self._rng.choice(["active", "active", "pending", "sold", "withdrawn"]),
                "days_on_market": self._rng.randint(1, 120),
                "views": self._rng.randint(10, 500),
                "showings": self._rng.randint(0, 20),
                "offers": [],
            }
        
        leads = {}
        stages = ["new", "contacted", "qualified", "showing", "offer", "closed", "lost"]
        for i in range(num_leads):
            lead_id = f"LED-{uuid.uuid4().hex[:6].upper()}"
            leads[lead_id] = {
                "id": lead_id,
                "name": f"Client {i+1}",
                "email": f"client{i+1}@email.com",
                "phone": f"555-{self._rng.randint(100, 999)}-{self._rng.randint(1000, 9999)}",
                "stage": self._rng.choice(stages[:5]),
                "budget_min": round(self._rng.uniform(100000, 500000), -3),
                "budget_max": round(self._rng.uniform(500000, 2000000), -3),
                "preferred_type": self._rng.choice(property_types),
                "source": self._rng.choice(["website", "referral", "zillow", "social", "open_house"]),
                "created_at": (datetime.now() - timedelta(days=self._rng.randint(1, 60))).isoformat()[:10],
                "last_contact": (datetime.now() - timedelta(days=self._rng.randint(1, 14))).isoformat()[:10],
                "notes": [],
            }
        
        self.state = EnvironmentState(
            step=0,
            data={
                "listings": listings,
                "leads": leads,
                "showings": [],
                "transactions": {},
                "total_commission": 0,
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        listings = self.state.data["listings"]
        leads = self.state.data["leads"]
        
        active = [l for l in listings.values() if l["status"] == "active"]
        new_leads = [l for l in leads.values() if l["stage"] == "new"]
        hot_leads = [l for l in leads.values() if l["stage"] in ["qualified", "showing", "offer"]]
        
        return Observation(
            visible_state={
                "active_listings": len(active),
                "total_leads": len(leads),
                "new_leads": len(new_leads),
                "hot_leads": len(hot_leads),
                "pending_transactions": len([l for l in listings.values() if l["status"] == "pending"]),
            },
            events=[],
            messages=[f"{len(new_leads)} new leads need follow-up"] if new_leads else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_listing", "update_listing", "view_lead", "qualify_lead",
            "schedule_showing", "record_showing", "submit_offer",
            "match_leads", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_listing(self, params: Dict) -> ActionOutcome:
        listing_id = params.get("listing_id")
        listing = self.state.data["listings"].get(listing_id)
        if not listing:
            return ActionOutcome(success=False, error=f"Listing {listing_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "listing_details", "listing": listing}])
    
    def _action_update_listing(self, params: Dict) -> ActionOutcome:
        listing_id = params.get("listing_id")
        updates = params.get("updates", {})
        listing = self.state.data["listings"].get(listing_id)
        if not listing:
            return ActionOutcome(success=False, error=f"Listing {listing_id} not found")
        for key, value in updates.items():
            if key in listing:
                listing[key] = value
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "listing_updated"}])
    
    def _action_view_lead(self, params: Dict) -> ActionOutcome:
        lead_id = params.get("lead_id")
        lead = self.state.data["leads"].get(lead_id)
        if not lead:
            return ActionOutcome(success=False, error=f"Lead {lead_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "lead_details", "lead": lead}])
    
    def _action_qualify_lead(self, params: Dict) -> ActionOutcome:
        lead_id = params.get("lead_id")
        qualified = params.get("qualified", True)
        notes = params.get("notes", "")
        lead = self.state.data["leads"].get(lead_id)
        if not lead:
            return ActionOutcome(success=False, error=f"Lead {lead_id} not found")
        lead["stage"] = "qualified" if qualified else "lost"
        lead["last_contact"] = datetime.now().isoformat()[:10]
        if notes:
            lead["notes"].append({"text": notes, "date": datetime.now().isoformat()})
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "lead_qualified", "qualified": qualified}])
    
    def _action_schedule_showing(self, params: Dict) -> ActionOutcome:
        lead_id = params.get("lead_id")
        listing_id = params.get("listing_id")
        date = params.get("date", (datetime.now() + timedelta(days=1)).isoformat()[:10])
        
        lead = self.state.data["leads"].get(lead_id)
        listing = self.state.data["listings"].get(listing_id)
        
        if not lead:
            return ActionOutcome(success=False, error=f"Lead {lead_id} not found")
        if not listing:
            return ActionOutcome(success=False, error=f"Listing {listing_id} not found")
        
        showing = {
            "id": f"SHW-{uuid.uuid4().hex[:6].upper()}",
            "lead_id": lead_id,
            "listing_id": listing_id,
            "date": date,
            "status": "scheduled",
        }
        self.state.data["showings"].append(showing)
        lead["stage"] = "showing"
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "showing_scheduled", "showing": showing}])
    
    def _action_submit_offer(self, params: Dict) -> ActionOutcome:
        listing_id = params.get("listing_id")
        lead_id = params.get("lead_id")
        amount = params.get("amount")
        
        listing = self.state.data["listings"].get(listing_id)
        lead = self.state.data["leads"].get(lead_id)
        
        if not listing:
            return ActionOutcome(success=False, error=f"Listing {listing_id} not found")
        if not lead:
            return ActionOutcome(success=False, error=f"Lead {lead_id} not found")
        
        offer = {
            "id": f"OFR-{uuid.uuid4().hex[:6].upper()}",
            "lead_id": lead_id,
            "amount": amount,
            "status": "pending",
            "submitted_at": datetime.now().isoformat(),
        }
        listing["offers"].append(offer)
        lead["stage"] = "offer"
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "offer_submitted", "offer": offer}])
    
    def _action_match_leads(self, params: Dict) -> ActionOutcome:
        listing_id = params.get("listing_id")
        listing = self.state.data["listings"].get(listing_id)
        if not listing:
            return ActionOutcome(success=False, error=f"Listing {listing_id} not found")
        
        matches = []
        for lead in self.state.data["leads"].values():
            if lead["stage"] in ["new", "contacted", "qualified"]:
                if lead["budget_min"] <= listing["price"] <= lead["budget_max"]:
                    if lead["preferred_type"] == listing["type"]:
                        matches.append({"lead_id": lead["id"], "name": lead["name"], "match_score": 90})
                    else:
                        matches.append({"lead_id": lead["id"], "name": lead["name"], "match_score": 60})
        
        matches.sort(key=lambda x: x["match_score"], reverse=True)
        return ActionOutcome(success=True, effects=[{"type": "matched_leads", "matches": matches[:10]}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        listings = self.state.data["listings"]
        leads = self.state.data["leads"]
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "real_estate_report",
                "active_listings": len([l for l in listings.values() if l["status"] == "active"]),
                "total_listings_value": sum(l["price"] for l in listings.values() if l["status"] == "active"),
                "total_leads": len(leads),
                "conversion_rate": round(len([l for l in leads.values() if l["stage"] == "closed"]) / max(len(leads), 1) * 100, 1),
            }],
        )
