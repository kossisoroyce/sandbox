import json
import time
from typing import Any, Dict

class EventType:
    AGENT_THOUGHT = "agent_thought"
    TOOL_USAGE = "tool_usage"
    ENV_OBSERVATION = "env_observation"
    SYSTEM_INFO = "system_info"

class StructuredLogger:
    def __init__(self, run_id: str):
        self.run_id = run_id

    def log_event(self, event_type: str, payload: Dict[str, Any]):
        event = {
            "timestamp": time.time(),
            "run_id": self.run_id,
            "type": event_type,
            "payload": payload
        }
        # In a real system, this would write to a DB, ElasticSearch, or a file stream
        print(json.dumps(event))

    def log_thought(self, thought: str):
        self.log_event(EventType.AGENT_THOUGHT, {"thought": thought})

    def log_tool(self, tool_name: str, params: Dict, result: Any):
        self.log_event(EventType.TOOL_USAGE, {
            "tool": tool_name,
            "params": params,
            "result": str(result)
        })
