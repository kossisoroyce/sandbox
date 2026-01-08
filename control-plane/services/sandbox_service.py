from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import httpx

from ..db.models import SandboxDB, SandboxStatusDB, Organization
from ..core.config import get_settings
from shared.models import (
    Sandbox,
    SandboxCreate,
    SandboxStatus,
    IsolationLevel,
    ResourceLimits,
    generate_id,
)
from shared.utils import NotFoundError, ValidationError
from shared.constants import ErrorCode

settings = get_settings()


class SandboxService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create_sandbox(
        self,
        data: SandboxCreate,
        org_id: str,
        user_id: str
    ) -> Sandbox:
        org = self.db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise NotFoundError(ErrorCode.SANDBOX_NOT_FOUND, "Organization not found")
        
        sandbox_count = self.db.query(SandboxDB).filter(
            SandboxDB.org_id == org_id,
            SandboxDB.status.notin_([SandboxStatusDB.TERMINATED, SandboxStatusDB.FAILED])
        ).count()
        
        if sandbox_count >= org.max_sandboxes:
            raise ValidationError(
                ErrorCode.QUOTA_EXCEEDED,
                f"Maximum sandbox limit ({org.max_sandboxes}) reached"
            )
        
        sandbox_id = generate_id("sbx")
        
        db_sandbox = SandboxDB(
            id=sandbox_id,
            org_id=org_id,
            user_id=user_id,
            name=data.name,
            description=data.description,
            template_id=data.template_id,
            status=SandboxStatusDB.CREATED,
            isolation_level=data.isolation_level.value,
            resources=data.resources.model_dump(),
            environment_config=data.environment_config,
            metadata=data.metadata,
        )
        
        self.db.add(db_sandbox)
        self.db.commit()
        self.db.refresh(db_sandbox)
        
        return self._to_model(db_sandbox)
    
    async def get_sandbox(self, sandbox_id: str, org_id: str) -> Sandbox:
        db_sandbox = self.db.query(SandboxDB).filter(
            SandboxDB.id == sandbox_id,
            SandboxDB.org_id == org_id
        ).first()
        
        if not db_sandbox:
            raise NotFoundError(ErrorCode.SANDBOX_NOT_FOUND)
        
        return self._to_model(db_sandbox)
    
    async def list_sandboxes(
        self,
        org_id: str,
        status: Optional[SandboxStatus] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Sandbox]:
        query = self.db.query(SandboxDB).filter(SandboxDB.org_id == org_id)
        
        if status:
            query = query.filter(SandboxDB.status == SandboxStatusDB(status.value))
        
        db_sandboxes = query.order_by(SandboxDB.created_at.desc()).offset(offset).limit(limit).all()
        
        return [self._to_model(s) for s in db_sandboxes]
    
    async def start_sandbox(self, sandbox_id: str, org_id: str) -> Sandbox:
        db_sandbox = self.db.query(SandboxDB).filter(
            SandboxDB.id == sandbox_id,
            SandboxDB.org_id == org_id
        ).first()
        
        if not db_sandbox:
            raise NotFoundError(ErrorCode.SANDBOX_NOT_FOUND)
        
        if db_sandbox.status not in [SandboxStatusDB.CREATED, SandboxStatusDB.READY]:
            raise ValidationError(
                ErrorCode.SANDBOX_ALREADY_RUNNING,
                f"Cannot start sandbox in {db_sandbox.status} state"
            )
        
        db_sandbox.status = SandboxStatusDB.INITIALIZING
        self.db.commit()
        
        try:
            async with httpx.AsyncClient(timeout=settings.orchestrator_timeout) as client:
                response = await client.post(
                    f"{settings.orchestrator_url}/schedule",
                    json={
                        "id": sandbox_id,
                        "isolation_level": db_sandbox.isolation_level,
                        "resources": db_sandbox.resources,
                        "environment_config": db_sandbox.environment_config,
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                db_sandbox.container_id = result.get("container_id")
                db_sandbox.endpoint = result.get("endpoint")
                db_sandbox.status = SandboxStatusDB.READY
                self.db.commit()
                
        except Exception as e:
            db_sandbox.status = SandboxStatusDB.FAILED
            self.db.commit()
            raise ValidationError(ErrorCode.SANDBOX_START_FAILED, str(e))
        
        self.db.refresh(db_sandbox)
        return self._to_model(db_sandbox)
    
    async def stop_sandbox(self, sandbox_id: str, org_id: str) -> Sandbox:
        db_sandbox = self.db.query(SandboxDB).filter(
            SandboxDB.id == sandbox_id,
            SandboxDB.org_id == org_id
        ).first()
        
        if not db_sandbox:
            raise NotFoundError(ErrorCode.SANDBOX_NOT_FOUND)
        
        if db_sandbox.container_id:
            try:
                async with httpx.AsyncClient(timeout=settings.orchestrator_timeout) as client:
                    await client.post(
                        f"{settings.orchestrator_url}/terminate/{db_sandbox.container_id}"
                    )
            except Exception:
                pass
        
        db_sandbox.status = SandboxStatusDB.TERMINATED
        db_sandbox.container_id = None
        db_sandbox.endpoint = None
        self.db.commit()
        self.db.refresh(db_sandbox)
        
        return self._to_model(db_sandbox)
    
    async def delete_sandbox(self, sandbox_id: str, org_id: str) -> bool:
        sandbox = await self.stop_sandbox(sandbox_id, org_id)
        
        db_sandbox = self.db.query(SandboxDB).filter(SandboxDB.id == sandbox_id).first()
        if db_sandbox:
            self.db.delete(db_sandbox)
            self.db.commit()
        
        return True
    
    def _to_model(self, db_sandbox: SandboxDB) -> Sandbox:
        return Sandbox(
            id=db_sandbox.id,
            name=db_sandbox.name,
            description=db_sandbox.description,
            template_id=db_sandbox.template_id,
            org_id=db_sandbox.org_id,
            user_id=db_sandbox.user_id,
            status=SandboxStatus(db_sandbox.status.value),
            isolation_level=IsolationLevel(db_sandbox.isolation_level),
            resources=ResourceLimits(**db_sandbox.resources),
            environment_config=db_sandbox.environment_config,
            metadata=db_sandbox.metadata,
            container_id=db_sandbox.container_id,
            endpoint=db_sandbox.endpoint,
            created_at=db_sandbox.created_at,
            updated_at=db_sandbox.updated_at,
        )
