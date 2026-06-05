"""
Custom exceptions and global handlers.

Modules raise domain-specific exceptions; api/main.py registers handlers
that convert them into clean JSON responses.
"""

from fastapi import Request, status
from fastapi.responses import JSONResponse

from core.logging import get_logger

logger = get_logger(__name__)


class KyzenError(Exception):
    """Base for all application errors. Carries an HTTP status code."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    error_code: str = "internal_error"

    def __init__(self, message: str, *, error_code: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        if error_code:
            self.error_code = error_code


class NotFoundError(KyzenError):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "not_found"


class ValidationError(KyzenError):
    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "validation_error"


class UnauthorizedError(KyzenError):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "unauthorized"


class ForbiddenError(KyzenError):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "forbidden"


class ConflictError(KyzenError):
    status_code = status.HTTP_409_CONFLICT
    error_code = "conflict"


class TenantRequiredError(KyzenError):
    """Raised when a request is missing tenant context."""

    status_code = status.HTTP_400_BAD_REQUEST
    error_code = "tenant_required"


async def kyzen_exception_handler(request: Request, exc: KyzenError) -> JSONResponse:
    logger.warning(
        "request_failed",
        path=str(request.url.path),
        error_code=exc.error_code,
        message=exc.message,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.error_code, "message": exc.message}},
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("unhandled_exception", path=str(request.url.path))
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "internal_error", "message": "An unexpected error occurred"}},
    )
