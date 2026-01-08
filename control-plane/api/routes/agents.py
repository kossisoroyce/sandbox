from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..deps import get_current_user, CurrentUser
from ...db.database import get_db
from ...services import AgentService
from shared.models import Agent, AgentCreate, AgentType
from shared.utils import SBaaSException

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("", response_model=Agent, status_code=201)
async def create_agent(
    data: AgentCreate,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new agent configuration."""
    try:
        service = AgentService(db)
        return await service.create_agent(data, user.org_id, user.user_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())


@router.get("", response_model=List[Agent])
async def list_agents(
    agent_type: Optional[AgentType] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List all agents."""
    service = AgentService(db)
    return await service.list_agents(user.org_id, agent_type, limit, offset)


@router.get("/{agent_id}", response_model=Agent)
async def get_agent(
    agent_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get agent details."""
    try:
        service = AgentService(db)
        return await service.get_agent(agent_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=404, detail=e.to_dict())


@router.delete("/{agent_id}", status_code=204)
async def delete_agent(
    agent_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete an agent."""
    try:
        service = AgentService(db)
        await service.delete_agent(agent_id, user.org_id)
    except SBaaSException as e:
        raise HTTPException(status_code=400, detail=e.to_dict())
