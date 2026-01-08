from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_current_user, CurrentUser
from ...db.database import get_db
from ...services import RunService
from shared.models import Run, RunCreate, RunStatus
from shared.utils import SBaaSException

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("/sandboxes/{sandbox_id}/runs", response_model=Run, status_code=201)
async def create_run(
    sandbox_id: str,
    data: RunCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new run in a sandbox."""
    try:
        service = RunService(db)
        return await service.create_run(sandbox_id, data, user.org_id, user.user_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.get("", response_model=List[Run])
async def list_runs(
    sandbox_id: Optional[str] = Query(None),
    status: Optional[RunStatus] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all runs."""
    service = RunService(db)
    return await service.list_runs(user.org_id, sandbox_id, status, limit, offset)


@router.get("/{run_id}", response_model=Run)
async def get_run(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get run details."""
    try:
        service = RunService(db)
        return await service.get_run(run_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=404, detail=e.to_dict())


@router.post("/{run_id}/start", response_model=Run)
async def start_run(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start a pending run."""
    try:
        service = RunService(db)
        return await service.start_run(run_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.post("/{run_id}/cancel", response_model=Run)
async def cancel_run(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancel a running run."""
    try:
        service = RunService(db)
        return await service.cancel_run(run_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.get("/{run_id}/trace")
async def get_run_trace(
    run_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get execution trace for a run."""
    try:
        service = RunService(db)
        trace = await service.get_run_trace(run_id, user.org_id)
        return {"run_id": run_id, "steps": trace}
    except SBaaSException as e:
        raise HTTPException(status_code=404, detail=e.to_dict())
