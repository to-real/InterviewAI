"""
InterviewAI Custom Exception Classes
Defines specific exception types for different error scenarios.
"""

from typing import Optional, Dict, Any


class InterviewAIException(Exception):
    """
    Base exception class for InterviewAI application.

    All custom exceptions should inherit from this class.
    """

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code or "UNKNOWN_ERROR"
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary for API responses."""
        return {
            "error_type": self.__class__.__name__,
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details
        }


class ConfigurationError(InterviewAIException):
    """Raised when there's a configuration issue."""

    def __init__(self, message: str, missing_config: Optional[str] = None):
        details = {"missing_config": missing_config} if missing_config else {}
        super().__init__(message, "CONFIG_ERROR", details)


class ResumeParsingError(InterviewAIException):
    """Raised when resume parsing fails."""

    def __init__(self, message: str, resume_format: Optional[str] = None):
        details = {"resume_format": resume_format} if resume_format else {}
        super().__init__(message, "RESUME_PARSING_ERROR", details)


class LLMServiceError(InterviewAIException):
    """Raised when LLM service encounters issues."""

    def __init__(
        self,
        message: str,
        service: Optional[str] = None,
        model: Optional[str] = None,
        retry_count: Optional[int] = None
    ):
        details = {
            "service": service,
            "model": model,
            "retry_count": retry_count
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "LLM_SERVICE_ERROR", details)


class InterviewStateError(InterviewAIException):
    """Raised when interview state is invalid or inconsistent."""

    def __init__(
        self,
        message: str,
        session_id: Optional[str] = None,
        current_round: Optional[int] = None,
        expected_state: Optional[str] = None
    ):
        details = {
            "session_id": session_id,
            "current_round": current_round,
            "expected_state": expected_state
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "INTERVIEW_STATE_ERROR", details)


class ScoringError(InterviewAIException):
    """Raised when scoring process fails."""

    def __init__(
        self,
        message: str,
        dimension: Optional[str] = None,
        round_number: Optional[int] = None
    ):
        details = {
            "dimension": dimension,
            "round_number": round_number
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "SCORING_ERROR", details)


class QuestionGenerationError(InterviewAIException):
    """Raised when question generation fails."""

    def __init__(
        self,
        message: str,
        question_type: Optional[str] = None,
        round_number: Optional[int] = None
    ):
        details = {
            "question_type": question_type,
            "round_number": round_number
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "QUESTION_GENERATION_ERROR", details)


class ValidationError(InterviewAIException):
    """Raised when data validation fails."""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        validation_rule: Optional[str] = None
    ):
        details = {
            "field": field,
            "value": str(value) if value is not None else None,
            "validation_rule": validation_rule
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "VALIDATION_ERROR", details)


class CostLimitExceededError(InterviewAIException):
    """Raised when cost limit is exceeded."""

    def __init__(
        self,
        message: str,
        current_cost: Optional[float] = None,
        limit: Optional[float] = None,
        period: Optional[str] = None
    ):
        details = {
            "current_cost": current_cost,
            "limit": limit,
            "period": period
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "COST_LIMIT_EXCEEDED", details)


class ResourceNotFoundError(InterviewAIException):
    """Raised when a requested resource is not found."""

    def __init__(
        self,
        message: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None
    ):
        details = {
            "resource_type": resource_type,
            "resource_id": resource_id
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "RESOURCE_NOT_FOUND", details)


class RateLimitError(InterviewAIException):
    """Raised when rate limits are exceeded."""

    def __init__(
        self,
        message: str,
        limit: Optional[int] = None,
        window: Optional[int] = None,
        retry_after: Optional[int] = None
    ):
        details = {
            "limit": limit,
            "window": window,
            "retry_after": retry_after
        }
        # Remove None values
        details = {k: v for k, v in details.items() if v is not None}
        super().__init__(message, "RATE_LIMIT_ERROR", details)


# Exception hierarchy mapping for error handling
EXCEPTION_HIERARCHY = {
    "configuration": ConfigurationError,
    "resume_parsing": ResumeParsingError,
    "llm_service": LLMServiceError,
    "interview_state": InterviewStateError,
    "scoring": ScoringError,
    "question_generation": QuestionGenerationError,
    "validation": ValidationError,
    "cost_limit": CostLimitExceededError,
    "resource_not_found": ResourceNotFoundError,
    "rate_limit": RateLimitError,
}


def get_exception_by_code(error_code: str) -> type:
    """
    Get exception class by error code.

    Args:
        error_code: Error code string

    Returns:
        Exception class
    """
    return EXCEPTION_HIERARCHY.get(error_code, InterviewAIException)


def create_error_response(
    error_code: str,
    message: str,
    **details
) -> InterviewAIException:
    """
    Create an exception instance from error code.

    Args:
        error_code: Error code
        message: Error message
        **details: Additional error details

    Returns:
        Exception instance
    """
    exception_class = get_exception_by_code(error_code)
    return exception_class(message, error_code=error_code, details=details)