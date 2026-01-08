"""
E-commerce Environment Template

Simulates an online retail platform with:
- Product catalog management
- Order processing and fulfillment
- Inventory management
- Customer interactions
- Pricing and promotions
- Returns and refunds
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


class EcommerceEnvironment(BaseEnvironment):
    """
    Simulated e-commerce platform for order management,
    inventory control, and customer service agents.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="E-commerce Platform",
            description="Online retail platform with orders, inventory, and customers",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_products = self.config.get("num_products", 50)
        num_orders = self.config.get("num_orders", 20)
        num_customers = self.config.get("num_customers", 30)
        
        categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Toys"]
        
        products = {}
        for i in range(num_products):
            pid = f"PRD-{uuid.uuid4().hex[:8].upper()}"
            category = self._rng.choice(categories)
            products[pid] = {
                "id": pid,
                "name": f"{category} Item {i+1}",
                "category": category,
                "price": round(self._rng.uniform(9.99, 499.99), 2),
                "cost": round(self._rng.uniform(5.0, 200.0), 2),
                "stock": self._rng.randint(0, 200),
                "reserved": 0,
                "reorder_point": self._rng.randint(10, 30),
                "rating": round(self._rng.uniform(3.0, 5.0), 1),
                "reviews_count": self._rng.randint(0, 500),
            }
        
        customers = {}
        for i in range(num_customers):
            cid = f"CUS-{uuid.uuid4().hex[:8].upper()}"
            customers[cid] = {
                "id": cid,
                "name": f"Customer {i+1}",
                "email": f"customer{i+1}@example.com",
                "tier": self._rng.choice(["standard", "silver", "gold", "platinum"]),
                "total_orders": self._rng.randint(0, 50),
                "total_spent": round(self._rng.uniform(0, 5000), 2),
                "created_at": (datetime.now() - timedelta(days=self._rng.randint(1, 365))).isoformat(),
            }
        
        orders = {}
        statuses = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled"]
        product_ids = list(products.keys())
        customer_ids = list(customers.keys())
        
        for i in range(num_orders):
            oid = f"ORD-{uuid.uuid4().hex[:8].upper()}"
            status = self._rng.choice(statuses[:4])
            items = []
            for _ in range(self._rng.randint(1, 5)):
                pid = self._rng.choice(product_ids)
                qty = self._rng.randint(1, 3)
                items.append({
                    "product_id": pid,
                    "quantity": qty,
                    "price": products[pid]["price"],
                    "subtotal": round(products[pid]["price"] * qty, 2),
                })
            
            total = sum(item["subtotal"] for item in items)
            orders[oid] = {
                "id": oid,
                "customer_id": self._rng.choice(customer_ids),
                "status": status,
                "items": items,
                "subtotal": round(total, 2),
                "tax": round(total * 0.08, 2),
                "shipping": round(self._rng.uniform(5.99, 15.99), 2),
                "total": round(total * 1.08 + self._rng.uniform(5.99, 15.99), 2),
                "payment_status": "paid" if status != "pending" else "pending",
                "created_at": (datetime.now() - timedelta(hours=self._rng.randint(1, 168))).isoformat(),
                "notes": [],
            }
        
        promotions = [
            {"id": "PROMO-SUMMER20", "type": "percentage", "value": 20, "active": True, "min_order": 50},
            {"id": "PROMO-FREESHIP", "type": "free_shipping", "value": 0, "active": True, "min_order": 75},
            {"id": "PROMO-FLAT10", "type": "fixed", "value": 10, "active": False, "min_order": 30},
        ]
        
        self.state = EnvironmentState(
            step=0,
            data={
                "products": products,
                "orders": orders,
                "customers": customers,
                "promotions": promotions,
                "returns": [],
                "low_stock_alerts": [],
                "revenue_today": round(self._rng.uniform(1000, 10000), 2),
                "orders_today": self._rng.randint(10, 50),
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        products = self.state.data["products"]
        orders = self.state.data["orders"]
        
        low_stock = [p for p in products.values() if p["stock"] <= p["reorder_point"]]
        pending_orders = [o for o in orders.values() if o["status"] == "pending"]
        processing_orders = [o for o in orders.values() if o["status"] == "processing"]
        
        return Observation(
            visible_state={
                "pending_orders_count": len(pending_orders),
                "processing_orders_count": len(processing_orders),
                "low_stock_products_count": len(low_stock),
                "total_products": len(products),
                "total_orders": len(orders),
                "revenue_today": self.state.data["revenue_today"],
                "orders_today": self.state.data["orders_today"],
                "active_promotions": sum(1 for p in self.state.data["promotions"] if p["active"]),
            },
            events=[],
            messages=[
                f"{len(pending_orders)} orders awaiting confirmation",
                f"{len(low_stock)} products below reorder point",
            ] if pending_orders or low_stock else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_order", "confirm_order", "process_order", "ship_order",
            "cancel_order", "refund_order", "add_order_note",
            "view_product", "update_stock", "adjust_price",
            "view_customer", "apply_promotion",
            "generate_report", "check_inventory", "create_restock_order",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(
                success=False,
                error=f"Unknown action: {action.action_type}",
            )
        
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        order = self.state.data["orders"].get(order_id)
        
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        customer = self.state.data["customers"].get(order["customer_id"], {})
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "order_details",
                "order": order,
                "customer_name": customer.get("name", "Unknown"),
                "customer_tier": customer.get("tier", "standard"),
            }],
        )
    
    def _action_confirm_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        order = self.state.data["orders"].get(order_id)
        
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        if order["status"] != "pending":
            return ActionOutcome(success=False, error=f"Order is {order['status']}, cannot confirm")
        
        for item in order["items"]:
            product = self.state.data["products"].get(item["product_id"])
            if product and product["stock"] < item["quantity"]:
                return ActionOutcome(
                    success=False,
                    error=f"Insufficient stock for {product['name']}",
                )
        
        for item in order["items"]:
            product = self.state.data["products"].get(item["product_id"])
            if product:
                product["stock"] -= item["quantity"]
                product["reserved"] += item["quantity"]
        
        order["status"] = "confirmed"
        order["payment_status"] = "paid"
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "order_confirmed", "order_id": order_id}],
        )
    
    def _action_process_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        order = self.state.data["orders"].get(order_id)
        
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        if order["status"] != "confirmed":
            return ActionOutcome(success=False, error=f"Order must be confirmed first")
        
        order["status"] = "processing"
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "order_processing", "order_id": order_id}],
        )
    
    def _action_ship_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        carrier = params.get("carrier", "Standard Shipping")
        tracking = params.get("tracking_number", f"TRK{uuid.uuid4().hex[:10].upper()}")
        
        order = self.state.data["orders"].get(order_id)
        
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        if order["status"] != "processing":
            return ActionOutcome(success=False, error=f"Order must be processing first")
        
        order["status"] = "shipped"
        order["shipping_carrier"] = carrier
        order["tracking_number"] = tracking
        order["shipped_at"] = datetime.now().isoformat()
        
        for item in order["items"]:
            product = self.state.data["products"].get(item["product_id"])
            if product:
                product["reserved"] -= item["quantity"]
        
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{
                "type": "order_shipped",
                "order_id": order_id,
                "tracking_number": tracking,
            }],
        )
    
    def _action_cancel_order(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        reason = params.get("reason", "Customer request")
        
        order = self.state.data["orders"].get(order_id)
        
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        if order["status"] in ["shipped", "delivered", "cancelled"]:
            return ActionOutcome(success=False, error=f"Cannot cancel {order['status']} order")
        
        for item in order["items"]:
            product = self.state.data["products"].get(item["product_id"])
            if product:
                if order["status"] == "confirmed":
                    product["reserved"] -= item["quantity"]
                    product["stock"] += item["quantity"]
        
        order["status"] = "cancelled"
        order["cancellation_reason"] = reason
        order["cancelled_at"] = datetime.now().isoformat()
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "order_cancelled", "order_id": order_id, "reason": reason}],
        )
    
    def _action_update_stock(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        adjustment = params.get("adjustment", 0)
        reason = params.get("reason", "Manual adjustment")
        
        product = self.state.data["products"].get(product_id)
        
        if not product:
            return ActionOutcome(success=False, error=f"Product {product_id} not found")
        
        new_stock = product["stock"] + adjustment
        if new_stock < 0:
            return ActionOutcome(success=False, error="Stock cannot be negative")
        
        old_stock = product["stock"]
        product["stock"] = new_stock
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{
                "type": "stock_updated",
                "product_id": product_id,
                "old_stock": old_stock,
                "new_stock": new_stock,
                "reason": reason,
            }],
        )
    
    def _action_adjust_price(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        new_price = params.get("new_price")
        
        product = self.state.data["products"].get(product_id)
        
        if not product:
            return ActionOutcome(success=False, error=f"Product {product_id} not found")
        
        if new_price <= 0:
            return ActionOutcome(success=False, error="Price must be positive")
        
        old_price = product["price"]
        product["price"] = round(new_price, 2)
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{
                "type": "price_adjusted",
                "product_id": product_id,
                "old_price": old_price,
                "new_price": new_price,
            }],
        )
    
    def _action_view_product(self, params: Dict) -> ActionOutcome:
        product_id = params.get("product_id")
        product = self.state.data["products"].get(product_id)
        
        if not product:
            return ActionOutcome(success=False, error=f"Product {product_id} not found")
        
        return ActionOutcome(
            success=True,
            effects=[{"type": "product_details", "product": product}],
        )
    
    def _action_view_customer(self, params: Dict) -> ActionOutcome:
        customer_id = params.get("customer_id")
        customer = self.state.data["customers"].get(customer_id)
        
        if not customer:
            return ActionOutcome(success=False, error=f"Customer {customer_id} not found")
        
        customer_orders = [
            o for o in self.state.data["orders"].values()
            if o["customer_id"] == customer_id
        ]
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "customer_details",
                "customer": customer,
                "orders_count": len(customer_orders),
            }],
        )
    
    def _action_check_inventory(self, params: Dict) -> ActionOutcome:
        threshold = params.get("threshold")
        products = self.state.data["products"]
        
        low_stock = []
        for p in products.values():
            check_threshold = threshold if threshold else p["reorder_point"]
            if p["stock"] <= check_threshold:
                low_stock.append({
                    "product_id": p["id"],
                    "name": p["name"],
                    "stock": p["stock"],
                    "reorder_point": p["reorder_point"],
                })
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "inventory_check",
                "low_stock_count": len(low_stock),
                "low_stock_products": low_stock,
            }],
        )
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        report_type = params.get("report_type", "summary")
        
        orders = self.state.data["orders"]
        products = self.state.data["products"]
        
        if report_type == "sales":
            completed = [o for o in orders.values() if o["status"] in ["shipped", "delivered"]]
            revenue = sum(o["total"] for o in completed)
            return ActionOutcome(
                success=True,
                effects=[{
                    "type": "sales_report",
                    "total_revenue": round(revenue, 2),
                    "completed_orders": len(completed),
                    "avg_order_value": round(revenue / len(completed), 2) if completed else 0,
                }],
            )
        
        elif report_type == "inventory":
            total_value = sum(p["stock"] * p["cost"] for p in products.values())
            return ActionOutcome(
                success=True,
                effects=[{
                    "type": "inventory_report",
                    "total_products": len(products),
                    "total_units": sum(p["stock"] for p in products.values()),
                    "inventory_value": round(total_value, 2),
                }],
            )
        
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "summary_report",
                "total_orders": len(orders),
                "total_products": len(products),
                "pending_orders": len([o for o in orders.values() if o["status"] == "pending"]),
            }],
        )
    
    def _action_add_order_note(self, params: Dict) -> ActionOutcome:
        order_id = params.get("order_id")
        note = params.get("note", "")
        
        order = self.state.data["orders"].get(order_id)
        if not order:
            return ActionOutcome(success=False, error=f"Order {order_id} not found")
        
        order["notes"].append({
            "text": note,
            "timestamp": datetime.now().isoformat(),
        })
        self.state.version += 1
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            effects=[{"type": "note_added", "order_id": order_id}],
        )
