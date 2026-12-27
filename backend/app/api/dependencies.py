"""FastAPI dependency injection helpers reading from app state container."""

from dataclasses import dataclass

from fastapi import Request

from app.core.config import Settings
from app.domain.ports import Clock, DeliveryProvider, SentimentProvider, TrendProvider
from app.infrastructure.db import ReadinessProbe
from app.integrations.factory import ProviderBundle


@dataclass(frozen=True, slots=True)
class AppContainer:
    """Explicit dependency container assembled at application startup."""

    settings: Settings
    clock: Clock
    providers: ProviderBundle
    readiness_probe: ReadinessProbe


def get_container(request: Request) -> AppContainer:
    container: AppContainer = request.app.state.container
    return container


def get_app_settings(request: Request) -> Settings:
    return get_container(request).settings


def get_clock(request: Request) -> Clock:
    return get_container(request).clock


def get_trend_provider(request: Request) -> TrendProvider:
    return get_container(request).providers.trend


def get_sentiment_provider(request: Request) -> SentimentProvider:
    return get_container(request).providers.sentiment


def get_delivery_provider(request: Request) -> DeliveryProvider:
    return get_container(request).providers.delivery


def get_readiness_probe(request: Request) -> ReadinessProbe:
    return get_container(request).readiness_probe
