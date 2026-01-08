from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
import httpx

from ..db.models import RunDB, RunStatusDB, SandboxDB, SandboxStatusDB, AgentDB, StepDB
from ..core.config import get_settings
from shared.models import (
    Run,
    RunCreate,
    RunStatus,
    RunConfig,
    generate_id,
)
from shared.utils import NotFoundError, ValidationError
from shared.constants import ErrorCode

settings = get_settings()


class RunService:
    def __init__(self, db: Session):
        self.db = db
    
    async def create_run(
        self,
        sandbox_id: str,
        data: RunCreate,
        org_id: str,
        user_id: str
    ) -> Run:
        sandbox = self.db.query(SandboxDB).filter(
            SandboxDB.id == sandbox_id,
            SandboxDB.org_id == org_id
        ).first()
        
        if not sandbox:
            raise NotFoundError(ErrorCode.SANDBOX_NOT_FOUND)
        
        if sandbox.status != SandboxStatusDB.READY:
            raise ValidationError(
                ErrorCode.INVALID_REQUEST,
                f"Sandbox must be in READY state, current: {sandbox.status.value}"
            )
        
        agent = self.db.query(AgentDB).filter(
            AgentDB.id == data.agent_id,
            AgentDB.org_id == org_id
        ).first()
        
        if not agent:
            raise NotFoundError(ErrorCode.AGENT_NOT_FOUND)
        
        run_id = generate_id("run")
        
        db_run = RunDB(
            id=run_id,
            sandbox_id=sandbox_id,
            agent_id=data.agent_id,
            org_id=org_id,
            user_id=user_id,
            config=data.config.model_dump(),
            initial_goal=data.initial_goal,
            context=data.context,
            status=RunStatusDB.PENDING,
        )
        
        self.db.add(db_run)
        self.db.commit()
        self.db.refresh(db_run)
        
        return self._to_model(db_run)
    
    async def start_run(self, run_id: str, org_id: str) -> Run:
        db_run = self.db.query(RunDB).filter(
            RunDB.id == run_id,
            RunDB.org_id == org_id
        ).first()
        
        if not db_run:
            raise NotFoundError(ErrorCode.RUN_NOT_FOUND)
        
        if db_run.status != RunStatusDB.PENDING:
            raise ValidationError(
                ErrorCode.INVALID_REQUEST,
                f"Run must be in PENDING state, current: {db_run.status.value}"
            )
        
        sandbox = self.db.query(SandboxDB).filter(SandboxDB.id == db_run.sandbox_id).first()
        
        if not sandbox or not sandbox.endpoint:
            raise ValidationError(ErrorCode.SANDBOX_NOT_FOUND, "Sandbox not available")
        
        db_run.status = RunStatusDB.INITIALIZING
        db_run.started_at = datetime.utcnow()
        self.db.commit()
        
        try:
            async with httpx.AsyncClient(timeout=settings.orchestrator_timeout) as client:
                response = await client.post(
                    f"{sandbox.endpoint}/runs",
                    json={
                        "run_id": run_id,
                        "agent_id": db_run.agent_id,
                        "config": db_run.config,
                        "initial_goal": db_run.initial_goal,
                        "context": db_run.context,
                    }
                )
                response.raise_for_status()
                
                db_run.status = RunStatusDB.RUNNING
                sandbox.status = SandboxStatusDB.RUNNING
                self.db.commit()
                
        except Exception as e:
            db_run.status = RunStatusDB.FAILED
            db_run.error = str(e)
            self.db.commit()
            raise ValidationError(ErrorCode.RUN_START_FAILED, str(e))
        
        self.db.refresh(db_run)
        return self._to_model(db_run)
    
    async def get_run(self, run_id: str, org_id: str) -> Run:
        db_run = self.db.query(RunDB).filter(
            RunDB.id == run_id,
            RunDB.org_id == org_id
        ).first()
        
        if not db_run:
            raise NotFoundError(ErrorCode.RUN_NOT_FOUND)
        
        return self._to_model(db_run)
    
    async def list_runs(
        self,
        org_id: str,
        sandbox_id: Optional[str] = None,
        status: Optional[RunStatus] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Run]:
        query = self.db.query(RunDB).filter(RunDB.org_id == org_id)
        
        if sandbox_id:
            query = query.filter(RunDB.sandbox_id == sandbox_id)
        if status:
            query = query.filter(RunDB.status == RunStatusDB(status.value))
        
        db_runs = query.order_by(RunDB.created_at.desc()).offset(offset).limit(limit).all()
        
        return [self._to_model(r) for r in db_runs]
    
    async def cancel_run(self, run_id: str, org_id: str) -> Run:
        db_run = self.db.query(RunDB).filter(
            RunDB.id == run_id,
            RunDB.org_id == org_id
        ).first()
        
        if not db_run:
            raise NotFoundError(ErrorCode.RUN_NOT_FOUND)
        
        if db_run.status in [RunStatusDB.COMPLETED, RunStatusDB.FAILED, RunStatusDB.CANCELLED]:
            raise ValidationError(
                ErrorCode.INVALID_REQUEST,
                f"Cannot cancel run in {db_run.status.value} state"
            )
        
        sandbox = self.db.query(SandboxDB).filter(SandboxDB.id == db_run.sandbox_id).first()
        
        if sandbox and sandbox.endpoint:
            try:
                async with httpx.AsyncClient(timeout=10) as client:
                    await client.post(f"{sandbox.endpoint}/runs/{run_id}/cancel")
            except Exception:
                pass
        
        db_run.status = RunStatusDB.CANCELLED
        db_run.completed_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_run)
        
        return self._to_model(db_run)
    
    async def get_run_trace(self, run_id: str, org_id: str) -> List[dict]:
        db_run = self.db.query(RunDB).filter(
            RunDB.id == run_id,
            RunDB.org_id == org_id
        ).first()
        
        if not db_run:
            raise NotFoundError(ErrorCode.RUN_NOT_FOUND)
        
        steps = self.db.query(StepDB).filter(
            StepDB.run_id == run_id
        ).order_by(StepDB.step_number).all()
        
        return [
            {
                "step_number": s.step_number,
                "phase": s.phase,
                "input": s.input_data,
                "output": s.output_data,
                "tokens_used": s.tokens_used,
                "duration_ms": s.duration_ms,
                "timestamp": s.created_at.isoformat(),
            }
            for s in steps
        ]
    
    def _to_model(self, db_run: RunDB) -> Run:
        return Run(
            id=db_run.id,
            sandbox_id=db_run.sandbox_id,
            agent_id=db_run.agent_id,
            org_id=db_run.org_id,
            user_id=db_run.user_id,
            config=RunConfig(**db_run.config),
            initial_goal=db_run.initial_goal,
            context=db_run.context,
            status=RunStatus(db_run.status.value),
            current_step=db_run.current_step,
            total_tokens=db_run.total_tokens,
            started_at=db_run.started_at,
            completed_at=db_run.completed_at,
            error=db_run.error,
            result=db_run.result,
            created_at=db_run.created_at,
            updated_at=db_run.updated_at,
        )
