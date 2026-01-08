"""
E-commerce Sandbox - Synthetic Product and Order Data Generator
Generates catalog, order, and customer data for e-commerce workflows
"""
import json
import csv
import random
from datetime import datetime, timedelta
import os

CATEGORIES = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Beauty", "Toys", "Food"]
BRANDS = ["TechPro", "StyleMax", "HomeEssentials", "SportGear", "ReadMore", "GlowUp", "PlayTime", "FreshFood"]

def generate_products(num_records=5000):
    """Generate synthetic product catalog"""
    products = []
    
    for i in range(num_records):
        category = random.choice(CATEGORIES)
        brand = random.choice(BRANDS)
        base_price = round(random.uniform(9.99, 999.99), 2)
        
        products.append({
            "sku": f"SKU{i:06d}",
            "name": f"{brand} {category} Item {i % 100}",
            "brand": brand,
            "category": category,
            "subcategory": f"{category} - Type {random.randint(1, 5)}",
            "price": base_price,
            "sale_price": round(base_price * random.uniform(0.7, 0.95), 2) if random.random() < 0.3 else None,
            "cost": round(base_price * random.uniform(0.4, 0.6), 2),
            "inventory_qty": random.randint(0, 500),
            "reorder_point": random.randint(10, 50),
            "weight_kg": round(random.uniform(0.1, 25), 2),
            "rating": round(random.uniform(3.0, 5.0), 1),
            "review_count": random.randint(0, 500),
            "status": random.choices(["active", "inactive", "discontinued"], weights=[0.85, 0.1, 0.05])[0],
            "tags": random.sample(["bestseller", "new", "sale", "limited", "eco-friendly"], random.randint(0, 3)),
            "created_at": (datetime.now() - timedelta(days=random.randint(1, 730))).isoformat(),
            "last_updated": datetime.now().isoformat()
        })
    
    return products

def generate_orders(num_records=10000):
    """Generate synthetic order records"""
    statuses = ["pending", "processing", "shipped", "delivered", "cancelled", "returned"]
    payment_methods = ["credit_card", "debit_card", "paypal", "apple_pay", "google_pay"]
    
    orders = []
    for i in range(num_records):
        order_date = datetime.now() - timedelta(days=random.randint(0, 365))
        num_items = random.randint(1, 5)
        subtotal = round(random.uniform(20, 500), 2)
        shipping = round(random.uniform(0, 25), 2) if subtotal < 50 else 0
        tax = round(subtotal * 0.08, 2)
        
        orders.append({
            "order_id": f"ORD{i:08d}",
            "customer_id": f"CUST{random.randint(1, 2000):06d}",
            "order_date": order_date.isoformat(),
            "status": random.choices(statuses, weights=[0.05, 0.1, 0.15, 0.6, 0.05, 0.05])[0],
            "items_count": num_items,
            "subtotal": subtotal,
            "shipping": shipping,
            "tax": tax,
            "total": round(subtotal + shipping + tax, 2),
            "currency": "USD",
            "payment_method": random.choice(payment_methods),
            "shipping_address": {
                "city": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
                "state": random.choice(["NY", "CA", "IL", "TX", "AZ"]),
                "zip": f"{random.randint(10000, 99999)}"
            },
            "shipping_method": random.choice(["standard", "express", "overnight"]),
            "tracking_number": f"TRK{random.randint(100000000, 999999999)}" if random.random() > 0.3 else None,
            "notes": None
        })
    
    return orders

def generate_customers(num_records=2000):
    """Generate synthetic customer profiles"""
    segments = ["new", "regular", "vip", "at_risk", "churned"]
    
    customers = []
    for i in range(num_records):
        signup_date = datetime.now() - timedelta(days=random.randint(1, 1095))
        
        customers.append({
            "customer_id": f"CUST{i:06d}",
            "email": f"customer{i}@example.com",
            "first_name": random.choice(["John", "Jane", "Mike", "Sarah", "David", "Emily"]),
            "last_name": random.choice(["Smith", "Johnson", "Williams", "Brown", "Jones"]),
            "segment": random.choices(segments, weights=[0.2, 0.5, 0.15, 0.1, 0.05])[0],
            "lifetime_value": round(random.uniform(50, 5000), 2),
            "total_orders": random.randint(1, 50),
            "avg_order_value": round(random.uniform(30, 200), 2),
            "preferred_category": random.choice(CATEGORIES),
            "signup_date": signup_date.isoformat(),
            "last_order_date": (signup_date + timedelta(days=random.randint(1, 365))).isoformat(),
            "email_subscribed": random.random() > 0.3,
            "loyalty_points": random.randint(0, 5000),
            "preferred_payment": random.choice(["credit_card", "paypal", "apple_pay"])
        })
    
    return customers

def generate_cart_data(num_records=500):
    """Generate synthetic cart abandonment data"""
    carts = []
    
    for i in range(num_records):
        cart_date = datetime.now() - timedelta(days=random.randint(0, 30))
        num_items = random.randint(1, 8)
        
        carts.append({
            "cart_id": f"CART{i:06d}",
            "customer_id": f"CUST{random.randint(1, 2000):06d}",
            "created_at": cart_date.isoformat(),
            "updated_at": (cart_date + timedelta(hours=random.randint(1, 48))).isoformat(),
            "items_count": num_items,
            "subtotal": round(random.uniform(20, 300), 2),
            "status": random.choices(["active", "abandoned", "converted"], weights=[0.2, 0.5, 0.3])[0],
            "abandonment_step": random.choice(["cart", "shipping", "payment", "review"]) if random.random() > 0.3 else None,
            "recovery_email_sent": random.random() > 0.6,
            "device": random.choice(["desktop", "mobile", "tablet"])
        })
    
    return carts

def save_datasets(output_dir="/data/ecommerce"):
    """Save all datasets to files"""
    os.makedirs(output_dir, exist_ok=True)
    
    products = generate_products()
    with open(f"{output_dir}/products.json", "w") as f:
        json.dump(products, f, indent=2)
    
    orders = generate_orders()
    with open(f"{output_dir}/orders.csv", "w", newline="") as f:
        flat_orders = []
        for o in orders:
            flat = {k: v for k, v in o.items() if k != "shipping_address"}
            flat["shipping_city"] = o["shipping_address"]["city"]
            flat["shipping_state"] = o["shipping_address"]["state"]
            flat["shipping_zip"] = o["shipping_address"]["zip"]
            flat_orders.append(flat)
        writer = csv.DictWriter(f, fieldnames=flat_orders[0].keys())
        writer.writeheader()
        writer.writerows(flat_orders)
    
    customers = generate_customers()
    with open(f"{output_dir}/customers.json", "w") as f:
        json.dump(customers, f, indent=2)
    
    carts = generate_cart_data()
    with open(f"{output_dir}/carts.json", "w") as f:
        json.dump(carts, f, indent=2)
    
    print(f"E-commerce datasets saved to {output_dir}")
    return {"products": len(products), "orders": len(orders), "customers": len(customers), "carts": len(carts)}

if __name__ == "__main__":
    save_datasets()
