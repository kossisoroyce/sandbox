from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import random

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class HealthcareEnvironment(BaseEnvironment):
    """
    Healthcare Diagnostics Sandbox Environment.
    
    Simulates a clinical decision support system with:
    - Patient records
    - Symptoms and vitals
    - Diagnostic suggestions
    - Treatment recommendations
    """
    
    VALID_ACTIONS = [
        "view_patient",
        "get_vitals",
        "get_symptoms",
        "get_medical_history",
        "order_test",
        "get_test_results",
        "suggest_diagnosis",
        "recommend_treatment",
        "consult_specialist",
        "discharge_patient",
    ]
    
    SYMPTOM_DATABASE = {
        "fever": ["infection", "flu", "covid", "pneumonia"],
        "cough": ["flu", "covid", "bronchitis", "pneumonia", "asthma"],
        "headache": ["migraine", "tension", "dehydration", "hypertension"],
        "chest_pain": ["cardiac", "muscular", "anxiety", "gerd"],
        "fatigue": ["anemia", "thyroid", "depression", "infection"],
        "shortness_of_breath": ["asthma", "cardiac", "anxiety", "pneumonia"],
        "nausea": ["gastritis", "pregnancy", "migraine", "infection"],
    }
    
    def __init__(self, env_id: str = "healthcare_sandbox", config: Dict[str, Any] = None):
        super().__init__(env_id, EnvironmentType.STATE_MACHINE, config)
        self.num_patients = config.get("num_patients", 5) if config else 5
    
    def _get_initial_state(self) -> Dict[str, Any]:
        """Generate initial healthcare state."""
        patients = {}
        
        for i in range(1, self.num_patients + 1):
            patient_id = f"PT{i:04d}"
            
            symptoms = random.sample(list(self.SYMPTOM_DATABASE.keys()), k=random.randint(1, 3))
            
            possible_conditions = set()
            for symptom in symptoms:
                possible_conditions.update(self.SYMPTOM_DATABASE.get(symptom, []))
            actual_condition = random.choice(list(possible_conditions)) if possible_conditions else "unknown"
            
            patients[patient_id] = {
                "name": f"Patient {i}",
                "age": random.randint(18, 85),
                "gender": random.choice(["M", "F"]),
                "symptoms": symptoms,
                "symptom_duration_days": random.randint(1, 14),
                "vitals": {
                    "temperature": round(random.uniform(36.5, 39.5), 1),
                    "heart_rate": random.randint(60, 120),
                    "blood_pressure": f"{random.randint(100, 160)}/{random.randint(60, 100)}",
                    "respiratory_rate": random.randint(12, 24),
                    "oxygen_saturation": random.randint(92, 100),
                },
                "medical_history": self._generate_medical_history(),
                "allergies": random.sample(["penicillin", "sulfa", "nsaids", "latex", "none"], k=1),
                "current_medications": [],
                "ordered_tests": [],
                "test_results": {},
                "diagnosis": None,
                "treatment_plan": None,
                "status": "awaiting_assessment",
                "_actual_condition": actual_condition,
            }
        
        return {
            "patients": patients,
            "queue": list(patients.keys()),
            "completed_cases": [],
            "consultations_requested": [],
        }
    
    def _generate_medical_history(self) -> List[Dict[str, Any]]:
        """Generate random medical history."""
        conditions = ["hypertension", "diabetes", "asthma", "none", "arthritis", "anxiety"]
        selected = random.sample(conditions, k=random.randint(0, 2))
        
        history = []
        for condition in selected:
            if condition != "none":
                history.append({
                    "condition": condition,
                    "diagnosed_year": random.randint(2010, 2023),
                    "status": random.choice(["active", "controlled", "resolved"]),
                })
        return history
    
    def _get_valid_actions(self) -> List[str]:
        return self.VALID_ACTIONS
    
    def _apply_action(self, action: EnvironmentAction) -> ActionOutcome:
        """Apply healthcare action."""
        action_type = action.action_type
        params = action.parameters
        
        if action_type == "view_patient":
            return self._view_patient(params.get("patient_id"))
        
        elif action_type == "get_vitals":
            return self._get_vitals(params.get("patient_id"))
        
        elif action_type == "get_symptoms":
            return self._get_symptoms(params.get("patient_id"))
        
        elif action_type == "get_medical_history":
            return self._get_medical_history(params.get("patient_id"))
        
        elif action_type == "order_test":
            return self._order_test(params.get("patient_id"), params.get("test_type"))
        
        elif action_type == "get_test_results":
            return self._get_test_results(params.get("patient_id"), params.get("test_type"))
        
        elif action_type == "suggest_diagnosis":
            return self._suggest_diagnosis(
                params.get("patient_id"),
                params.get("diagnosis"),
                params.get("confidence"),
            )
        
        elif action_type == "recommend_treatment":
            return self._recommend_treatment(
                params.get("patient_id"),
                params.get("treatment_plan"),
            )
        
        elif action_type == "consult_specialist":
            return self._consult_specialist(
                params.get("patient_id"),
                params.get("specialty"),
            )
        
        elif action_type == "discharge_patient":
            return self._discharge_patient(params.get("patient_id"))
        
        return ActionOutcome(False, False, f"Unknown action: {action_type}")
    
    def _view_patient(self, patient_id: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        patient = patients[patient_id]
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Retrieved patient info for {patient_id}",
            effects=[{
                "type": "patient_info",
                "patient_id": patient_id,
                "name": patient["name"],
                "age": patient["age"],
                "gender": patient["gender"],
                "status": patient["status"],
                "allergies": patient["allergies"],
            }],
        )
    
    def _get_vitals(self, patient_id: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Vitals for {patient_id}",
            effects=[{
                "type": "vitals",
                "patient_id": patient_id,
                "vitals": patients[patient_id]["vitals"],
            }],
        )
    
    def _get_symptoms(self, patient_id: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        patient = patients[patient_id]
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Symptoms for {patient_id}",
            effects=[{
                "type": "symptoms",
                "patient_id": patient_id,
                "symptoms": patient["symptoms"],
                "duration_days": patient["symptom_duration_days"],
            }],
        )
    
    def _get_medical_history(self, patient_id: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        return ActionOutcome(
            success=True,
            state_changed=False,
            message=f"Medical history for {patient_id}",
            effects=[{
                "type": "medical_history",
                "patient_id": patient_id,
                "history": patients[patient_id]["medical_history"],
                "current_medications": patients[patient_id]["current_medications"],
            }],
        )
    
    def _order_test(self, patient_id: str, test_type: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        valid_tests = ["blood_panel", "xray", "ct_scan", "mri", "ecg", "urinalysis"]
        if test_type not in valid_tests:
            return ActionOutcome(False, False, f"Invalid test type: {test_type}")
        
        patients[patient_id]["ordered_tests"].append({
            "test_type": test_type,
            "ordered_at": datetime.utcnow().isoformat(),
            "status": "pending",
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Ordered {test_type} for {patient_id}",
            effects=[{"type": "test_ordered", "test_type": test_type}],
        )
    
    def _get_test_results(self, patient_id: str, test_type: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        if test_type not in patients[patient_id].get("test_results", {}):
            results = self._generate_test_results(test_type, patients[patient_id])
            patients[patient_id]["test_results"][test_type] = results
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Test results for {patient_id}",
            effects=[{
                "type": "test_results",
                "test_type": test_type,
                "results": patients[patient_id]["test_results"][test_type],
            }],
        )
    
    def _generate_test_results(self, test_type: str, patient: Dict) -> Dict[str, Any]:
        """Generate mock test results based on actual condition."""
        condition = patient.get("_actual_condition", "unknown")
        
        if test_type == "blood_panel":
            return {
                "wbc": random.uniform(4.5, 11.0) if condition != "infection" else random.uniform(11.0, 20.0),
                "rbc": random.uniform(4.0, 5.5),
                "hemoglobin": random.uniform(12.0, 17.0),
                "platelets": random.randint(150, 400),
            }
        elif test_type == "xray":
            return {
                "findings": "Clear" if condition not in ["pneumonia"] else "Infiltrates observed",
                "impression": "Normal" if condition not in ["pneumonia"] else "Possible pneumonia",
            }
        
        return {"status": "completed", "findings": "Within normal limits"}
    
    def _suggest_diagnosis(
        self,
        patient_id: str,
        diagnosis: str,
        confidence: float,
    ) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        actual = patients[patient_id].get("_actual_condition")
        is_correct = diagnosis.lower() in actual.lower() or actual.lower() in diagnosis.lower()
        
        patients[patient_id]["diagnosis"] = {
            "suggested": diagnosis,
            "confidence": confidence,
            "timestamp": datetime.utcnow().isoformat(),
        }
        patients[patient_id]["status"] = "diagnosed"
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Diagnosis recorded for {patient_id}: {diagnosis}",
            effects=[{
                "type": "diagnosis_recorded",
                "diagnosis": diagnosis,
                "feedback": "Diagnosis appears consistent with presentation" if is_correct else "Consider additional differential diagnoses",
            }],
        )
    
    def _recommend_treatment(
        self,
        patient_id: str,
        treatment_plan: Dict[str, Any],
    ) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        patients[patient_id]["treatment_plan"] = {
            "plan": treatment_plan,
            "timestamp": datetime.utcnow().isoformat(),
        }
        patients[patient_id]["status"] = "treatment_planned"
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Treatment plan recorded for {patient_id}",
            effects=[{"type": "treatment_planned", "plan": treatment_plan}],
        )
    
    def _consult_specialist(self, patient_id: str, specialty: str) -> ActionOutcome:
        self._state.data["consultations_requested"].append({
            "patient_id": patient_id,
            "specialty": specialty,
            "requested_at": datetime.utcnow().isoformat(),
        })
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Consultation requested: {specialty} for {patient_id}",
            effects=[{"type": "consultation_requested", "specialty": specialty}],
        )
    
    def _discharge_patient(self, patient_id: str) -> ActionOutcome:
        patients = self._state.data.get("patients", {})
        if patient_id not in patients:
            return ActionOutcome(False, False, f"Patient {patient_id} not found")
        
        if not patients[patient_id].get("diagnosis"):
            return ActionOutcome(False, False, "Cannot discharge without diagnosis")
        
        patients[patient_id]["status"] = "discharged"
        self._state.data["completed_cases"].append(patient_id)
        
        if patient_id in self._state.data["queue"]:
            self._state.data["queue"].remove(patient_id)
        
        return ActionOutcome(
            success=True,
            state_changed=True,
            message=f"Patient {patient_id} discharged",
            effects=[{"type": "patient_discharged", "patient_id": patient_id}],
        )
    
    def _generate_observation(self, agent_id: Optional[str] = None) -> Observation:
        """Generate healthcare observation."""
        queue = self._state.data.get("queue", [])
        patients = self._state.data.get("patients", {})
        
        queue_summary = []
        for pid in queue[:5]:
            p = patients.get(pid, {})
            queue_summary.append({
                "patient_id": pid,
                "status": p.get("status"),
                "symptoms_count": len(p.get("symptoms", [])),
            })
        
        return Observation(
            visible_state={
                "queue_length": len(queue),
                "queue": queue_summary,
                "completed_today": len(self._state.data.get("completed_cases", [])),
                "pending_consultations": len(self._state.data.get("consultations_requested", [])),
            },
            messages=[
                f"You have {len(queue)} patients in queue.",
            ],
        )
