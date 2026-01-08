"""
Legal Sandbox - Synthetic Contract Data Generator
Generates contract documents and legal case data
"""
import json
import random
from datetime import datetime, timedelta
import os

CONTRACT_TYPES = ["NDA", "Employment", "Service Agreement", "Lease", "Partnership", "License", "Purchase"]
CLAUSE_TYPES = [
    {"name": "Confidentiality", "risk_level": "medium", "category": "privacy"},
    {"name": "Indemnification", "risk_level": "high", "category": "liability"},
    {"name": "Limitation of Liability", "risk_level": "high", "category": "liability"},
    {"name": "Termination", "risk_level": "medium", "category": "term"},
    {"name": "Governing Law", "risk_level": "low", "category": "jurisdiction"},
    {"name": "Force Majeure", "risk_level": "medium", "category": "risk"},
    {"name": "Non-Compete", "risk_level": "high", "category": "restriction"},
    {"name": "Intellectual Property", "risk_level": "high", "category": "ip"},
    {"name": "Payment Terms", "risk_level": "medium", "category": "financial"},
    {"name": "Warranty", "risk_level": "medium", "category": "guarantee"},
]

COMPANIES = ["Acme Corp", "TechStart Inc", "Global Solutions", "Innovate LLC", "Prime Services", "Alpha Partners"]

def generate_contracts(num_records=200):
    """Generate synthetic contract documents"""
    contracts = []
    
    for i in range(num_records):
        contract_type = random.choice(CONTRACT_TYPES)
        num_clauses = random.randint(5, 12)
        clauses = random.sample(CLAUSE_TYPES, min(num_clauses, len(CLAUSE_TYPES)))
        
        effective_date = datetime.now() - timedelta(days=random.randint(0, 730))
        term_months = random.choice([12, 24, 36, 60])
        
        contracts.append({
            "contract_id": f"CTR{i:05d}",
            "title": f"{contract_type} Agreement",
            "contract_type": contract_type,
            "party_a": random.choice(COMPANIES),
            "party_b": random.choice(COMPANIES),
            "effective_date": effective_date.strftime("%Y-%m-%d"),
            "expiration_date": (effective_date + timedelta(days=term_months * 30)).strftime("%Y-%m-%d"),
            "term_months": term_months,
            "value": round(random.uniform(5000, 500000), 2) if contract_type not in ["NDA"] else None,
            "currency": "USD",
            "status": random.choice(["draft", "active", "expired", "terminated"]),
            "clauses": clauses,
            "risk_score": sum(1 for c in clauses if c["risk_level"] == "high") * 20 + 
                         sum(1 for c in clauses if c["risk_level"] == "medium") * 10,
            "governing_law": random.choice(["Delaware", "New York", "California", "Texas"]),
            "created_at": (effective_date - timedelta(days=random.randint(7, 30))).isoformat(),
            "last_modified": effective_date.isoformat()
        })
    
    return contracts

def generate_case_summaries(num_records=500):
    """Generate synthetic legal case summaries"""
    case_types = ["Contract Dispute", "Employment", "Intellectual Property", "Corporate", "Regulatory"]
    courts = ["District Court", "Superior Court", "Appeals Court", "Supreme Court"]
    outcomes = ["Plaintiff Victory", "Defendant Victory", "Settlement", "Dismissed", "Pending"]
    
    cases = []
    for i in range(num_records):
        filing_date = datetime.now() - timedelta(days=random.randint(30, 3650))
        
        cases.append({
            "case_id": f"CASE{i:06d}",
            "case_number": f"{random.randint(2018, 2024)}-CV-{random.randint(1000, 9999)}",
            "case_type": random.choice(case_types),
            "title": f"{random.choice(COMPANIES)} v. {random.choice(COMPANIES)}",
            "court": random.choice(courts),
            "jurisdiction": random.choice(["Federal", "State"]),
            "filing_date": filing_date.strftime("%Y-%m-%d"),
            "status": random.choice(["active", "closed", "appealed"]),
            "outcome": random.choice(outcomes),
            "damages_claimed": round(random.uniform(10000, 5000000), 2),
            "damages_awarded": round(random.uniform(0, 2000000), 2) if random.random() > 0.5 else None,
            "key_issues": random.sample([
                "Breach of contract", "Fraud", "Negligence", "IP infringement",
                "Employment discrimination", "Antitrust", "Regulatory compliance"
            ], random.randint(1, 3)),
            "precedent_value": random.choice(["high", "medium", "low"]),
            "summary": f"Case involving {random.choice(case_types).lower()} matters between parties."
        })
    
    return cases

def generate_statutes(num_records=1000):
    """Generate synthetic statutory references"""
    jurisdictions = ["Federal", "California", "New York", "Delaware", "Texas"]
    categories = ["Contract Law", "Employment Law", "Corporate Law", "IP Law", "Tax Law", "Securities"]
    
    statutes = []
    for i in range(num_records):
        category = random.choice(categories)
        
        statutes.append({
            "statute_id": f"STAT{i:05d}",
            "citation": f"{random.randint(1, 50)} U.S.C. § {random.randint(100, 9999)}" if random.random() > 0.5 
                       else f"{random.choice(['Cal.', 'N.Y.', 'Del.', 'Tex.'])} {category.split()[0]} Code § {random.randint(100, 9999)}",
            "title": f"{category} - Section {random.randint(1, 100)}",
            "jurisdiction": random.choice(jurisdictions),
            "category": category,
            "effective_date": f"{random.randint(1990, 2023)}-01-01",
            "last_amended": f"{random.randint(2015, 2024)}-{random.randint(1, 12):02d}-01",
            "summary": f"Statutory provision governing {category.lower()} matters.",
            "related_statutes": [f"STAT{random.randint(0, num_records-1):05d}" for _ in range(random.randint(0, 3))],
            "key_provisions": random.sample([
                "Definitions", "Requirements", "Penalties", "Exceptions", "Procedures"
            ], random.randint(2, 4))
        })
    
    return statutes

def save_datasets(output_dir="/data/legal"):
    """Save all datasets to files"""
    os.makedirs(output_dir, exist_ok=True)
    
    contracts = generate_contracts()
    with open(f"{output_dir}/contracts.json", "w") as f:
        json.dump(contracts, f, indent=2)
    
    cases = generate_case_summaries()
    with open(f"{output_dir}/case_summaries.json", "w") as f:
        json.dump(cases, f, indent=2)
    
    statutes = generate_statutes()
    with open(f"{output_dir}/statutes.json", "w") as f:
        json.dump(statutes, f, indent=2)
    
    print(f"Legal datasets saved to {output_dir}")
    return {"contracts": len(contracts), "cases": len(cases), "statutes": len(statutes)}

if __name__ == "__main__":
    save_datasets()
