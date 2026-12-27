"""Typed, immutable domain models for provider boundaries and shared handoffs."""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.domain.enums import (
    DataOrigin,
    IntegrationMode,
    Issue,
    ProviderStatus,
    SentimentLabel,
    State,
)


def _require_tz_aware(value: datetime, field_name: str) -> None:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware")


@dataclass(frozen=True, slots=True)
class ProviderMeta:
    """Source provenance, adapter mode and live availability metadata."""

    data_origin: DataOrigin
    integration_mode: IntegrationMode
    provider_status: ProviderStatus


@dataclass(frozen=True, slots=True)
class SignalRecord:
    """Public trending signal aligned with OpenAPI Signal schema."""

    id: str
    keyword: str
    observed_at: datetime
    provider: ProviderMeta
    is_trending: bool
    stale: bool = False
    matched: bool = False
    mention_count: int | None = None
    province_code: str | None = None

    def __post_init__(self) -> None:
        _require_tz_aware(self.observed_at, "observed_at")
        if self.mention_count is not None and self.mention_count < 0:
            raise ValueError("mention_count must be non-negative")


@dataclass(frozen=True, slots=True)
class TrendQuery:
    """Authorized, deduplicated keyword query for TrendProvider."""

    keywords: tuple[str, ...]
    scope_id: str
    as_of: datetime
    province_code: str | None = None

    def __post_init__(self) -> None:
        _require_tz_aware(self.as_of, "as_of")
        normalized: list[str] = []
        seen: set[str] = set()
        for raw in self.keywords:
            item = raw.strip()
            if not item:
                continue
            key = item.casefold()
            if key not in seen:
                seen.add(key)
                normalized.append(item)
        object.__setattr__(self, "keywords", tuple(normalized))


@dataclass(frozen=True, slots=True)
class TrendResult:
    """Distinguishes an empty successful signal list from provider failure."""

    signals: tuple[SignalRecord, ...]
    meta: ProviderMeta
    fetched_at: datetime

    def __post_init__(self) -> None:
        _require_tz_aware(self.fetched_at, "fetched_at")


@dataclass(frozen=True, slots=True)
class SentimentRequest:
    """De-identified text input authorized for sentiment evaluation."""

    text: str
    request_ref: str
    authorized_for_external: bool = False

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("text must not be empty")
        if not self.request_ref.strip():
            raise ValueError("request_ref must not be empty")


@dataclass(frozen=True, slots=True)
class SentimentResult:
    """Sentiment classification; missing confidence must never be coerced to zero."""

    label: SentimentLabel | None
    confidence: float | None
    meta: ProviderMeta
    missing_reason: str | None = None

    def __post_init__(self) -> None:
        if self.confidence is not None and not (0.0 <= self.confidence <= 1.0):
            raise ValueError("confidence must be between 0.0 and 1.0")
        if self.confidence is None and not self.missing_reason:
            raise ValueError("missing_reason is required when confidence is None")


class DeliveryOutcome(StrEnum):
    """Result of a single delivery attempt."""

    SENT = "SENT"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True, slots=True)
class DeliveryRequest:
    """Immutable outbound delivery instruction for an approved response."""

    send_key: str
    channel: str
    target_ref: str
    body: str
    approved_ref: str

    def __post_init__(self) -> None:
        for field_name in ("send_key", "channel", "target_ref", "body", "approved_ref"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must not be empty")


@dataclass(frozen=True, slots=True)
class DeliveryReceipt:
    """Receipt, deterministic failure or UNKNOWN state requiring reconciliation."""

    send_key: str
    outcome: DeliveryOutcome
    meta: ProviderMeta
    occurred_at: datetime
    receipt_ref: str | None = None
    error_code: str | None = None
    reason: str | None = None

    def __post_init__(self) -> None:
        _require_tz_aware(self.occurred_at, "occurred_at")
        if self.outcome is DeliveryOutcome.SENT and not self.receipt_ref:
            raise ValueError("receipt_ref is required when outcome is SENT")
        if self.outcome is DeliveryOutcome.UNKNOWN and not self.reason:
            raise ValueError("reason is required when outcome is UNKNOWN")


@dataclass(frozen=True, slots=True)
class CandidateInput:
    """Narrow authorization-filtered incident projection shared between Tech 1 and Tech 2.

    Excludes raw_text, personal identifiers and unauthorized cross-commune fields.
    """

    incident_id: str
    version: int
    state: State
    issue: Issue
    owner_scope_id: str
    opened_at: datetime
    closed_at: datetime | None = None
    asset_id: str | None = None
    route_code: str | None = None
    chainage_m: int | None = None
    segment_start_m: int | None = None
    segment_end_m: int | None = None
    latitude: float | None = None
    longitude: float | None = None
    normalized_texts: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.version < 1:
            raise ValueError("version must be >= 1")
        _require_tz_aware(self.opened_at, "opened_at")
        if self.closed_at is not None:
            _require_tz_aware(self.closed_at, "closed_at")
        if self.chainage_m is not None and self.chainage_m < 0:
            raise ValueError("chainage_m must be non-negative")
        if (
            self.segment_start_m is not None
            and self.segment_end_m is not None
            and self.segment_start_m >= self.segment_end_m
        ):
            raise ValueError("segment_start_m must be less than segment_end_m")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must both be set or both be None")
        if self.latitude is not None and not (-90.0 <= self.latitude <= 90.0):
            raise ValueError("latitude must be within [-90, 90]")
        if self.longitude is not None and not (-180.0 <= self.longitude <= 180.0):
            raise ValueError("longitude must be within [-180, 180]")
