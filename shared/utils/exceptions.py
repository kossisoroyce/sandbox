from typing import Optional, Dict, Any
from ..constants.errors import ErrorCode, ERROR_MESSAGES


class SBaaSException(Exception):
    """Base exception for all SBaaS errors."""
    
    def __init__(
        self,
        code: ErrorCode,
        message: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.code = code
        self.message = message or ERROR_MESSAGES.get(code, "Unknown error")
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "error": {
                "code": self.code.value,
                "message": self.message,
                "details": self.details
            }
        }


class AuthenticationError(SBaaSException):
    """Authentication related errors."""
    pass


class AuthorizationError(SBaaSException):
    """Authorization related errors."""
    pass


class NotFoundError(SBaaSException):
    """Resource not found errors."""
    pass


class ValidationError(SBaaSException):
    """Validation errors."""
    pass


class RuntimeError(SBaaSException):
    """Runtime execution errors."""
    pass


class SystemError(SBaaSException):
    """System-level errors."""
    pass
