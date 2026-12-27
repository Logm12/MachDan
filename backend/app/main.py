"""FastAPI application factory (composition root for shared backend foundation)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.dependencies import AppContainer
from app.api.errors import register_exception_handlers
from app.api.health import router as health_router
from app.api.middleware import RequestContextMiddleware
from app.core.clock import build_clock
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.domain.ports import Clock
from app.infrastructure.db import DatabaseReadinessProbe, ReadinessProbe, build_engine
from app.integrations.factory import ProviderBundle, build_providers


def create_app(
    settings: Settings | None = None,
    *,
    clock: Clock | None = None,
    providers: ProviderBundle | None = None,
    readiness_probe: ReadinessProbe | None = None,
) -> FastAPI:
    """Build and wire the FastAPI application without connecting to DB or vendors on import."""
    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.log_level)

    resolved_clock = clock or build_clock(resolved_settings)
    resolved_providers = providers or build_providers(resolved_settings, resolved_clock)

    engine = None
    if readiness_probe is None:
        engine = build_engine(resolved_settings)
        resolved_probe: ReadinessProbe = DatabaseReadinessProbe(
            engine,
            expected_revision=resolved_settings.expected_db_revision,
        )
    else:
        resolved_probe = readiness_probe

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        _ = app
        try:
            yield
        finally:
            if engine is not None:
                engine.dispose()

    app = FastAPI(
        title="Mạch Dân • Backend Foundation",
        version="0.2.0",
        description=(
            "Shared backend foundation (T2-01..T2-04). "
            "Business endpoints under /api/v1 are intentionally not implemented yet."
        ),
        lifespan=lifespan,
    )
    app.state.container = AppContainer(
        settings=resolved_settings,
        clock=resolved_clock,
        providers=resolved_providers,
        readiness_probe=resolved_probe,
    )
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)
    app.include_router(health_router)
    return app


app = create_app()
