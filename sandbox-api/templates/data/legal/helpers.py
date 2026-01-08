"""
Legal Sandbox - Helper Functions
Domain-specific utilities for legal workflows
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

DATA_DIR = "/data/legal"

RISK_KEYWORDS = {
    "high": ["indemnify", "unlimited liability", "waive", "forfeit", "liquidated damages", "non-compete"],
    "medium": ["terminate", "breach", "penalty", "arbitration", "confidential", "exclusive"],
    "low": ["notify", "reasonable", "mutual", "standard", "customary"]
}

CLAUSE_TEMPLATES = {
    "confidentiality": "The Receiving Party agrees to maintain the confidentiality of all Confidential Information...",
    "indemnification": "Party A shall indemnify and hold harmless Party B from any claims, damages, or expenses...",
    "termination": "Either party may terminate this Agreement upon thirty (30) days written notice...",
    "governing_law": "This Agreement shall be governed by and construed in accordance with the laws of...",
}


def summarize_contract(contract_id: str) -> Dict:
    """
    Generate a summary of a contract with key terms and risks
    """
    try:
        with open(f"{DATA_DIR}/contracts.json", "r") as f:
            contracts = json.load(f)
        
        contract = next((c for c in contracts if c["contract_id"] == contract_id), None)
        if not contract:
            return {"error": "Contract not found", "contract_id": contract_id}
        
        # Analyze clauses
        high_risk_clauses = [c for c in contract.get("clauses", []) if c.get("risk_level") == "high"]
        
        return {
            "contract_id": contract_id,
            "title": contract.get("title"),
            "parties": {
                "party_a": contract.get("party_a"),
                "party_b": contract.get("party_b")
            },
            "key_terms": {
                "effective_date": contract.get("effective_date"),
                "expiration_date": contract.get("expiration_date"),
                "term_months": contract.get("term_months"),
                "value": contract.get("value"),
                "governing_law": contract.get("governing_law")
            },
            "clause_summary": {
                "total_clauses": len(contract.get("clauses", [])),
                "high_risk": len(high_risk_clauses),
                "clause_types": [c.get("name") for c in contract.get("clauses", [])]
            },
            "risk_assessment": {
                "overall_risk": "high" if len(high_risk_clauses) >= 3 else "medium" if len(high_risk_clauses) >= 1 else "low",
                "risk_score": contract.get("risk_score", 0),
                "high_risk_items": [c.get("name") for c in high_risk_clauses]
            },
            "recommendations": [
                "Review indemnification scope" if any(c.get("name") == "Indemnification" for c in high_risk_clauses) else None,
                "Negotiate liability cap" if any(c.get("name") == "Limitation of Liability" for c in high_risk_clauses) else None,
                "Assess non-compete restrictions" if any(c.get("name") == "Non-Compete" for c in high_risk_clauses) else None,
            ],
            "generated_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"error": str(e), "contract_id": contract_id}


def extract_clauses(text: str, clause_types: Optional[List[str]] = None) -> Dict:
    """
    Extract and categorize clauses from contract text
    """
    if clause_types is None:
        clause_types = list(CLAUSE_TEMPLATES.keys())
    
    extracted = []
    risk_flags = []
    
    text_lower = text.lower()
    
    # Check for clause indicators
    for clause_type in clause_types:
        if clause_type.lower() in text_lower:
            extracted.append({
                "type": clause_type,
                "found": True,
                "template_match": clause_type in CLAUSE_TEMPLATES
            })
    
    # Check for risk keywords
    for risk_level, keywords in RISK_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                risk_flags.append({
                    "keyword": keyword,
                    "risk_level": risk_level
                })
    
    overall_risk = "high" if any(f["risk_level"] == "high" for f in risk_flags) else \
                   "medium" if any(f["risk_level"] == "medium" for f in risk_flags) else "low"
    
    return {
        "text_length": len(text),
        "clauses_found": len(extracted),
        "extracted_clauses": extracted,
        "risk_flags": risk_flags,
        "overall_risk": overall_risk,
        "analysis_timestamp": datetime.now().isoformat()
    }


def find_precedents(case_type: str, jurisdiction: Optional[str] = None, limit: int = 5) -> Dict:
    """
    Find relevant legal precedents for a case type
    """
    try:
        with open(f"{DATA_DIR}/case_summaries.json", "r") as f:
            cases = json.load(f)
        
        # Filter by case type
        matching = [c for c in cases if c.get("case_type", "").lower() == case_type.lower()]
        
        # Filter by jurisdiction if specified
        if jurisdiction:
            matching = [c for c in matching if c.get("jurisdiction", "").lower() == jurisdiction.lower()]
        
        # Sort by precedent value
        precedent_order = {"high": 0, "medium": 1, "low": 2}
        matching.sort(key=lambda x: precedent_order.get(x.get("precedent_value", "low"), 2))
        
        results = matching[:limit]
        
        return {
            "query": {
                "case_type": case_type,
                "jurisdiction": jurisdiction
            },
            "total_matches": len(matching),
            "results": [{
                "case_id": c.get("case_id"),
                "case_number": c.get("case_number"),
                "title": c.get("title"),
                "court": c.get("court"),
                "outcome": c.get("outcome"),
                "key_issues": c.get("key_issues"),
                "precedent_value": c.get("precedent_value"),
                "summary": c.get("summary")
            } for c in results],
            "search_timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {"error": str(e), "query": {"case_type": case_type}}


def check_compliance(contract_id: str, regulations: Optional[List[str]] = None) -> Dict:
    """
    Check contract compliance against regulations
    """
    if regulations is None:
        regulations = ["GDPR", "CCPA", "SOX", "HIPAA"]
    
    try:
        with open(f"{DATA_DIR}/contracts.json", "r") as f:
            contracts = json.load(f)
        
        contract = next((c for c in contracts if c["contract_id"] == contract_id), None)
        if not contract:
            return {"error": "Contract not found", "contract_id": contract_id}
        
        compliance_checks = []
        clauses = contract.get("clauses", [])
        clause_names = [c.get("name", "").lower() for c in clauses]
        
        # Check for required clauses based on regulations
        if "GDPR" in regulations:
            compliance_checks.append({
                "regulation": "GDPR",
                "requirement": "Data Protection Clause",
                "status": "compliant" if "confidentiality" in clause_names else "non_compliant",
                "action_required": "confidentiality" not in clause_names
            })
        
        if "SOX" in regulations:
            compliance_checks.append({
                "regulation": "SOX",
                "requirement": "Record Retention Policy",
                "status": "review_needed",
                "action_required": True
            })
        
        if "HIPAA" in regulations:
            compliance_checks.append({
                "regulation": "HIPAA",
                "requirement": "PHI Protection Clause",
                "status": "not_applicable" if contract.get("contract_type") != "Service Agreement" else "review_needed",
                "action_required": contract.get("contract_type") == "Service Agreement"
            })
        
        non_compliant = sum(1 for c in compliance_checks if c["status"] == "non_compliant")
        review_needed = sum(1 for c in compliance_checks if c["status"] == "review_needed")
        
        return {
            "contract_id": contract_id,
            "regulations_checked": regulations,
            "compliance_checks": compliance_checks,
            "summary": {
                "total_checks": len(compliance_checks),
                "compliant": len(compliance_checks) - non_compliant - review_needed,
                "non_compliant": non_compliant,
                "review_needed": review_needed
            },
            "overall_status": "non_compliant" if non_compliant > 0 else "review_needed" if review_needed > 0 else "compliant",
            "checked_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"error": str(e), "contract_id": contract_id}


__all__ = ["summarize_contract", "extract_clauses", "find_precedents", "check_compliance"]
