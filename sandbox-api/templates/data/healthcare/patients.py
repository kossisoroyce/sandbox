"""
Healthcare Sandbox - Synthetic Patient Data Generator
Generates FHIR-compatible patient records for healthcare workflows
"""
import json
import csv
import random
from datetime import datetime, timedelta
import os

FIRST_NAMES = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "David", "Elizabeth"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez"]
CONDITIONS = [
    {"code": "J06.9", "display": "Acute upper respiratory infection", "category": "respiratory"},
    {"code": "I10", "display": "Essential hypertension", "category": "cardiovascular"},
    {"code": "E11.9", "display": "Type 2 diabetes mellitus", "category": "endocrine"},
    {"code": "M54.5", "display": "Low back pain", "category": "musculoskeletal"},
    {"code": "F32.9", "display": "Major depressive disorder", "category": "mental_health"},
    {"code": "J45.909", "display": "Asthma, unspecified", "category": "respiratory"},
    {"code": "K21.0", "display": "Gastroesophageal reflux disease", "category": "digestive"},
]
MEDICATIONS = [
    {"name": "Lisinopril", "dosage": "10mg", "frequency": "daily"},
    {"name": "Metformin", "dosage": "500mg", "frequency": "twice daily"},
    {"name": "Atorvastatin", "dosage": "20mg", "frequency": "daily"},
    {"name": "Omeprazole", "dosage": "20mg", "frequency": "daily"},
    {"name": "Albuterol", "dosage": "90mcg", "frequency": "as needed"},
]

def generate_patients(num_records=1000):
    """Generate synthetic FHIR patient records"""
    patients = []
    
    for i in range(num_records):
        birth_date = datetime.now() - timedelta(days=random.randint(365*18, 365*85))
        gender = random.choice(["male", "female"])
        first_name = random.choice(FIRST_NAMES)
        last_name = random.choice(LAST_NAMES)
        
        # Assign conditions and medications
        num_conditions = random.choices([0, 1, 2, 3], weights=[0.2, 0.4, 0.3, 0.1])[0]
        patient_conditions = random.sample(CONDITIONS, min(num_conditions, len(CONDITIONS)))
        num_meds = random.choices([0, 1, 2, 3], weights=[0.3, 0.35, 0.25, 0.1])[0]
        patient_meds = random.sample(MEDICATIONS, min(num_meds, len(MEDICATIONS)))
        
        patients.append({
            "resourceType": "Patient",
            "id": f"PAT{i:06d}",
            "identifier": [{"system": "urn:mrn", "value": f"MRN{i:08d}"}],
            "name": [{"family": last_name, "given": [first_name]}],
            "gender": gender,
            "birthDate": birth_date.strftime("%Y-%m-%d"),
            "age": (datetime.now() - birth_date).days // 365,
            "address": [{
                "city": random.choice(["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]),
                "state": random.choice(["NY", "CA", "IL", "TX", "AZ"]),
                "postalCode": f"{random.randint(10000, 99999)}"
            }],
            "telecom": [{"system": "phone", "value": f"555-{random.randint(100,999)}-{random.randint(1000,9999)}"}],
            "conditions": patient_conditions,
            "medications": patient_meds,
            "riskScore": random.randint(1, 10),
            "lastVisit": (datetime.now() - timedelta(days=random.randint(1, 365))).isoformat(),
            "primaryCareProvider": f"DR{random.randint(1, 50):03d}"
        })
    
    return patients

def generate_lab_results(num_records=5000):
    """Generate synthetic lab results"""
    lab_tests = [
        {"code": "2345-7", "name": "Glucose", "unit": "mg/dL", "normal_low": 70, "normal_high": 100},
        {"code": "2093-3", "name": "Cholesterol", "unit": "mg/dL", "normal_low": 0, "normal_high": 200},
        {"code": "718-7", "name": "Hemoglobin", "unit": "g/dL", "normal_low": 12, "normal_high": 17},
        {"code": "2160-0", "name": "Creatinine", "unit": "mg/dL", "normal_low": 0.7, "normal_high": 1.3},
        {"code": "1742-6", "name": "ALT", "unit": "U/L", "normal_low": 7, "normal_high": 56},
    ]
    
    results = []
    for i in range(num_records):
        test = random.choice(lab_tests)
        # Generate value with some abnormal results
        if random.random() < 0.15:
            value = round(random.uniform(test["normal_high"], test["normal_high"] * 1.5), 2)
            interpretation = "high"
        elif random.random() < 0.1:
            value = round(random.uniform(test["normal_low"] * 0.5, test["normal_low"]), 2)
            interpretation = "low"
        else:
            value = round(random.uniform(test["normal_low"], test["normal_high"]), 2)
            interpretation = "normal"
        
        results.append({
            "result_id": f"LAB{i:07d}",
            "patient_id": f"PAT{random.randint(0, 999):06d}",
            "test_code": test["code"],
            "test_name": test["name"],
            "value": value,
            "unit": test["unit"],
            "reference_low": test["normal_low"],
            "reference_high": test["normal_high"],
            "interpretation": interpretation,
            "collected_at": (datetime.now() - timedelta(days=random.randint(1, 180))).isoformat(),
            "status": "final"
        })
    
    return results

def generate_appointments(num_records=2000):
    """Generate synthetic appointment data"""
    appointment_types = ["checkup", "follow-up", "consultation", "procedure", "lab_work", "imaging"]
    statuses = ["scheduled", "completed", "cancelled", "no-show"]
    
    appointments = []
    for i in range(num_records):
        appt_date = datetime.now() + timedelta(days=random.randint(-60, 60))
        
        appointments.append({
            "appointment_id": f"APT{i:06d}",
            "patient_id": f"PAT{random.randint(0, 999):06d}",
            "provider_id": f"DR{random.randint(1, 50):03d}",
            "appointment_type": random.choice(appointment_types),
            "scheduled_time": appt_date.isoformat(),
            "duration_minutes": random.choice([15, 30, 45, 60]),
            "status": random.choices(statuses, weights=[0.4, 0.45, 0.1, 0.05])[0],
            "department": random.choice(["Primary Care", "Cardiology", "Endocrinology", "Orthopedics"]),
            "notes": None
        })
    
    return appointments

def save_datasets(output_dir="/data/healthcare"):
    """Save all datasets to files"""
    os.makedirs(output_dir, exist_ok=True)
    
    patients = generate_patients()
    with open(f"{output_dir}/patients.json", "w") as f:
        json.dump(patients, f, indent=2)
    
    lab_results = generate_lab_results()
    with open(f"{output_dir}/lab_results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=lab_results[0].keys())
        writer.writeheader()
        writer.writerows(lab_results)
    
    appointments = generate_appointments()
    with open(f"{output_dir}/appointments.json", "w") as f:
        json.dump(appointments, f, indent=2)
    
    print(f"Healthcare datasets saved to {output_dir}")
    return {"patients": len(patients), "lab_results": len(lab_results), "appointments": len(appointments)}

if __name__ == "__main__":
    save_datasets()
