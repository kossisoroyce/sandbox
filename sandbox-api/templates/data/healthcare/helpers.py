"""
Healthcare Sandbox - Helper Functions
Domain-specific utilities for healthcare workflows
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional

DATA_DIR = "/data/healthcare"

SYMPTOM_CONDITIONS = {
    "fever": ["J06.9", "J18.9", "A49.9"],
    "cough": ["J06.9", "J45.909", "J18.9"],
    "fatigue": ["F32.9", "E11.9", "D50.9"],
    "chest_pain": ["I20.9", "R07.9", "I21.9"],
    "headache": ["G43.909", "R51", "G44.1"],
    "shortness_of_breath": ["J45.909", "I50.9", "J18.9"],
    "back_pain": ["M54.5", "M54.9", "M51.16"],
}

ICD10_CODES = {
    "J06.9": {"display": "Acute upper respiratory infection", "category": "Respiratory"},
    "I10": {"display": "Essential hypertension", "category": "Cardiovascular"},
    "E11.9": {"display": "Type 2 diabetes mellitus", "category": "Endocrine"},
    "M54.5": {"display": "Low back pain", "category": "Musculoskeletal"},
    "F32.9": {"display": "Major depressive disorder", "category": "Mental Health"},
    "J45.909": {"display": "Asthma, unspecified", "category": "Respiratory"},
    "I21.9": {"display": "Acute myocardial infarction", "category": "Cardiovascular"},
}

DRUG_INTERACTIONS = [
    {"drug1": "Warfarin", "drug2": "Aspirin", "severity": "major", "effect": "Increased bleeding risk"},
    {"drug1": "Metformin", "drug2": "Contrast dye", "severity": "major", "effect": "Lactic acidosis risk"},
    {"drug1": "Lisinopril", "drug2": "Potassium", "severity": "moderate", "effect": "Hyperkalemia risk"},
    {"drug1": "Simvastatin", "drug2": "Grapefruit", "severity": "moderate", "effect": "Increased statin levels"},
]


def triage_patient(symptoms: List[str], vitals: Optional[Dict] = None) -> Dict:
    """
    Triage a patient based on symptoms and vitals
    Returns urgency level and recommended actions
    """
    urgency_score = 0
    possible_conditions = set()
    recommendations = []
    
    # Check symptoms
    for symptom in symptoms:
        symptom_lower = symptom.lower().replace(" ", "_")
        if symptom_lower in SYMPTOM_CONDITIONS:
            possible_conditions.update(SYMPTOM_CONDITIONS[symptom_lower])
            urgency_score += 10
    
    # Check vitals if provided
    if vitals:
        temp = vitals.get("temperature", 98.6)
        hr = vitals.get("heart_rate", 70)
        bp_sys = vitals.get("bp_systolic", 120)
        o2_sat = vitals.get("oxygen_saturation", 98)
        
        if temp > 103:
            urgency_score += 30
            recommendations.append("High fever - immediate evaluation needed")
        elif temp > 101:
            urgency_score += 15
        
        if hr > 120 or hr < 50:
            urgency_score += 25
            recommendations.append("Abnormal heart rate - cardiac monitoring recommended")
        
        if bp_sys > 180 or bp_sys < 90:
            urgency_score += 30
            recommendations.append("Critical blood pressure - immediate intervention")
        
        if o2_sat < 92:
            urgency_score += 35
            recommendations.append("Low oxygen - supplemental oxygen required")
    
    # Determine urgency level
    if urgency_score >= 60:
        urgency = "emergent"
        wait_time = "Immediate"
    elif urgency_score >= 40:
        urgency = "urgent"
        wait_time = "15-30 minutes"
    elif urgency_score >= 20:
        urgency = "less_urgent"
        wait_time = "1-2 hours"
    else:
        urgency = "non_urgent"
        wait_time = "2-4 hours"
    
    return {
        "triage_timestamp": datetime.now().isoformat(),
        "symptoms": symptoms,
        "vitals": vitals,
        "urgency_level": urgency,
        "urgency_score": urgency_score,
        "estimated_wait": wait_time,
        "possible_conditions": [ICD10_CODES.get(c, {"display": c})["display"] for c in possible_conditions],
        "recommendations": recommendations or ["Standard evaluation"],
        "next_steps": ["Register patient", "Assign to appropriate care area", "Order initial assessments"]
    }


def lookup_icd10(code: str) -> Dict:
    """
    Look up ICD-10 code information
    """
    if code in ICD10_CODES:
        info = ICD10_CODES[code]
        return {
            "code": code,
            "display": info["display"],
            "category": info["category"],
            "found": True
        }
    return {"code": code, "found": False, "message": "Code not found in database"}


def check_drug_interactions(medications: List[str]) -> Dict:
    """
    Check for drug interactions between medications
    """
    interactions_found = []
    
    meds_upper = [m.upper() for m in medications]
    
    for interaction in DRUG_INTERACTIONS:
        drug1_match = any(interaction["drug1"].upper() in m for m in meds_upper)
        drug2_match = any(interaction["drug2"].upper() in m for m in meds_upper)
        
        if drug1_match and drug2_match:
            interactions_found.append({
                "drugs": [interaction["drug1"], interaction["drug2"]],
                "severity": interaction["severity"],
                "effect": interaction["effect"]
            })
    
    return {
        "medications_checked": medications,
        "interactions_found": len(interactions_found),
        "interactions": interactions_found,
        "has_major_interaction": any(i["severity"] == "major" for i in interactions_found),
        "recommendation": "Review with pharmacist" if interactions_found else "No significant interactions detected",
        "timestamp": datetime.now().isoformat()
    }


def generate_care_plan(patient_id: str, conditions: List[str]) -> Dict:
    """
    Generate a care plan for a patient based on conditions
    """
    try:
        with open(f"{DATA_DIR}/patients.json", "r") as f:
            patients = json.load(f)
        
        patient = next((p for p in patients if p["id"] == patient_id), None)
    except:
        patient = None
    
    care_items = []
    for condition in conditions:
        if "diabetes" in condition.lower():
            care_items.extend([
                {"type": "monitoring", "item": "Blood glucose monitoring", "frequency": "Daily"},
                {"type": "lab", "item": "HbA1c test", "frequency": "Every 3 months"},
                {"type": "education", "item": "Diabetes self-management education", "frequency": "As needed"},
            ])
        elif "hypertension" in condition.lower():
            care_items.extend([
                {"type": "monitoring", "item": "Blood pressure monitoring", "frequency": "Daily"},
                {"type": "lifestyle", "item": "Low sodium diet", "frequency": "Ongoing"},
                {"type": "medication", "item": "Antihypertensive medication review", "frequency": "Monthly"},
            ])
        elif "depression" in condition.lower():
            care_items.extend([
                {"type": "therapy", "item": "Cognitive behavioral therapy", "frequency": "Weekly"},
                {"type": "monitoring", "item": "PHQ-9 assessment", "frequency": "Every 2 weeks"},
                {"type": "medication", "item": "Antidepressant medication review", "frequency": "Monthly"},
            ])
    
    return {
        "patient_id": patient_id,
        "patient_name": f"{patient['name'][0]['given'][0]} {patient['name'][0]['family']}" if patient else "Unknown",
        "conditions": conditions,
        "care_plan_items": care_items,
        "goals": [
            "Improve disease management",
            "Reduce hospitalizations",
            "Enhance quality of life"
        ],
        "created_at": datetime.now().isoformat(),
        "review_date": (datetime.now().replace(day=1)).isoformat(),
        "status": "active"
    }


__all__ = ["triage_patient", "lookup_icd10", "check_drug_interactions", "generate_care_plan"]
