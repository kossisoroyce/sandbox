from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import json
import asyncio
from contextlib import asynccontextmanager


class SpanKind(str, Enum):
    INTERNAL = "internal"
    AGENT_STEP = "agent_step"
    TOOL_CALL = "tool_call"
    LLM_CALL = "llm_call"
    MEMORY_OP = "memory_op"
    ENV_ACTION = "env_action"


class SpanStatus(str, Enum):
    UNSET = "unset"
    OK = "ok"
    ERROR = "error"


@dataclass
class SpanEvent:
    name: str
    timestamp: datetime
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Span:
    trace_id: str
    span_id: str
    name: str
    kind: SpanKind
    parent_span_id: Optional[str] = None
    
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    
    status: SpanStatus = SpanStatus.UNSET
    status_message: str = ""
    
    attributes: Dict[str, Any] = field(default_factory=dict)
    events: List[SpanEvent] = field(default_factory=list)
    
    def set_attribute(self, key: str, value: Any):
        self.attributes[key] = value
    
    def add_event(self, name: str, attributes: Dict[str, Any] = None):
        self.events.append(SpanEvent(
            name=name,
            timestamp=datetime.utcnow(),
            attributes=attributes or {},
        ))
    
    def set_status(self, status: SpanStatus, message: str = ""):
        self.status = status
        self.status_message = message
    
    def end(self):
        self.end_time = datetime.utcnow()
    
    @property
    def duration_ms(self) -> int:
        if not self.end_time:
            return 0
        return int((self.end_time - self.start_time).total_seconds() * 1000)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "name": self.name,
            "kind": self.kind.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": self.duration_ms,
            "status": self.status.value,
            "status_message": self.status_message,
            "attributes": self.attributes,
            "events": [
                {
                    "name": e.name,
                    "timestamp": e.timestamp.isoformat(),
                    "attributes": e.attributes,
                }
                for e in self.events
            ],
        }


@dataclass
class Trace:
    trace_id: str
    run_id: str
    sandbox_id: str
    spans: List[Span] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    def add_span(self, span: Span):
        self.spans.append(span)
    
    def get_root_span(self) -> Optional[Span]:
        for span in self.spans:
            if span.parent_span_id is None:
                return span
        return None
    
    def get_span_tree(self) -> Dict[str, Any]:
        """Build hierarchical span tree."""
        span_map = {s.span_id: s for s in self.spans}
        children: Dict[str, List[str]] = {s.span_id: [] for s in self.spans}
        
        root_spans = []
        for span in self.spans:
            if span.parent_span_id and span.parent_span_id in children:
                children[span.parent_span_id].append(span.span_id)
            elif span.parent_span_id is None:
                root_spans.append(span.span_id)
        
        def build_tree(span_id: str) -> Dict[str, Any]:
            span = span_map[span_id]
            return {
                **span.to_dict(),
                "children": [build_tree(c) for c in children[span_id]],
            }
        
        return {
            "trace_id": self.trace_id,
            "run_id": self.run_id,
            "trees": [build_tree(r) for r in root_spans],
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "run_id": self.run_id,
            "sandbox_id": self.sandbox_id,
            "created_at": self.created_at.isoformat(),
            "spans": [s.to_dict() for s in self.spans],
            "span_count": len(self.spans),
            "total_duration_ms": sum(s.duration_ms for s in self.spans),
        }


class Tracer:
    """Distributed tracing for agent execution."""
    
    def __init__(self, run_id: str, sandbox_id: str):
        self.run_id = run_id
        self.sandbox_id = sandbox_id
        self.trace_id = str(uuid.uuid4())
        self.trace = Trace(
            trace_id=self.trace_id,
            run_id=run_id,
            sandbox_id=sandbox_id,
        )
        self._current_span: Optional[Span] = None
        self._span_stack: List[Span] = []
    
    def start_span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        attributes: Dict[str, Any] = None,
    ) -> Span:
        """Start a new span."""
        span = Span(
            trace_id=self.trace_id,
            span_id=str(uuid.uuid4())[:16],
            name=name,
            kind=kind,
            parent_span_id=self._current_span.span_id if self._current_span else None,
            attributes=attributes or {},
        )
        
        self.trace.add_span(span)
        self._span_stack.append(span)
        self._current_span = span
        
        return span
    
    def end_span(self, status: SpanStatus = SpanStatus.OK, message: str = ""):
        """End the current span."""
        if self._current_span:
            self._current_span.set_status(status, message)
            self._current_span.end()
            self._span_stack.pop()
            self._current_span = self._span_stack[-1] if self._span_stack else None
    
    @asynccontextmanager
    async def span(
        self,
        name: str,
        kind: SpanKind = SpanKind.INTERNAL,
        attributes: Dict[str, Any] = None,
    ):
        """Context manager for spans."""
        span = self.start_span(name, kind, attributes)
        try:
            yield span
            self.end_span(SpanStatus.OK)
        except Exception as e:
            self.end_span(SpanStatus.ERROR, str(e))
            raise
    
    def record_agent_step(
        self,
        step_number: int,
        phase: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        tokens_used: int = 0,
    ):
        """Record an agent execution step."""
        span = self.start_span(
            f"step_{step_number}_{phase}",
            SpanKind.AGENT_STEP,
            {
                "step_number": step_number,
                "phase": phase,
                "tokens_used": tokens_used,
            },
        )
        span.add_event("input", {"data": json.dumps(input_data)[:1000]})
        span.add_event("output", {"data": json.dumps(output_data)[:1000]})
        self.end_span(SpanStatus.OK)
    
    def record_tool_call(
        self,
        tool_id: str,
        params: Dict[str, Any],
        result: Any,
        success: bool,
        duration_ms: int,
    ):
        """Record a tool execution."""
        span = self.start_span(
            f"tool_{tool_id}",
            SpanKind.TOOL_CALL,
            {
                "tool_id": tool_id,
                "success": success,
                "duration_ms": duration_ms,
            },
        )
        span.add_event("params", {"data": json.dumps(params)[:500]})
        span.add_event("result", {"data": str(result)[:500]})
        self.end_span(SpanStatus.OK if success else SpanStatus.ERROR)
    
    def record_llm_call(
        self,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        duration_ms: int,
    ):
        """Record an LLM API call."""
        span = self.start_span(
            f"llm_{model}",
            SpanKind.LLM_CALL,
            {
                "model": model,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "duration_ms": duration_ms,
            },
        )
        self.end_span(SpanStatus.OK)
    
    def get_trace(self) -> Trace:
        """Get the complete trace."""
        return self.trace
    
    def export_json(self) -> str:
        """Export trace as JSON."""
        return json.dumps(self.trace.to_dict(), indent=2)
