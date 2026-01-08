"""
Banking Sandbox - Helper Functions
Domain-specific utilities for banking/financial workflows
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

DATA_DIR = "/data/banking"

def run_aml_check(account_id: str, threshold: float = 10000) -> Dict:
    """
    Run Anti-Money Laundering check on an account
    Returns risk assessment and flagged transactions
    """
    try:
        # Load transactions
        import csv
        transactions = []
        with open(f"{DATA_DIR}/transactions.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["account_id"] == account_id:
                    transactions.append(row)
        
        # Analyze patterns
        total_volume = sum(float(tx["amount"]) for tx in transactions)
        high_value_txs = [tx for tx in transactions if float(tx["amount"]) > threshold]
        flagged_txs = [tx for tx in transactions if tx.get("is_flagged") == "True"]
        
        risk_level = "low"
        if len(flagged_txs) > 5 or total_volume > 500000:
            risk_level = "high"
        elif len(flagged_txs) > 2 or total_volume > 100000:
            risk_level = "medium"
        
        return {
            "account_id": account_id,
            "check_timestamp": datetime.now().isoformat(),
            "total_transactions": len(transactions),
            "total_volume": round(total_volume, 2),
            "high_value_transactions": len(high_value_txs),
            "flagged_transactions": len(flagged_txs),
            "risk_level": risk_level,
            "recommendation": "review_required" if risk_level != "low" else "clear",
            "flagged_tx_ids": [tx["transaction_id"] for tx in flagged_txs[:10]]
        }
    except Exception as e:
        return {"error": str(e), "account_id": account_id}


def calculate_risk_score(transaction: Dict) -> Dict:
    """
    Calculate risk score for a transaction
    Returns detailed risk breakdown
    """
    score = 0
    factors = []
    
    amount = float(transaction.get("amount", 0))
    
    # Amount-based scoring
    if amount > 10000:
        score += 30
        factors.append({"factor": "high_amount", "impact": 30, "detail": f"Amount ${amount} exceeds $10,000"})
    elif amount > 5000:
        score += 15
        factors.append({"factor": "elevated_amount", "impact": 15, "detail": f"Amount ${amount} exceeds $5,000"})
    
    # Location-based scoring
    if transaction.get("location") == "INTL":
        score += 20
        factors.append({"factor": "international", "impact": 20, "detail": "International transaction"})
    
    # Category-based scoring
    if transaction.get("category") in ["TRANSFER", "CASH"]:
        score += 15
        factors.append({"factor": "high_risk_category", "impact": 15, "detail": f"Category: {transaction.get('category')}"})
    
    # Round amount detection
    if amount > 1000 and amount == int(amount):
        score += 10
        factors.append({"factor": "round_amount", "impact": 10, "detail": "Suspiciously round amount"})
    
    return {
        "transaction_id": transaction.get("transaction_id"),
        "risk_score": min(score, 100),
        "risk_level": "high" if score > 60 else "medium" if score > 30 else "low",
        "factors": factors,
        "timestamp": datetime.now().isoformat()
    }


def generate_sar_report(account_id: str, reason: str) -> Dict:
    """
    Generate Suspicious Activity Report (SAR) template
    """
    try:
        # Load account info
        with open(f"{DATA_DIR}/accounts.json", "r") as f:
            accounts = json.load(f)
        
        account = next((a for a in accounts if a["account_id"] == account_id), None)
        if not account:
            return {"error": "Account not found"}
        
        return {
            "report_type": "SAR",
            "report_id": f"SAR-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "filing_date": datetime.now().isoformat(),
            "subject": {
                "account_id": account_id,
                "customer_id": account.get("customer_id"),
                "account_type": account.get("account_type"),
                "risk_tier": account.get("risk_tier")
            },
            "suspicious_activity": {
                "reason": reason,
                "date_range": "Last 90 days",
                "amount_involved": "To be determined",
            },
            "status": "draft",
            "next_steps": [
                "Review transaction history",
                "Verify customer identity",
                "Document findings",
                "Submit to compliance officer"
            ]
        }
    except Exception as e:
        return {"error": str(e)}


def validate_kyc(account_id: str) -> Dict:
    """
    Validate Know Your Customer (KYC) status
    """
    try:
        with open(f"{DATA_DIR}/accounts.json", "r") as f:
            accounts = json.load(f)
        
        account = next((a for a in accounts if a["account_id"] == account_id), None)
        if not account:
            return {"error": "Account not found", "valid": False}
        
        kyc_status = account.get("kyc_status", "unknown")
        
        return {
            "account_id": account_id,
            "kyc_status": kyc_status,
            "valid": kyc_status == "verified",
            "customer_id": account.get("customer_id"),
            "account_type": account.get("account_type"),
            "last_verification": account.get("created_at"),
            "action_required": kyc_status in ["pending", "review_required", "expired"],
            "recommendations": [] if kyc_status == "verified" else [
                "Request updated identification documents",
                "Verify address information",
                "Complete enhanced due diligence"
            ]
        }
    except Exception as e:
        return {"error": str(e), "valid": False}


# Export all helpers
__all__ = ["run_aml_check", "calculate_risk_score", "generate_sar_report", "validate_kyc"]
