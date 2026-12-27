"""Composition-root factory for provider ports; never falls back live to simulated."""

from dataclasses import dataclass

from app.core.config import Settings
from app.domain.enums import IntegrationMode
from app.domain.ports import Clock, DeliveryProvider, SentimentProvider, TrendProvider
from app.integrations.simulated import (
    SimulatedDeliveryProvider,
    SimulatedSentimentProvider,
    SimulatedTrendProvider,
)
from app.integrations.unavailable import (
    DisabledDeliveryProvider,
    DisabledSentimentProvider,
    DisabledTrendProvider,
    UnconfiguredLiveDeliveryProvider,
    UnconfiguredLiveSentimentProvider,
    UnconfiguredLiveTrendProvider,
)


@dataclass(frozen=True, slots=True)
class ProviderBundle:
    """Injected provider instances owned by the application composition root."""

    trend: TrendProvider
    sentiment: SentimentProvider
    delivery: DeliveryProvider


def _build_trend_provider(settings: Settings, clock: Clock) -> TrendProvider:
    if settings.vnsocial_mode is IntegrationMode.DISABLED:
        return DisabledTrendProvider()
    if settings.vnsocial_mode is IntegrationMode.LIVE:
        return UnconfiguredLiveTrendProvider()
    return SimulatedTrendProvider(clock)


def _build_sentiment_provider(settings: Settings) -> SentimentProvider:
    if settings.vnsocial_mode is IntegrationMode.DISABLED:
        return DisabledSentimentProvider()
    if settings.vnsocial_mode is IntegrationMode.LIVE:
        return UnconfiguredLiveSentimentProvider()
    return SimulatedSentimentProvider()


def _build_delivery_provider(settings: Settings, clock: Clock) -> DeliveryProvider:
    if settings.delivery_mode is IntegrationMode.DISABLED:
        return DisabledDeliveryProvider()
    if settings.delivery_mode is IntegrationMode.LIVE:
        return UnconfiguredLiveDeliveryProvider()
    return SimulatedDeliveryProvider(clock)


def build_providers(settings: Settings, clock: Clock) -> ProviderBundle:
    """Assemble provider ports from explicit configuration."""
    return ProviderBundle(
        trend=_build_trend_provider(settings, clock),
        sentiment=_build_sentiment_provider(settings),
        delivery=_build_delivery_provider(settings, clock),
    )
