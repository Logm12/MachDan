"""Contract tests for Clock, TrendProvider, SentimentProvider and DeliveryProvider."""

from datetime import datetime

import pytest

from app.core.clock import FixedClock
from app.core.config import AppEnv, Settings
from app.core.errors import ProviderDisabledError, ProviderTimeoutError, ProviderUnavailableError
from app.domain.enums import DataOrigin, IntegrationMode, ProviderStatus, SentimentLabel
from app.domain.models import (
    DeliveryOutcome,
    DeliveryRequest,
    ProviderMeta,
    SentimentRequest,
    SignalRecord,
    TrendQuery,
)
from app.integrations.factory import build_providers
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


def test_simulated_trend_empty_success_is_distinct_from_error(
    fixed_clock: FixedClock,
    base_time: datetime,
) -> None:
    provider = SimulatedTrendProvider(fixed_clock, signals=())
    result = provider.fetch_trends(
        TrendQuery(keywords=("QL80", "QL80", "  ql80  "), scope_id="A", as_of=base_time)
    )
    assert result.signals == ()
    assert result.meta == ProviderMeta(
        data_origin=DataOrigin.SYNTHETIC,
        integration_mode=IntegrationMode.SIMULATED,
        provider_status=ProviderStatus.AVAILABLE,
    )
    assert result.fetched_at == base_time


def test_simulated_trend_returns_deterministic_matching_signals(
    fixed_clock: FixedClock,
    base_time: datetime,
) -> None:
    meta = ProviderMeta(
        data_origin=DataOrigin.SYNTHETIC,
        integration_mode=IntegrationMode.SIMULATED,
        provider_status=ProviderStatus.AVAILABLE,
    )
    signal_a = SignalRecord(
        id="SG-1",
        keyword="QL80",
        observed_at=base_time,
        provider=meta,
        is_trending=True,
    )
    signal_b = SignalRecord(
        id="SG-2",
        keyword="C17",
        observed_at=base_time,
        provider=meta,
        is_trending=False,
    )
    provider = SimulatedTrendProvider(fixed_clock, signals=(signal_a, signal_b))
    result = provider.fetch_trends(TrendQuery(keywords=("ql80",), scope_id="A", as_of=base_time))
    assert result.signals == (signal_a,)


def test_simulated_trend_and_sentiment_timeout(
    fixed_clock: FixedClock,
    base_time: datetime,
) -> None:
    trend = SimulatedTrendProvider(fixed_clock, raise_timeout=True)
    with pytest.raises(ProviderTimeoutError) as trend_exc:
        trend.fetch_trends(TrendQuery(keywords=("QL80",), scope_id="A", as_of=base_time))
    assert trend_exc.value.meta.provider_status is ProviderStatus.DEGRADED
    assert trend_exc.value.meta.integration_mode is IntegrationMode.SIMULATED

    sentiment = SimulatedSentimentProvider(raise_timeout=True)
    with pytest.raises(ProviderTimeoutError) as sent_exc:
        sentiment.analyze(SentimentRequest(text="Mat duong bi lun", request_ref="req-1"))
    assert sent_exc.value.meta.provider_status is ProviderStatus.DEGRADED


def test_simulated_sentiment_missing_confidence_never_fabricates_zero() -> None:
    provider = SimulatedSentimentProvider(default_label=SentimentLabel.NEG, default_confidence=None)
    result = provider.analyze(SentimentRequest(text="Mat duong bi lun", request_ref="req-1"))
    assert result.label is SentimentLabel.NEG
    assert result.confidence is None
    assert result.missing_reason is not None
    assert result.meta.integration_mode is IntegrationMode.SIMULATED


