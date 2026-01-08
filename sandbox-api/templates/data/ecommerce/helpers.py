"""
E-commerce Sandbox - Helper Functions
Domain-specific utilities for e-commerce workflows
"""
import json
import csv
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

DATA_DIR = "/data/ecommerce"


def optimize_cart(cart_items: List[Dict], customer_id: Optional[str] = None) -> Dict:
    """
    Optimize cart with recommendations, bundles, and pricing suggestions
    """
    try:
        with open(f"{DATA_DIR}/products.json", "r") as f:
            products = json.load(f)
        
        product_lookup = {p["sku"]: p for p in products}
    except:
        product_lookup = {}
    
    cart_total = 0
    optimizations = []
    recommendations = []
    
    for item in cart_items:
        sku = item.get("sku")
        qty = item.get("quantity", 1)
        
        if sku in product_lookup:
            product = product_lookup[sku]
            price = product.get("sale_price") or product.get("price", 0)
            cart_total += price * qty
            
            # Check for sale price
            if product.get("sale_price"):
                optimizations.append({
                    "type": "sale_applied",
                    "sku": sku,
                    "savings": round((product["price"] - product["sale_price"]) * qty, 2)
                })
            
            # Recommend related products
            category = product.get("category")
            related = [p for p in products if p["category"] == category and p["sku"] != sku][:3]
            for r in related:
                if r["sku"] not in [item.get("sku") for item in cart_items]:
                    recommendations.append({
                        "sku": r["sku"],
                        "name": r["name"],
                        "price": r.get("sale_price") or r["price"],
                        "reason": "Customers also bought"
                    })
    
    # Free shipping threshold
    free_shipping_threshold = 50
    shipping_savings = 0
    if cart_total < free_shipping_threshold:
        amount_to_free_shipping = round(free_shipping_threshold - cart_total, 2)
        optimizations.append({
            "type": "free_shipping_hint",
            "message": f"Add ${amount_to_free_shipping} more for free shipping"
        })
    else:
        shipping_savings = 9.99
        optimizations.append({
            "type": "free_shipping_applied",
            "savings": shipping_savings
        })
    
    total_savings = sum(o.get("savings", 0) for o in optimizations)
    
    return {
        "cart_items": len(cart_items),
        "subtotal": round(cart_total, 2),
        "shipping": 0 if cart_total >= free_shipping_threshold else 9.99,
        "estimated_total": round(cart_total + (0 if cart_total >= free_shipping_threshold else 9.99), 2),
        "optimizations": optimizations,
        "total_savings": round(total_savings, 2),
        "recommendations": recommendations[:5],
        "analyzed_at": datetime.now().isoformat()
    }


def calculate_shipping(destination: Dict, items: List[Dict], method: str = "standard") -> Dict:
    """
    Calculate shipping costs and delivery estimates
    """
    shipping_rates = {
        "standard": {"base": 5.99, "per_kg": 0.50, "days_min": 5, "days_max": 7},
        "express": {"base": 12.99, "per_kg": 1.00, "days_min": 2, "days_max": 3},
        "overnight": {"base": 24.99, "per_kg": 2.00, "days_min": 1, "days_max": 1}
    }
    
    rate = shipping_rates.get(method, shipping_rates["standard"])
    
    total_weight = sum(item.get("weight_kg", 0.5) * item.get("quantity", 1) for item in items)
    
    shipping_cost = rate["base"] + (total_weight * rate["per_kg"])
    
    # Zone-based adjustments
    state = destination.get("state", "")
    if state in ["AK", "HI"]:
        shipping_cost *= 1.5
    
    delivery_date_min = datetime.now() + timedelta(days=rate["days_min"])
    delivery_date_max = datetime.now() + timedelta(days=rate["days_max"])
    
    return {
        "method": method,
        "destination": destination,
        "total_weight_kg": round(total_weight, 2),
        "shipping_cost": round(shipping_cost, 2),
        "currency": "USD",
        "delivery_estimate": {
            "earliest": delivery_date_min.strftime("%Y-%m-%d"),
            "latest": delivery_date_max.strftime("%Y-%m-%d")
        },
        "carrier": "Standard Carrier",
        "tracking_available": method != "standard",
        "calculated_at": datetime.now().isoformat()
    }


