"""
Supply Chain Environment Template

Simulates logistics and supply chain with:
- Inventory management
- Order fulfillment
- Supplier management
- Shipment tracking
- Demand forecasting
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


class SupplyChainEnvironment(BaseEnvironment):
    """Simulated supply chain and logistics management system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="Supply Chain",
            description="Inventory, logistics, and supplier management",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_products = self.config.get("num_products", 30)
        num_suppliers = self.config.get("num_suppliers", 10)
        num_shipments = self.config.get("num_shipments", 15)
        
        warehouses = ["WH-EAST", "WH-WEST", "WH-CENTRAL", "WH-SOUTH"]
        
        products = {}
        for i in range(num_products):
            pid = f"SKU-{uuid.uuid4().hex[:6].upper()}"
            products[pid] = {
                "id": pid,
                "name": f"Product {i+1}",
                "category": self._rng.choice(["Electronics", "Apparel", "Food", "Industrial"]),
                "stock": {wh: self._rng.randint(0, 500) for wh in warehouses},
                "reorder_point": self._rng.randint(50, 150),
                "lead_time_days": self._rng.randint(3, 21),
                "unit_cost": round(self._rng.uniform(5, 200), 2),
            }
        
        suppliers = {}
        for i in range(num_suppliers):
            sid = f"SUP-{uuid.uuid4().hex[:6].upper()}"
            suppliers[sid] = {
                "id": sid,
                "name": f"Supplier {i+1}",
                "rating": round(self._rng.uniform(3, 5), 1),
                "on_time_rate": round(self._rng.uniform(0.8, 0.99), 2),
                "products": self._rng.sample(list(products.keys()), min(5, num_products)),
                "status": self._rng.choice(["active", "active", "active", "on_hold"]),
            }
        
        shipments = {}
        statuses = ["pending", "in_transit", "delivered", "delayed"]
        for i in range(num_shipments):
            shid = f"SHP-{uuid.uuid4().hex[:6].upper()}"
            shipments[shid] = {
                "id": shid,
                "origin": self._rng.choice(warehouses),
                "destination": self._rng.choice(warehouses + ["Customer"]),
                "status": self._rng.choice(statuses),
                "items": self._rng.randint(1, 20),
                "carrier": self._rng.choice(["FedEx", "UPS", "DHL", "Freight"]),
                "eta": (datetime.now() + timedelta(days=self._rng.randint(1, 14))).isoformat()[:10],
                "created_at": (datetime.now() - timedelta(days=self._rng.randint(1, 7))).isoformat(),
            }
        
        self.state = EnvironmentState(
            step=0,
            data={
                "products": products,
                "suppliers": suppliers,
                "shipments": shipments,
                "warehouses": warehouses,
                "purchase_orders": {},
                "alerts": [],
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        products = self.state.data["products"]
        shipments = self.state.data["shipments"]
        
        low_stock = []
        for p in products.values():
            total = sum(p["stock"].values())
            if total <= p["reorder_point"]:
                low_stock.append(p["id"])
        
        delayed = [s for s in shipments.values() if s["status"] == "delayed"]
        in_transit = [s for s in shipments.values() if s["status"] == "in_transit"]
        
        return Observation(
            visible_state={
                "total_products": len(products),
                "low_stock_items": len(low_stock),
                "shipments_in_transit": len(in_transit),
                "delayed_shipments": len(delayed),
                "active_suppliers": len([s for s in self.state.data["suppliers"].values() if s["status"] == "active"]),
            },
            events=[],
            messages=[f"{len(low_stock)} items below reorder point"] if low_stock else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "check_inventory", "transfer_stock", "create_purchase_order",
            "view_shipment", "update_shipment", "view_supplier",
            "get_reorder_suggestions", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_check_inventory(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        warehouse = params.get("warehouse")
        
        if product_id:
            product = self.state.data["products"].get(product_id)
            if not product:
                return ActionOutcome(success=False, error=f"Product {product_id} not found")
            stock = product["stock"].get(warehouse, product["stock"]) if warehouse else product["stock"]
            return ActionOutcome(success=True, effects=[{"type": "inventory", "product": product_id, "stock": stock}])
        
        if warehouse:
            wh_stock = {pid: p["stock"].get(warehouse, 0) for pid, p in self.state.data["products"].items()}
            return ActionOutcome(success=True, effects=[{"type": "warehouse_inventory", "warehouse": warehouse, "stock": wh_stock}])
        
        return ActionOutcome(success=False, error="Provide product_id or warehouse")
    
    def _action_transfer_stock(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        from_wh = params.get("from_warehouse")
        to_wh = params.get("to_warehouse")
        quantity = params.get("quantity", 0)
        
        product = self.state.data["products"].get(product_id)
        if not product:
            return ActionOutcome(success=False, error=f"Product {product_id} not found")
        
        if product["stock"].get(from_wh, 0) < quantity:
            return ActionOutcome(success=False, error="Insufficient stock")
        
        product["stock"][from_wh] -= quantity
        product["stock"][to_wh] = product["stock"].get(to_wh, 0) + quantity
        self.state.version += 1
        
        return ActionOutcome(
            success=True, state_changed=True,
            effects=[{"type": "stock_transferred", "product": product_id, "quantity": quantity}],
        )
    
    def _action_create_purchase_order(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        supplier_id = params.get("supplier_id")
        quantity = params.get("quantity", 100)
        
        product = self.state.data["products"].get(product_id)
        supplier = self.state.data["suppliers"].get(supplier_id)
        
        if not product:
            return ActionOutcome(success=False, error=f"Product {product_id} not found")
        if not supplier:
            return ActionOutcome(success=False, error=f"Supplier {supplier_id} not found")
        if product_id not in supplier["products"]:
            return ActionOutcome(success=False, error="Supplier doesn't carry this product")
        
        po_id = f"PO-{uuid.uuid4().hex[:6].upper()}"
        self.state.data["purchase_orders"][po_id] = {
            "id": po_id,
            "product_id": product_id,
            "supplier_id": supplier_id,
            "quantity": quantity,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "expected_delivery": (datetime.now() + timedelta(days=product["lead_time_days"])).isoformat()[:10],
        }
        self.state.version += 1
        
        return ActionOutcome(
            success=True, state_changed=True,
            effects=[{"type": "po_created", "po_id": po_id, "quantity": quantity}],
        )
    
    def _action_view_shipment(self, params: Dict) -> ActionOutcome:
        shipment_id = params.get("shipment_id")
        shipment = self.state.data["shipments"].get(shipment_id)
        if not shipment:
            return ActionOutcome(success=False, error=f"Shipment {shipment_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "shipment_details", "shipment": shipment}])
    
    def _action_update_shipment(self, params: Dict) -> ActionOutcome:
        shipment_id = params.get("shipment_id")
        new_status = params.get("status")
        shipment = self.state.data["shipments"].get(shipment_id)
        if not shipment:
            return ActionOutcome(success=False, error=f"Shipment {shipment_id} not found")
        shipment["status"] = new_status
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "shipment_updated"}])
    
    def _action_view_supplier(self, params: Dict) -> ActionOutcome:
        supplier_id = params.get("supplier_id")
        supplier = self.state.data["suppliers"].get(supplier_id)
        if not supplier:
            return ActionOutcome(success=False, error=f"Supplier {supplier_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "supplier_details", "supplier": supplier}])
    
    def _action_get_reorder_suggestions(self, params: Dict) -> ActionOutcome:
        suggestions = []
        for p in self.state.data["products"].values():
            total = sum(p["stock"].values())
            if total <= p["reorder_point"]:
                suggestions.append({
                    "product_id": p["id"],
                    "name": p["name"],
                    "current_stock": total,
                    "suggested_quantity": p["reorder_point"] * 2,
                })
        return ActionOutcome(success=True, effects=[{"type": "reorder_suggestions", "items": suggestions}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        products = self.state.data["products"]
        shipments = self.state.data["shipments"]
        
        total_inventory_value = sum(
            sum(p["stock"].values()) * p["unit_cost"] for p in products.values()
        )
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "supply_chain_report",
                "total_skus": len(products),
                "inventory_value": round(total_inventory_value, 2),
                "active_shipments": len([s for s in shipments.values() if s["status"] == "in_transit"]),
                "delayed": len([s for s in shipments.values() if s["status"] == "delayed"]),
            }],
        )
