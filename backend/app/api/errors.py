"""Consistent JSON error handlers adhering to docs/openapi.yaml Error schema."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.errors import AppError, ErrorResponse
from app.core.request_context import get_request_id

logger = logging.getLogger("app.errors")


def _resolve_error_request_id(request: Request) -> str:
    state_id = getattr(request.state, "request_id", None)
    if isinstance(state_id, str) and state_id:
        return state_id
    return get_request_id()


def _json_error(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    current_version: int | None = None,
) -> JSONResponse:
    request_id = _resolve_error_request_id(request)
    body = ErrorResponse(
        code=code,
        message=message,
        request_id=request_id,
        current_version=current_version,
    ).model_dump(exclude_none=True)
    return JSONResponse(
        status_code=status_code,
        content=body,
        headers={
            "X-Request-ID": request_id,
            "Cache-Control": "no-store",
        },
    )


def _http_status_code_name(status_code: int) -> str:
    mapping = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        429: "RATE_LIMITED",
        503: "SERVICE_UNAVAILABLE",
    }
    return mapping.get(status_code, f"HTTP_{status_code}")


def register_exception_handlers(app: FastAPI) -> None:
    """Attach typed, non-leaking exception handlers to the FastAPI instance."""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return _json_error(
            request,
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
            current_version=exc.current_version,
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        field_names = sorted(
            {
                ".".join(str(part) for part in err.get("loc", ()))
                for err in exc.errors()
                if err.get("loc")
            }
        )
        detail = (
            f"Invalid request payload fields: {', '.join(field_names)}."
            if field_names
            else "Invalid request payload."
        )
        return _json_error(
            request,
            status_code=422,
            code="VALIDATION_ERROR",
            message=detail,
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(
        request: Request,
        exc: StarletteHTTPException,
    ) -> JSONResponse:
        message = str(exc.detail) if exc.detail else "Request could not be completed."
        return _json_error(
            request,
            status_code=exc.status_code,
            code=_http_status_code_name(exc.status_code),
            message=message,
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_exception", extra={"error_type": type(exc).__name__})
        return _json_error(
            request,
            status_code=500,
            code="INTERNAL_ERROR",
            message="An unexpected internal error occurred.",
        )
