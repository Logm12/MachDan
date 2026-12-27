"""Minimal deterministic simulated providers for local development and tests."""

from app.core.errors import ProviderTimeoutError
from app.domain.enums import DataOrigin, IntegrationMode, ProviderStatus, SentimentLabel
from app.domain.models import (
    DeliveryOutcome,
    DeliveryReceipt,
    DeliveryRequest,
    ProviderMeta,
    SentimentRequest,
    SentimentResult,
    SignalRecord,
    TrendQuery,
    TrendResult,
)
from app.domain.ports import Clock

SIMULATED_META = ProviderMeta(
    data_origin=DataOrigin.SYNTHETIC,
    integration_mode=IntegrationMode.SIMULATED,
    provider_status=ProviderStatus.AVAILABLE,
)


class SimulatedTrendProvider:
    """Deterministic simulated TrendProvider with no network access."""

    def __init__(
        self,
        clock: Clock,
        *,
        signals: tuple[SignalRecord, ...] = (),
        raise_timeout: bool = False,
    ) -> None:
        self._clock = clock
        self._signals = signals
        self._raise_timeout = raise_timeout

    def meta(self) -> ProviderMeta:
        return SIMULATED_META

    def fetch_trends(self, query: TrendQuery) -> TrendResult:
        if self._raise_timeout:
            raise ProviderTimeoutError(
                "Simulated trend provider timed out.",
                meta=ProviderMeta(
                    data_origin=DataOrigin.SYNTHETIC,
                    integration_mode=IntegrationMode.SIMULATED,
                    provider_status=ProviderStatus.DEGRADED,
                ),
            )
        wanted = {keyword.casefold() for keyword in query.keywords}
        matched = tuple(signal for signal in self._signals if signal.keyword.casefold() in wanted)
        return TrendResult(
            signals=matched,
            meta=SIMULATED_META,
            fetched_at=self._clock.now(),
        )


class SimulatedSentimentProvider:
    """Deterministic simulated SentimentProvider; never fabricates confidence scores."""

    def __init__(
        self,
        *,
        default_label: SentimentLabel | None = None,
        default_confidence: float | None = None,
        missing_reason: str = "Simulated provider does not supply calibrated confidence.",
        raise_timeout: bool = False,
    ) -> None:
        self._default_label = default_label
        self._default_confidence = default_confidence
        self._missing_reason = missing_reason
        self._raise_timeout = raise_timeout

    def meta(self) -> ProviderMeta:
        return SIMULATED_META

    def analyze(self, request: SentimentRequest) -> SentimentResult:
        _ = request
        if self._raise_timeout:
            raise ProviderTimeoutError(
                "Simulated sentiment provider timed out.",
                meta=ProviderMeta(
                    data_origin=DataOrigin.SYNTHETIC,
                    integration_mode=IntegrationMode.SIMULATED,
                    provider_status=ProviderStatus.DEGRADED,
                ),
            )
        return SentimentResult(
            label=self._default_label,
            confidence=self._default_confidence,
            meta=SIMULATED_META,
            missing_reason=self._missing_reason if self._default_confidence is None else None,
        )


class SimulatedDeliveryProvider:
    """Deterministic idempotent simulated DeliveryProvider supporting reconciliation."""

    def __init__(
        self,
        clock: Clock,
        *,
        default_outcome: DeliveryOutcome = DeliveryOutcome.SENT,
        raise_timeout: bool = False,
    ) -> None:
        self._clock = clock
        self._default_outcome = default_outcome
        self._raise_timeout = raise_timeout
        self._receipts: dict[str, DeliveryReceipt] = {}

    def meta(self) -> ProviderMeta:
        return SIMULATED_META

    def deliver(self, request: DeliveryRequest) -> DeliveryReceipt:
        existing = self._receipts.get(request.send_key)
        if existing is not None:
            return existing
        if self._raise_timeout:
            receipt = DeliveryReceipt(
                send_key=request.send_key,
                outcome=DeliveryOutcome.UNKNOWN,
                meta=ProviderMeta(
                    data_origin=DataOrigin.SYNTHETIC,
                    integration_mode=IntegrationMode.SIMULATED,
                    provider_status=ProviderStatus.DEGRADED,
                ),
                occurred_at=self._clock.now(),
                reason="Simulated delivery timed out before confirmation; reconcile required.",
            )
            self._receipts[request.send_key] = receipt
            return receipt

        now = self._clock.now()
        if self._default_outcome is DeliveryOutcome.SENT:
            receipt = DeliveryReceipt(
                send_key=request.send_key,
                outcome=DeliveryOutcome.SENT,
                meta=SIMULATED_META,
                occurred_at=now,
                receipt_ref=f"DEMO-RCPT-{request.send_key}",
            )
        elif self._default_outcome is DeliveryOutcome.FAILED:
            receipt = DeliveryReceipt(
                send_key=request.send_key,
                outcome=DeliveryOutcome.FAILED,
                meta=SIMULATED_META,
                occurred_at=now,
                error_code="SIMULATED_FAILURE",
                reason="Simulated deterministic delivery failure.",
            )
        else:
            receipt = DeliveryReceipt(
                send_key=request.send_key,
                outcome=DeliveryOutcome.UNKNOWN,
                meta=SIMULATED_META,
                occurred_at=now,
                reason="Simulated unknown delivery status; reconciliation required.",
            )
        self._receipts[request.send_key] = receipt
        return receipt

    def reconcile(self, send_key: str) -> DeliveryReceipt:
        existing = self._receipts.get(send_key)
        if existing is not None:
            return existing
        return DeliveryReceipt(
            send_key=send_key,
            outcome=DeliveryOutcome.UNKNOWN,
            meta=SIMULATED_META,
            occurred_at=self._clock.now(),
            reason="No simulated delivery record found for send_key.",
        )
