from typing import Optional, List
from sqlalchemy.orm import Session

from ..db.models import AgentDB
from shared.models import (
    Agent,
    AgentCreate,
    AgentType,
    generate_id,
)
from shared.utils import NotFoundError
from shared.constants import ErrorCode


class AgentService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create_agent(
        self,
        data: AgentCreate,
        org_id: str,
        user_id: str
    ) -> Agent:
        agent_id = generate_id("agt")
        
        db_agent = AgentDB(
            id=agent_id,
            org_id=org_id,
            user_id=user_id,
            name=data.name,
            agent_type=data.agent_type.value,
            model_config=data.model_config,
            system_prompt=data.system_prompt,
            tools=data.tools,
            metadata=data.metadata,
        )
        
        self.db.add(db_agent)
        self.db.commit()
        self.db.refresh(db_agent)
        
        return self._to_model(db_agent)
    
    async def get_agent(self, agent_id: str, org_id: str) -> Agent:
        db_agent = self.db.query(AgentDB).filter(
            AgentDB.id == agent_id,
            AgentDB.org_id == org_id
        ).first()
        
        if not db_agent:
            raise NotFoundError(ErrorCode.AGENT_NOT_FOUND)
        
        return self._to_model(db_agent)
    
    async def list_agents(
        self,
        org_id: str,
        agent_type: Optional[AgentType] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Agent]:
        query = self.db.query(AgentDB).filter(AgentDB.org_id == org_id)
        
        if agent_type:
            query = query.filter(AgentDB.agent_type == agent_type.value)
        
        db_agents = query.order_by(AgentDB.created_at.desc()).offset(offset).limit(limit).all()
        
        return [self._to_model(a) for a in db_agents]
    
    async def update_agent(
        self,
        agent_id: str,
        org_id: str,
        **updates
    ) -> Agent:
        db_agent = self.db.query(AgentDB).filter(
            AgentDB.id == agent_id,
            AgentDB.org_id == org_id
        ).first()
        
        if not db_agent:
            raise NotFoundError(ErrorCode.AGENT_NOT_FOUND)
        
        for key, value in updates.items():
            if hasattr(db_agent, key) and value is not None:
                setattr(db_agent, key, value)
        
        self.db.commit()
        self.db.refresh(db_agent)
        
        return self._to_model(db_agent)
    
    async def delete_agent(self, agent_id: str, org_id: str) -> bool:
        db_agent = self.db.query(AgentDB).filter(
            AgentDB.id == agent_id,
            AgentDB.org_id == org_id
        ).first()
        
        if not db_agent:
            raise NotFoundError(ErrorCode.AGENT_NOT_FOUND)
        
        self.db.delete(db_agent)
        self.db.commit()
        
        return True
    
    def _to_model(self, db_agent: AgentDB) -> Agent:
        return Agent(
            id=db_agent.id,
            name=db_agent.name,
            org_id=db_agent.org_id,
            user_id=db_agent.user_id,
            agent_type=AgentType(db_agent.agent_type),
            model_config=db_agent.model_config,
            system_prompt=db_agent.system_prompt,
            tools=db_agent.tools,
            metadata=db_agent.metadata,
            created_at=db_agent.created_at,
            updated_at=db_agent.updated_at,
        )
