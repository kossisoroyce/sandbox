from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_current_user, CurrentUser
from ...db.database import get_db
from ...services import SandboxService
from shared.models import Sandbox, SandboxCreate, SandboxStatus
from shared.utils import SBaaSException

router = APIRouter(prefix="/sandboxes", tags=["sandboxes"])


@router.post("", response_model=Sandbox, status_code=201)
async def create_sandbox(
    data: SandboxCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new sandbox environment."""
    try:
        service = SandboxService(db)
        return await service.create_sandbox(data, user.org_id, user.user_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.get("", response_model=List[Sandbox])
async def list_sandboxes(
    status: Optional[SandboxStatus] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all sandboxes for the organization."""
    service = SandboxService(db)
    return await service.list_sandboxes(user.org_id, status, limit, offset)


@router.get("/{sandbox_id}", response_model=Sandbox)
async def get_sandbox(
    sandbox_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get sandbox details."""
    try:
        service = SandboxService(db)
        return await service.get_sandbox(sandbox_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=404, detail=e.to_dict())


@router.post("/{sandbox_id}/start", response_model=Sandbox)
async def start_sandbox(
    sandbox_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start a sandbox (provision container)."""
    try:
        service = SandboxService(db)
        return await service.start_sandbox(sandbox_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.post("/{sandbox_id}/stop", response_model=Sandbox)
async def stop_sandbox(
    sandbox_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Stop a running sandbox."""
    try:
        service = SandboxService(db)
        return await service.stop_sandbox(sandbox_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.delete("/{sandbox_id}", status_code=204)
async def delete_sandbox(
    sandbox_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a sandbox."""
    try:
        service = SandboxService(db)
        await service.delete_sandbox(sandbox_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
