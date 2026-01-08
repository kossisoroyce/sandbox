from fastapi import FastAPI, HTTPException, Depends
from typing import List, Optional
from .models import Sandbox, SandboxCreate, Run, RunCreate, RunConfig
from .auth import verify_token

app = FastAPI(title="Agentic AI SBaaS Control Plane", version="1.0.0")

# In-memory storage for demonstration
sandboxes = {}
runs = {}

@app.post("/sandboxes", response_model=Sandbox)
def create_sandbox(sandbox: SandboxCreate, user=Depends(verify_token)):
    sandbox_id = f"sbx_{len(sandboxes) + 1}"
    new_sandbox = Sandbox(id=sandbox_id, **sandbox.dict(), status="CREATED")
    sandboxes[sandbox_id] = new_sandbox
    return new_sandbox

@app.get("/sandboxes/{sandbox_id}", response_model=Sandbox)
def get_sandbox(sandbox_id: str, user=Depends(verify_token)):
    if sandbox_id not in sandboxes:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    return sandboxes[sandbox_id]

@app.delete("/sandboxes/{sandbox_id}")
def delete_sandbox(sandbox_id: str, user=Depends(verify_token)):
    if sandbox_id not in sandboxes:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    del sandboxes[sandbox_id]
    return {"status": "deleted"}

@app.post("/sandboxes/{sandbox_id}/runs", response_model=Run)
def create_run(sandbox_id: str, run_config: RunConfig, user=Depends(verify_token)):
    if sandbox_id not in sandboxes:
        raise HTTPException(status_code=404, detail="Sandbox not found")
    
    run_id = f"run_{len(runs) + 1}"
    new_run = Run(
        id=run_id,
        sandbox_id=sandbox_id,
        config=run_config,
        status="INITIALIZED"
    )
    runs[run_id] = new_run
    # In a real system, this would trigger the Orchestrator
    return new_run

@app.get("/runs/{run_id}/trace")
def get_run_trace(run_id: str, user=Depends(verify_token)):
    if run_id not in runs:
        raise HTTPException(status_code=404, detail="Run not found")
    return {"trace": []} # Placeholder for observability

@app.get("/runs/{run_id}/snapshot")
def get_run_snapshot(run_id: str, user=Depends(verify_token)):
    if run_id not in runs:
        raise HTTPException(status_code=404, detail="Run not found")
    return {"snapshot": {}} # Placeholder
