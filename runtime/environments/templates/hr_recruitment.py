"""
HR Recruitment Environment Template

Simulates talent acquisition with:
- Candidate pipeline management
- Resume screening
- Interview scheduling
- Offer management
- Onboarding workflows
"""

import random
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Set

from ..base import (
    BaseEnvironment,
    EnvironmentType,
    EnvironmentState,
    EnvironmentAction,
    ActionOutcome,
    Observation,
)


class HRRecruitmentEnvironment(BaseEnvironment):
    """Simulated HR recruitment and talent acquisition system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(
            env_type=EnvironmentType.SIMULATED,
            name="HR Recruitment",
            description="Talent acquisition, candidate screening, and hiring workflows",
            config=config or {},
        )
        self._rng = random.Random()
    
    def initialize(self, seed: int = None) -> EnvironmentState:
        if seed:
            self._rng.seed(seed)
        
        num_jobs = self.config.get("num_jobs", 10)
        num_candidates = self.config.get("num_candidates", 50)
        
        departments = ["Engineering", "Product", "Design", "Sales", "Marketing", "HR", "Finance"]
        levels = ["Junior", "Mid", "Senior", "Lead", "Manager", "Director"]
        
        jobs = {}
        for i in range(num_jobs):
            jid = f"JOB-{uuid.uuid4().hex[:6].upper()}"
            dept = self._rng.choice(departments)
            jobs[jid] = {
                "id": jid,
                "title": f"{self._rng.choice(levels)} {dept} Specialist",
                "department": dept,
                "status": self._rng.choice(["open", "open", "open", "on_hold", "filled"]),
                "salary_min": self._rng.randint(50, 150) * 1000,
                "salary_max": self._rng.randint(150, 300) * 1000,
                "remote": self._rng.choice([True, False]),
                "posted_date": (datetime.now() - timedelta(days=self._rng.randint(1, 60))).isoformat()[:10],
                "applicants_count": 0,
                "hiring_manager": f"Manager {self._rng.randint(1, 10)}",
            }
        
        stages = ["applied", "screening", "phone_interview", "technical", "onsite", "offer", "hired", "rejected"]
        skills = ["Python", "JavaScript", "React", "AWS", "SQL", "Leadership", "Communication", "Project Management"]
        
        candidates = {}
        job_ids = list(jobs.keys())
        for i in range(num_candidates):
            cid = f"CAN-{uuid.uuid4().hex[:6].upper()}"
            job_id = self._rng.choice(job_ids)
            stage = self._rng.choice(stages[:6])
            
            candidates[cid] = {
                "id": cid,
                "name": f"Candidate {i+1}",
                "email": f"candidate{i+1}@email.com",
                "job_id": job_id,
                "stage": stage,
                "skills": self._rng.sample(skills, self._rng.randint(2, 5)),
                "experience_years": self._rng.randint(1, 15),
                "score": self._rng.randint(60, 100),
                "source": self._rng.choice(["LinkedIn", "Indeed", "Referral", "Website", "Agency"]),
                "applied_date": (datetime.now() - timedelta(days=self._rng.randint(1, 30))).isoformat()[:10],
                "notes": [],
                "interviews": [],
            }
            jobs[job_id]["applicants_count"] += 1
        
        self.state = EnvironmentState(
            step=0,
            data={
                "jobs": jobs,
                "candidates": candidates,
                "interviews_scheduled": [],
                "offers_pending": [],
                "hires_this_month": self._rng.randint(2, 10),
            },
        )
        self._initialized = True
        return self.state
    
    def observe(self) -> Observation:
        jobs = self.state.data["jobs"]
        candidates = self.state.data["candidates"]
        
        open_jobs = [j for j in jobs.values() if j["status"] == "open"]
        screening = [c for c in candidates.values() if c["stage"] == "screening"]
        offers = [c for c in candidates.values() if c["stage"] == "offer"]
        
        return Observation(
            visible_state={
                "open_positions": len(open_jobs),
                "total_candidates": len(candidates),
                "awaiting_screening": len(screening),
                "pending_offers": len(offers),
                "hires_this_month": self.state.data["hires_this_month"],
            },
            events=[],
            messages=[f"{len(screening)} candidates need screening"] if screening else [],
        )
    
    def get_valid_actions(self) -> Set[str]:
        return {
            "view_candidate", "screen_candidate", "advance_candidate", "reject_candidate",
            "schedule_interview", "record_feedback", "extend_offer", "view_job",
            "search_candidates", "generate_report",
        }
    
    def apply(self, action: EnvironmentAction) -> ActionOutcome:
        handler = getattr(self, f"_action_{action.action_type}", None)
        if not handler:
            return ActionOutcome(success=False, error=f"Unknown action: {action.action_type}")
        try:
            return handler(action.parameters)
        except Exception as e:
            return ActionOutcome(success=False, error=str(e))
    
    def _action_view_candidate(self, params: Dict) -> ActionOutcome:
        cid = params.get("candidate_id")
        candidate = self.state.data["candidates"].get(cid)
        if not candidate:
            return ActionOutcome(success=False, error=f"Candidate {cid} not found")
        job = self.state.data["jobs"].get(candidate["job_id"], {})
        return ActionOutcome(
            success=True,
            effects=[{"type": "candidate_details", "candidate": candidate, "job_title": job.get("title")}],
        )
    
    def _action_screen_candidate(self, params: Dict) -> ActionOutcome:
        cid = params.get("candidate_id")
        decision = params.get("decision", "pass")
        candidate = self.state.data["candidates"].get(cid)
        if not candidate:
            return ActionOutcome(success=False, error=f"Candidate {cid} not found")
        
        if decision == "pass":
            candidate["stage"] = "phone_interview"
        else:
            candidate["stage"] = "rejected"
        candidate["notes"].append({"type": "screening", "decision": decision, "date": datetime.now().isoformat()})
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "candidate_screened", "decision": decision}])
    
    def _action_advance_candidate(self, params: Dict) -> ActionOutcome:
        cid = params.get("candidate_id")
        candidate = self.state.data["candidates"].get(cid)
        if not candidate:
            return ActionOutcome(success=False, error=f"Candidate {cid} not found")
        
        stage_order = ["applied", "screening", "phone_interview", "technical", "onsite", "offer", "hired"]
        current_idx = stage_order.index(candidate["stage"]) if candidate["stage"] in stage_order else 0
        if current_idx < len(stage_order) - 1:
            candidate["stage"] = stage_order[current_idx + 1]
            self.state.version += 1
            return ActionOutcome(success=True, state_changed=True, effects=[{"type": "candidate_advanced", "new_stage": candidate["stage"]}])
        return ActionOutcome(success=False, error="Candidate already at final stage")
    
    def _action_reject_candidate(self, params: Dict) -> ActionOutcome:
        cid = params.get("candidate_id")
        reason = params.get("reason", "Not a fit")
        candidate = self.state.data["candidates"].get(cid)
        if not candidate:
            return ActionOutcome(success=False, error=f"Candidate {cid} not found")
        candidate["stage"] = "rejected"
        candidate["rejection_reason"] = reason
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "candidate_rejected"}])
    
    def _action_extend_offer(self, params: Dict) -> ActionOutcome:
        cid = params.get("candidate_id")
        salary = params.get("salary")
        candidate = self.state.data["candidates"].get(cid)
        if not candidate:
            return ActionOutcome(success=False, error=f"Candidate {cid} not found")
        candidate["stage"] = "offer"
        candidate["offer"] = {"salary": salary, "extended_date": datetime.now().isoformat()}
        self.state.version += 1
        return ActionOutcome(success=True, state_changed=True, effects=[{"type": "offer_extended", "salary": salary}])
    
    def _action_search_candidates(self, params: Dict) -> ActionOutcome:
        stage = params.get("stage")
        job_id = params.get("job_id")
        min_score = params.get("min_score", 0)
        
        results = []
        for c in self.state.data["candidates"].values():
            if stage and c["stage"] != stage:
                continue
            if job_id and c["job_id"] != job_id:
                continue
            if c["score"] < min_score:
                continue
            results.append({"id": c["id"], "name": c["name"], "stage": c["stage"], "score": c["score"]})
        
        return ActionOutcome(success=True, effects=[{"type": "search_results", "count": len(results), "candidates": results[:20]}])
    
    def _action_view_job(self, params: Dict) -> ActionOutcome:
        job_id = params.get("job_id")
        job = self.state.data["jobs"].get(job_id)
        if not job:
            return ActionOutcome(success=False, error=f"Job {job_id} not found")
        return ActionOutcome(success=True, effects=[{"type": "job_details", "job": job}])
    
    def _action_generate_report(self, params: Dict) -> ActionOutcome:
        jobs = self.state.data["jobs"]
        candidates = self.state.data["candidates"]
        by_stage = {}
        for c in candidates.values():
            by_stage[c["stage"]] = by_stage.get(c["stage"], 0) + 1
        return ActionOutcome(
            success=True,
            effects=[{
                "type": "recruitment_report",
                "open_positions": len([j for j in jobs.values() if j["status"] == "open"]),
                "total_candidates": len(candidates),
                "by_stage": by_stage,
                "hires_this_month": self.state.data["hires_this_month"],
            }],
        )
