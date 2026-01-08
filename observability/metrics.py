from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from collections import defaultdict
import statistics


@dataclass
class MetricPoint:
    value: float
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)


class MetricsCollector:
    """Production-grade metrics collection for agent observability."""
    
    def __init__(self, run_id: str, sandbox_id: str = ""):
        self.run_id = run_id
        self.sandbox_id = sandbox_id
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._histograms: Dict[str, List[float]] = defaultdict(list)
        self._history: List[MetricPoint] = []
    
    def increment(self, metric_name: str, value: int = 1, labels: Dict[str, str] = None):
        key = self._make_key(metric_name, labels)
        self._counters[key] += value
        self._record(metric_name, float(self._counters[key]), labels)
    
    def gauge(self, metric_name: str, value: float, labels: Dict[str, str] = None):
        key = self._make_key(metric_name, labels)
        self._gauges[key] = value
        self._record(metric_name, value, labels)
    
    def histogram(self, metric_name: str, value: float, labels: Dict[str, str] = None):
        key = self._make_key(metric_name, labels)
        self._histograms[key].append(value)
        self._record(metric_name, value, labels)
    
    def timing(self, metric_name: str, duration_ms: float, labels: Dict[str, str] = None):
        self.histogram(f"{metric_name}_duration_ms", duration_ms, labels)
    
    def _make_key(self, name: str, labels: Dict[str, str] = None) -> str:
        if not labels:
            return name
        label_str = ",".join(f"{k}={v}" for k, v in sorted(labels.items()))
        return f"{name}{{{label_str}}}"
    
    def _record(self, name: str, value: float, labels: Dict[str, str] = None):
        self._history.append(MetricPoint(
            value=value,
            timestamp=datetime.utcnow(),
            labels={"metric": name, **(labels or {})},
        ))
        if len(self._history) > 10000:
            self._history = self._history[-5000:]
    
    def get_counter(self, metric_name: str, labels: Dict[str, str] = None) -> int:
        return self._counters.get(self._make_key(metric_name, labels), 0)
    
    def get_gauge(self, metric_name: str, labels: Dict[str, str] = None) -> Optional[float]:
        return self._gauges.get(self._make_key(metric_name, labels))
    
    def get_histogram_stats(self, metric_name: str, labels: Dict[str, str] = None) -> Dict[str, float]:
        key = self._make_key(metric_name, labels)
        values = self._histograms.get(key, [])
        if not values:
            return {}
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": statistics.mean(values),
            "median": statistics.median(values),
            "p95": sorted(values)[int(len(values) * 0.95)] if len(values) >= 20 else max(values),
            "p99": sorted(values)[int(len(values) * 0.99)] if len(values) >= 100 else max(values),
        }
    
    def get_snapshot(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "sandbox_id": self.sandbox_id,
            "timestamp": datetime.utcnow().isoformat(),
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "histograms": {k: self.get_histogram_stats(k) for k in self._histograms},
        }
    
    def export_prometheus(self) -> str:
        lines = []
        for key, value in self._counters.items():
            lines.append(f"sbaas_{key.replace('.', '_')} {value}")
        for key, value in self._gauges.items():
            lines.append(f"sbaas_{key.replace('.', '_')} {value}")
        return "\n".join(lines)


class AgentMetrics:
    """Pre-defined metrics for agent execution."""
    
    STEPS_TOTAL = "agent.steps.total"
    STEPS_SUCCESS = "agent.steps.success"
    STEPS_FAILED = "agent.steps.failed"
    TOKENS_USED = "agent.tokens.used"
    TOOL_CALLS = "agent.tool.calls"
    TOOL_ERRORS = "agent.tool.errors"
    MEMORY_OPS = "agent.memory.operations"
    PLANNING_TIME = "agent.planning.duration"
    ACTION_TIME = "agent.action.duration"
    GOAL_PROGRESS = "agent.goal.progress"
    
    @staticmethod
    def record_step(collector: MetricsCollector, success: bool, tokens: int, duration_ms: float):
        collector.increment(AgentMetrics.STEPS_TOTAL)
        if success:
            collector.increment(AgentMetrics.STEPS_SUCCESS)
        else:
            collector.increment(AgentMetrics.STEPS_FAILED)
        collector.increment(AgentMetrics.TOKENS_USED, tokens)
        collector.timing(AgentMetrics.ACTION_TIME, duration_ms)
    
    @staticmethod
    def record_tool_call(collector: MetricsCollector, tool_id: str, success: bool, duration_ms: float):
        collector.increment(AgentMetrics.TOOL_CALLS, labels={"tool": tool_id})
        if not success:
            collector.increment(AgentMetrics.TOOL_ERRORS, labels={"tool": tool_id})
        collector.timing(f"tool.{tool_id}", duration_ms)
