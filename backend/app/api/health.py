"""Internal liveness and readiness endpoints (no vendor dependencies)."""

from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app.api.dependencies import get_app_settings, get_readiness_probe
from app.core.config import Settings
from app.core.errors import ErrorResponse
from app.core.request_context import get_request_id
from app.infrastructure.db import ReadinessProbe

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live")
def live(settings: Annotated[Settings, Depends(get_app_settings)]) -> dict[str, str]:
    """Liveness probe independent of database and external providers."""
    return {
        "status": "alive",
        "service": settings.app_name,
        "request_id": get_request_id(),
    }


@router.get("/ready")
def ready(probe: Annotated[ReadinessProbe, Depends(get_readiness_probe)]) -> JSONResponse:
    """Readiness probe verifying database connectivity and Alembic schema revision."""
    request_id = get_request_id()
    result = probe.check()
    if result.ready:
        return JSONResponse(
            status_code=200,
            content={
                "status": "ready",
                "db": "ok",
                "schema": result.schema_status,
                "expected_revisions": list(result.expected_revisions),
                "current_revisions": list(result.current_revisions),
                "request_id": request_id,
            },
        )
    error = ErrorResponse(
        code=result.code or "SERVICE_UNAVAILABLE",
        message=result.message,
        request_id=request_id,
    ).model_dump(exclude_none=True)
    return JSONResponse(
        status_code=503,
        content={
            **error,
            "status": "not_ready",
            "db": "ok" if result.db_ok else "unavailable",
            "schema": result.schema_status,
            "expected_revisions": list(result.expected_revisions),
            "current_revisions": list(result.current_revisions),
        },
    )
