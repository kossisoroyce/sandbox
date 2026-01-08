"""
Banking Sandbox - Synthetic Transaction Data Generator
Generates realistic transaction data for AML/fraud testing
"""
import json
import csv
import random
from datetime import datetime, timedelta
import os

# Merchant categories
MERCHANTS = [
    ("Amazon", "RETAIL", "US"),
    ("Walmart", "RETAIL", "US"),
    ("Shell Gas", "FUEL", "US"),
    ("Starbucks", "FOOD", "US"),
    ("Netflix", "SUBSCRIPTION", "US"),
    ("Uber", "TRANSPORT", "US"),
    ("Apple Store", "ELECTRONICS", "US"),
    ("CVS Pharmacy", "HEALTHCARE", "US"),
    ("Delta Airlines", "TRAVEL", "US"),
    ("Marriott Hotels", "TRAVEL", "US"),
    ("Wire Transfer", "TRANSFER", "INTL"),
    ("ACH Payment", "TRANSFER", "US"),
    ("ATM Withdrawal", "CASH", "US"),
]

# Risk indicators
RISK_FLAGS = ["large_amount", "unusual_location", "rapid_succession", "round_amount", "new_merchant"]

def generate_transactions(num_records=10000):
    """Generate synthetic transaction records"""
    transactions = []
    base_date = datetime.now() - timedelta(days=365)
    
    for i in range(num_records):
        merchant, category, location = random.choice(MERCHANTS)
        amount = round(random.uniform(5, 5000), 2)
        
        # Add some anomalies for fraud detection testing
        is_anomaly = random.random() < 0.02
        if is_anomaly:
            amount = round(random.uniform(5000, 50000), 2)
        
        tx_date = base_date + timedelta(
            days=random.randint(0, 365),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
        
        risk_score = random.randint(0, 100) if not is_anomaly else random.randint(70, 100)
        
        transactions.append({
            "transaction_id": f"TXN{i:08d}",
            "account_id": f"ACC{random.randint(1, 500):05d}",
            "amount": amount,
            "currency": "USD",
            "merchant": merchant,
            "category": category,
            "location": location,
            "timestamp": tx_date.isoformat(),
            "status": "completed",
            "risk_score": risk_score,
            "is_flagged": risk_score > 75,
            "risk_flags": random.sample(RISK_FLAGS, random.randint(0, 2)) if risk_score > 50 else []
        })
    
    return transactions

def generate_accounts(num_records=500):
    """Generate synthetic account records"""
    account_types = ["checking", "savings", "business", "premium"]
    kyc_statuses = ["verified", "pending", "review_required", "expired"]
    
    accounts = []
    for i in range(num_records):
        created_date = datetime.now() - timedelta(days=random.randint(30, 1800))
        
        accounts.append({
            "account_id": f"ACC{i:05d}",
            "customer_id": f"CUST{random.randint(1, 300):05d}",
            "account_type": random.choice(account_types),
            "balance": round(random.uniform(100, 500000), 2),
            "currency": "USD",
            "status": "active",
            "kyc_status": random.choices(kyc_statuses, weights=[0.7, 0.1, 0.15, 0.05])[0],
            "risk_tier": random.choice(["low", "medium", "high"]),
            "created_at": created_date.isoformat(),
            "last_activity": (created_date + timedelta(days=random.randint(1, 365))).isoformat()
        })
    
    return accounts

def generate_fraud_alerts(num_records=150):
    """Generate synthetic fraud alerts"""
    alert_types = ["velocity", "amount_threshold", "geo_anomaly", "pattern_match", "blacklist_hit"]
    severities = ["low", "medium", "high", "critical"]
    
    alerts = []
    base_date = datetime.now() - timedelta(days=90)
    
    for i in range(num_records):
        alert_date = base_date + timedelta(days=random.randint(0, 90))
        
        alerts.append({
            "alert_id": f"ALT{i:06d}",
            "transaction_id": f"TXN{random.randint(0, 9999):08d}",
            "account_id": f"ACC{random.randint(1, 500):05d}",
            "alert_type": random.choice(alert_types),
            "severity": random.choices(severities, weights=[0.3, 0.35, 0.25, 0.1])[0],
            "score": random.randint(50, 100),
            "status": random.choice(["open", "investigating", "resolved", "false_positive"]),
            "created_at": alert_date.isoformat(),
            "description": f"Suspicious activity detected based on {random.choice(alert_types)} rules"
        })
    
    return alerts

def save_datasets(output_dir="/data/banking"):
    """Save all datasets to files"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Transactions CSV
    transactions = generate_transactions()
    with open(f"{output_dir}/transactions.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=transactions[0].keys())
        writer.writeheader()
        writer.writerows(transactions)
    
    # Accounts JSON
    accounts = generate_accounts()
    with open(f"{output_dir}/accounts.json", "w") as f:
        json.dump(accounts, f, indent=2)
    
    # Fraud alerts JSON
    alerts = generate_fraud_alerts()
    with open(f"{output_dir}/fraud_alerts.json", "w") as f:
        json.dump(alerts, f, indent=2)
    
    print(f"Banking datasets saved to {output_dir}")
    return {
        "transactions": len(transactions),
        "accounts": len(accounts),
        "alerts": len(alerts)
    }

if __name__ == "__main__":
    save_datasets()