def personalize_recommendations(customer_id: str, limit: int = 10) -> Dict:
    """
    Generate personalized product recommendations for a customer
    """
    try:
        with open(f"{DATA_DIR}/customers.json", "r") as f:
            customers = json.load(f)
        
        with open(f"{DATA_DIR}/products.json", "r") as f:
            products = json.load(f)
        
        customer = next((c for c in customers if c["customer_id"] == customer_id), None)
    except Exception as e:
        return {"error": str(e), "customer_id": customer_id}
    
    if not customer:
        return {"error": "Customer not found", "customer_id": customer_id}
    
    preferred_category = customer.get("preferred_category")
    segment = customer.get("segment")
    avg_order_value = customer.get("avg_order_value", 100)
    
    # Filter products by preferences
    recommendations = []
    
    # Category-based recommendations
    category_products = [p for p in products if p["category"] == preferred_category and p["status"] == "active"]
    for p in category_products[:limit // 2]:
        recommendations.append({
            "sku": p["sku"],
            "name": p["name"],
            "price": p.get("sale_price") or p["price"],
            "reason": f"Based on your interest in {preferred_category}",
            "score": 0.9
        })
    
    # Price-range recommendations
    price_range_products = [
        p for p in products 
        if p["status"] == "active" 
        and abs((p.get("sale_price") or p["price"]) - avg_order_value) < avg_order_value * 0.5
    ]
    for p in price_range_products[:limit // 2]:
        if p["sku"] not in [r["sku"] for r in recommendations]:
            recommendations.append({
                "sku": p["sku"],
                "name": p["name"],
                "price": p.get("sale_price") or p["price"],
                "reason": "Within your typical price range",
                "score": 0.7
            })
    
    # VIP exclusive items
    if segment == "vip":
        bestsellers = [p for p in products if "bestseller" in p.get("tags", [])]
        for p in bestsellers[:3]:
            if p["sku"] not in [r["sku"] for r in recommendations]:
                recommendations.append({
                    "sku": p["sku"],
                    "name": p["name"],
                    "price": p.get("sale_price") or p["price"],
                    "reason": "VIP exclusive recommendation",
                    "score": 0.95
                })
    
    # Sort by score
    recommendations.sort(key=lambda x: x["score"], reverse=True)
    
    return {
        "customer_id": customer_id,
        "segment": segment,
        "preferred_category": preferred_category,
        "recommendations": recommendations[:limit],
        "personalization_factors": [
            "Purchase history",
            "Category preferences",
            "Price sensitivity",
            "Customer segment"
        ],
        "generated_at": datetime.now().isoformat()
    }


def forecast_demand(sku: str, days_ahead: int = 30) -> Dict:
    """
    Forecast product demand based on historical data
    """
    try:
        with open(f"{DATA_DIR}/products.json", "r") as f:
            products = json.load(f)
        
        product = next((p for p in products if p["sku"] == sku), None)
    except:
        product = None
    
    if not product:
        return {"error": "Product not found", "sku": sku}
    
    # Simulated demand forecasting
    import random
    random.seed(hash(sku))
    
    base_demand = random.randint(5, 50)
    seasonality = 1.0 + (0.3 if random.random() > 0.7 else 0)
    trend = 1.0 + (random.uniform(-0.1, 0.2))
    
    daily_forecast = []
    cumulative = 0
    
    for day in range(days_ahead):
        date = datetime.now() + timedelta(days=day)
        # Weekend boost
        weekend_factor = 1.3 if date.weekday() >= 5 else 1.0
        
        demand = int(base_demand * seasonality * trend * weekend_factor * random.uniform(0.8, 1.2))
        cumulative += demand
        
        daily_forecast.append({
            "date": date.strftime("%Y-%m-%d"),
            "predicted_demand": demand,
            "confidence": round(random.uniform(0.7, 0.95), 2)
        })
    
    current_inventory = product.get("inventory_qty", 0)
    reorder_point = product.get("reorder_point", 20)
    
    days_until_stockout = None
    running_total = 0
    for i, day in enumerate(daily_forecast):
        running_total += day["predicted_demand"]
        if running_total >= current_inventory and days_until_stockout is None:
            days_until_stockout = i
    
    return {
        "sku": sku,
        "product_name": product.get("name"),
        "current_inventory": current_inventory,
        "reorder_point": reorder_point,
        "forecast_period_days": days_ahead,
        "total_predicted_demand": cumulative,
        "average_daily_demand": round(cumulative / days_ahead, 1),
        "days_until_stockout": days_until_stockout,
        "reorder_recommended": current_inventory <= reorder_point or (days_until_stockout and days_until_stockout < 14),
        "suggested_order_qty": max(0, cumulative - current_inventory + reorder_point),
        "daily_forecast": daily_forecast[:7],  # First week only
        "generated_at": datetime.now().isoformat()
    }


__all__ = ["optimize_cart", "calculate_shipping", "personalize_recommendations", "forecast_demand"]
