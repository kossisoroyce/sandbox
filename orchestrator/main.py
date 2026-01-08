from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
import uuid

app = FastAPI(title="SBaaS Orchestrator", version="1.0.0")

class SandboxSpec(BaseModel):
    id: str
    image: str = "agent-runtime:latest"
    resources: Dict[str, str] = {"cpu": "1", "memory": "2Gi"}

class JobStatus(BaseModel):
    job_id: str
    status: str
    details: Optional[str] = None

# Mock state for running containers/pods
active_jobs = {}

@app.post("/schedule", response_model=JobStatus)
def schedule_sandbox(spec: SandboxSpec):
    # In a real implementation, this would interface with Kubernetes or Docker API
    job_id = str(uuid.uuid4())
    print(f"Scheduling sandbox {spec.id} with resources {spec.resources}")
    
    active_jobs[job_id] = {
        "sandbox_id": spec.id,
        "status": "PROVISIONING",
        "spec": spec.dict()
    }
    
    return JobStatus(job_id=job_id, status="PROVISIONING")

@app.post("/terminate/{job_id}", response_model=JobStatus)
def terminate_sandbox(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    print(f"Terminating job {job_id}")
    active_jobs[job_id]["status"] = "TERMINATED"
    return JobStatus(job_id=job_id, status="TERMINATED")

@app.get("/status/{job_id}", response_model=JobStatus)
def get_status(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Mock transition to RUNNING
    current = active_jobs[job_id]
    if current["status"] == "PROVISIONING":
        current["status"] = "RUNNING"
    
    return JobStatus(job_id=job_id, status=current["status"])
