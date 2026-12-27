"""Typed application and provider errors plus OpenAPI Error DTO."""

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models import ProviderMeta


class ErrorResponse(BaseModel):
    """HTTP error payload matching docs/openapi.yaml components.schemas.Error."""

    model_config = ConfigDict(extra="forbid")

    code: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=5000)
    request_id: str = Field(min_length=1, max_length=200)
    current_version: int | None = Field(default=None, ge=1)


class AppError(Exception):
    """Base typed error mapped deterministically to HTTP status codes."""

    status_code: int = 500
    code: str = "INTERNAL_ERROR"

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        current_version: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        self.current_version = current_version


class UnauthorizedError(AppError):
    status_code = 401
    code = "UNAUTHORIZED"


class ForbiddenError(AppError):
    status_code = 403
    code = "FORBIDDEN"


class NotFoundError(AppError):
    status_code = 404
    code = "NOT_FOUND"


class ConflictError(AppError):
    status_code = 409
    code = "CONFLICT"


class StaleVersionError(ConflictError):
    code = "STALE_VERSION"


class CommandConflictError(ConflictError):
    code = "COMMAND_CONFLICT"


class InvalidStateError(ConflictError):
    code = "INVALID_STATE"


class ValidationAppError(AppError):
    status_code = 422
    code = "VALIDATION_ERROR"


class ServiceUnavailableError(AppError):
    status_code = 503
    code = "SERVICE_UNAVAILABLE"


class ProviderError(AppError):
    """Base error raised by TrendProvider, SentimentProvider or DeliveryProvider."""

    status_code = 503
    code = "PROVIDER_ERROR"

    def __init__(
        self,
        message: str,
        *,
        meta: ProviderMeta,
        code: str | None = None,
    ) -> None:
        super().__init__(message, code=code)
        self.meta = meta


class ProviderUnavailableError(ProviderError):
    code = "PROVIDER_UNAVAILABLE"


class ProviderDisabledError(ProviderError):
    code = "PROVIDER_DISABLED"


class ProviderTimeoutError(ProviderError):
    code = "PROVIDER_TIMEOUT"
