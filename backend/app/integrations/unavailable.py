"""Disabled and unconfigured live provider stubs without silent fallback."""

from app.core.errors import ProviderDisabledError, ProviderUnavailableError
from app.domain.enums import DataOrigin, IntegrationMode, ProviderStatus
from app.domain.models import (
    DeliveryReceipt,
    DeliveryRequest,
    ProviderMeta,
    SentimentRequest,
    SentimentResult,
    TrendQuery,
    TrendResult,
)

DISABLED_META = ProviderMeta(
    data_origin=DataOrigin.SYNTHETIC,
    integration_mode=IntegrationMode.DISABLED,
    provider_status=ProviderStatus.UNAVAILABLE,
)

UNAVAILABLE_LIVE_META = ProviderMeta(
    data_origin=DataOrigin.AUTHORIZED,
    integration_mode=IntegrationMode.LIVE,
    provider_status=ProviderStatus.UNAVAILABLE,
)


class DisabledTrendProvider:
    """TrendProvider when integration mode is disabled."""

    def meta(self) -> ProviderMeta:
        return DISABLED_META

    def fetch_trends(self, query: TrendQuery) -> TrendResult:
        _ = query
        raise ProviderDisabledError(
            "Trend provider is disabled by configuration.",
            meta=DISABLED_META,
        )


class DisabledSentimentProvider:
    """SentimentProvider when integration mode is disabled."""

    def meta(self) -> ProviderMeta:
        return DISABLED_META

    def analyze(self, request: SentimentRequest) -> SentimentResult:
        _ = request
        raise ProviderDisabledError(
            "Sentiment provider is disabled by configuration.",
            meta=DISABLED_META,
        )


class DisabledDeliveryProvider:
    """DeliveryProvider when integration mode is disabled."""

    def meta(self) -> ProviderMeta:
        return DISABLED_META

    def deliver(self, request: DeliveryRequest) -> DeliveryReceipt:
        _ = request
        raise ProviderDisabledError(
            "Delivery provider is disabled by configuration.",
            meta=DISABLED_META,
        )

    def reconcile(self, send_key: str) -> DeliveryReceipt:
        _ = send_key
        raise ProviderDisabledError(
            "Delivery provider is disabled by configuration.",
            meta=DISABLED_META,
        )


class UnconfiguredLiveTrendProvider:
    """Live TrendProvider refusing calls until verified VNPT contract is wired."""

    def meta(self) -> ProviderMeta:
        return UNAVAILABLE_LIVE_META

    def fetch_trends(self, query: TrendQuery) -> TrendResult:
        _ = query
        raise ProviderUnavailableError(
            "Live trend provider is not configured with an approved contract.",
            meta=UNAVAILABLE_LIVE_META,
        )


class UnconfiguredLiveSentimentProvider:
    """Live SentimentProvider refusing calls until verified VNPT contract is wired."""

    def meta(self) -> ProviderMeta:
        return UNAVAILABLE_LIVE_META

    def analyze(self, request: SentimentRequest) -> SentimentResult:
        _ = request
        raise ProviderUnavailableError(
            "Live sentiment provider is not configured with an approved contract.",
            meta=UNAVAILABLE_LIVE_META,
        )


class UnconfiguredLiveDeliveryProvider:
    """Live DeliveryProvider refusing calls until verified contract is wired."""

    def meta(self) -> ProviderMeta:
        return UNAVAILABLE_LIVE_META

    def deliver(self, request: DeliveryRequest) -> DeliveryReceipt:
        _ = request
        raise ProviderUnavailableError(
            "Live delivery provider is not configured with an approved contract.",
            meta=UNAVAILABLE_LIVE_META,
        )

    def reconcile(self, send_key: str) -> DeliveryReceipt:
        _ = send_key
        raise ProviderUnavailableError(
            "Live delivery provider is not configured with an approved contract.",
            meta=UNAVAILABLE_LIVE_META,
        )
