"""Small, segregated domain ports following ISP and DIP."""

from datetime import datetime
from typing import Protocol

from app.domain.models import (
    DeliveryReceipt,
    DeliveryRequest,
    ProviderMeta,
    SentimentRequest,
    SentimentResult,
    TrendQuery,
    TrendResult,
)


class Clock(Protocol):
    """Source of timezone-aware UTC timestamps."""

    def now(self) -> datetime: ...


class TrendProvider(Protocol):
    """Port for reading public trending signals."""

    def meta(self) -> ProviderMeta: ...

    def fetch_trends(self, query: TrendQuery) -> TrendResult: ...


class SentimentProvider(Protocol):
    """Port for evaluating sentiment of de-identified authorized text."""

    def meta(self) -> ProviderMeta: ...

    def analyze(self, request: SentimentRequest) -> SentimentResult: ...


class DeliveryProvider(Protocol):
    """Port for delivering approved outbound notifications and reconciling outcomes."""

    def meta(self) -> ProviderMeta: ...

    def deliver(self, request: DeliveryRequest) -> DeliveryReceipt: ...

    def reconcile(self, send_key: str) -> DeliveryReceipt: ...
