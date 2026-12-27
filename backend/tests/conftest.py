"""Shared pytest fixtures for backend foundation tests."""

from datetime import UTC, datetime

import pytest

from app.core.clock import FixedClock
from app.core.config import AppEnv, Settings
from app.infrastructure.db import ReadinessResult


class StubReadinessProbe:
    """In-memory readiness probe double for testing /health/ready without PostgreSQL."""

    def __init__(self, result: ReadinessResult) -> None:
        self._result = result

    def check(self) -> ReadinessResult:
        return self._result


@pytest.fixture
def base_time() -> datetime:
    return datetime(2026, 12, 20, 1, 0, 0, tzinfo=UTC)


@pytest.fixture
def fixed_clock(base_time: datetime) -> FixedClock:
    return FixedClock(base_time)


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=AppEnv.TEST,
        log_level="INFO",
    )