def test_simulated_delivery_unknown_timeout_and_idempotent_reconcile(
    fixed_clock: FixedClock,
) -> None:
    request = DeliveryRequest(
        send_key="snd-001",
        channel="APP",
        target_ref="P01",
        body="Da xu ly xong",
        approved_ref="RES-1",
    )
    timeout_provider = SimulatedDeliveryProvider(fixed_clock, raise_timeout=True)
    receipt = timeout_provider.deliver(request)
    assert receipt.outcome is DeliveryOutcome.UNKNOWN
    assert receipt.reason is not None
    assert receipt.meta.provider_status is ProviderStatus.DEGRADED
    assert timeout_provider.reconcile("snd-001") == receipt

    ok_provider = SimulatedDeliveryProvider(fixed_clock)
    sent_first = ok_provider.deliver(request)
    sent_second = ok_provider.deliver(request)
    assert sent_first.outcome is DeliveryOutcome.SENT
    assert sent_first == sent_second
    assert ok_provider.reconcile("snd-001") == sent_first
    unknown = ok_provider.reconcile("missing-key")
    assert unknown.outcome is DeliveryOutcome.UNKNOWN


def test_disabled_providers_raise_disabled_and_report_meta(
    base_time: datetime,
) -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.TEST,
        vnsocial_mode=IntegrationMode.DISABLED,
        delivery_mode=IntegrationMode.DISABLED,
    )
    bundle = build_providers(settings, FixedClock(base_time))
    assert isinstance(bundle.trend, DisabledTrendProvider)
    assert isinstance(bundle.sentiment, DisabledSentimentProvider)
    assert isinstance(bundle.delivery, DisabledDeliveryProvider)
    assert bundle.trend.meta().integration_mode is IntegrationMode.DISABLED
    assert bundle.trend.meta().provider_status is ProviderStatus.UNAVAILABLE

    with pytest.raises(ProviderDisabledError):
        bundle.trend.fetch_trends(TrendQuery(keywords=("QL80",), scope_id="A", as_of=base_time))
    with pytest.raises(ProviderDisabledError):
        bundle.sentiment.analyze(SentimentRequest(text="sample", request_ref="r1"))
    with pytest.raises(ProviderDisabledError):
        bundle.delivery.deliver(
            DeliveryRequest(
                send_key="k1",
                channel="APP",
                target_ref="P01",
                body="msg",
                approved_ref="res-1",
            )
        )
    with pytest.raises(ProviderDisabledError):
        bundle.delivery.reconcile("k1")


def test_live_unconfigured_never_falls_back_to_simulated(base_time: datetime) -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.TEST,
        vnsocial_mode=IntegrationMode.LIVE,
        delivery_mode=IntegrationMode.LIVE,
    )
    bundle = build_providers(settings, FixedClock(base_time))
    assert isinstance(bundle.trend, UnconfiguredLiveTrendProvider)
    assert isinstance(bundle.sentiment, UnconfiguredLiveSentimentProvider)
    assert isinstance(bundle.delivery, UnconfiguredLiveDeliveryProvider)

    assert bundle.trend.meta() == ProviderMeta(
        data_origin=DataOrigin.AUTHORIZED,
        integration_mode=IntegrationMode.LIVE,
        provider_status=ProviderStatus.UNAVAILABLE,
    )
    with pytest.raises(ProviderUnavailableError) as exc:
        bundle.trend.fetch_trends(TrendQuery(keywords=("QL80",), scope_id="A", as_of=base_time))
    assert exc.value.meta.integration_mode is IntegrationMode.LIVE
    assert exc.value.meta.provider_status is ProviderStatus.UNAVAILABLE

    with pytest.raises(ProviderUnavailableError):
        bundle.sentiment.analyze(SentimentRequest(text="sample", request_ref="r1"))
    with pytest.raises(ProviderUnavailableError):
        bundle.delivery.deliver(
            DeliveryRequest(
                send_key="k1",
                channel="APP",
                target_ref="P01",
                body="msg",
                approved_ref="res-1",
            )
        )
    with pytest.raises(ProviderUnavailableError):
        bundle.delivery.reconcile("k1")
