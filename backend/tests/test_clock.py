"""Tests for SystemClock, FixedClock and build_clock guards."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from app.core.clock import FixedClock, SystemClock, build_clock
from app.core.config import AppEnv, Settings


def test_system_clock_returns_utc_aware_datetime() -> None:
    now = SystemClock().now()
    assert now.tzinfo is UTC


def test_fixed_clock_converts_offset_and_advances() -> None:
    plus_seven = timezone(timedelta(hours=7))
    clock = FixedClock(datetime(2026, 12, 20, 8, 0, tzinfo=plus_seven))
    assert clock.now() == datetime(2026, 12, 20, 1, 0, tzinfo=UTC)
    assert clock.advance(timedelta(hours=2)) == datetime(2026, 12, 20, 3, 0, tzinfo=UTC)


def test_fixed_clock_rejects_naive_datetime() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        FixedClock(datetime(2026, 12, 20, 8, 0))


def test_build_clock_returns_fixed_clock_only_in_test_or_demo() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.DEMO,
        demo_clock_enabled=True,
        demo_clock_now=datetime(2026, 12, 25, 1, 0, tzinfo=UTC),
    )
    clock = build_clock(settings)
    assert isinstance(clock, FixedClock)
    assert clock.now() == datetime(2026, 12, 25, 1, 0, tzinfo=UTC)


def test_build_clock_returns_system_clock_by_default() -> None:
    settings = Settings(_env_file=None, app_env=AppEnv.PRODUCTION)  # type: ignore[call-arg]
    assert isinstance(build_clock(settings), SystemClock)
