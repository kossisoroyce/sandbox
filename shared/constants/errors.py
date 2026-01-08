from enum import Enum


class ErrorCode(str, Enum):
    # Authentication & Authorization
    UNAUTHORIZED = "E1001"
    FORBIDDEN = "E1002"
    INVALID_TOKEN = "E1003"
    TOKEN_EXPIRED = "E1004"
    
    # Resource Errors
    SANDBOX_NOT_FOUND = "E2001"
    RUN_NOT_FOUND = "E2002"
    AGENT_NOT_FOUND = "E2003"
    TEMPLATE_NOT_FOUND = "E2004"
    
    # Validation Errors
    INVALID_REQUEST = "E3001"
    INVALID_CONFIG = "E3002"
    RESOURCE_LIMIT_EXCEEDED = "E3003"
    QUOTA_EXCEEDED = "E3004"
    
    # Runtime Errors
    SANDBOX_START_FAILED = "E4001"
    SANDBOX_ALREADY_RUNNING = "E4002"
    RUN_START_FAILED = "E4003"
    RUN_TIMEOUT = "E4004"
    AGENT_ERROR = "E4005"
    TOOL_EXECUTION_FAILED = "E4006"
    MEMORY_LIMIT_EXCEEDED = "E4007"
    
    # System Errors
    INTERNAL_ERROR = "E5001"
    SERVICE_UNAVAILABLE = "E5002"
    ORCHESTRATOR_ERROR = "E5003"


ERROR_MESSAGES = {
    ErrorCode.UNAUTHORIZED: "Authentication required",
    ErrorCode.FORBIDDEN: "Access denied",
    ErrorCode.INVALID_TOKEN: "Invalid authentication token",
    ErrorCode.TOKEN_EXPIRED: "Authentication token has expired",
    ErrorCode.SANDBOX_NOT_FOUND: "Sandbox not found",
    ErrorCode.RUN_NOT_FOUND: "Run not found",
    ErrorCode.AGENT_NOT_FOUND: "Agent not found",
    ErrorCode.TEMPLATE_NOT_FOUND: "Template not found",
    ErrorCode.INVALID_REQUEST: "Invalid request",
    ErrorCode.INVALID_CONFIG: "Invalid configuration",
    ErrorCode.RESOURCE_LIMIT_EXCEEDED: "Resource limit exceeded",
    ErrorCode.QUOTA_EXCEEDED: "Quota exceeded",
    ErrorCode.SANDBOX_START_FAILED: "Failed to start sandbox",
    ErrorCode.SANDBOX_ALREADY_RUNNING: "Sandbox is already running",
    ErrorCode.RUN_START_FAILED: "Failed to start run",
    ErrorCode.RUN_TIMEOUT: "Run timed out",
    ErrorCode.AGENT_ERROR: "Agent execution error",
    ErrorCode.TOOL_EXECUTION_FAILED: "Tool execution failed",
    ErrorCode.MEMORY_LIMIT_EXCEEDED: "Memory limit exceeded",
    ErrorCode.INTERNAL_ERROR: "Internal server error",
    ErrorCode.SERVICE_UNAVAILABLE: "Service temporarily unavailable",
    ErrorCode.ORCHESTRATOR_ERROR: "Orchestrator error",
}
