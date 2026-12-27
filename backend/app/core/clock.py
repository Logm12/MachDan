"""Clock implementations enforcing UTC timezone awareness and environment guards."""

from datetime import UTC, datetime, timedelta

from app.core.config import FAKE_CLOCK_ALLOWED_ENVS, Settings
from app.domain.ports import Clock


class SystemClock:
    """Production clock returning current UTC time."""

    def now(self) -> datetime:
        return datetime.now(tz=UTC)


class FixedClock:
    """Controllable deterministic clock permitted only in test and demo environments."""

    def __init__(self, initial: datetime) -> None:
        if initial.tzinfo is None or initial.utcoffset() is None:
            raise ValueError("FixedClock initial datetime must be timezone-aware")
        self._current: datetime = initial.astimezone(UTC)

    def now(self) -> datetime:
        return self._current

    def set(self, value: datetime) -> None:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("FixedClock value must be timezone-aware")
        self._current = value.astimezone(UTC)

    def advance(self, delta: timedelta) -> datetime:
        self._current = self._current + delta
        return self._current


def build_clock(settings: Settings) -> Clock:
    """Build runtime Clock, rejecting fake time outside test/demo environments."""
    if settings.demo_clock_enabled or settings.demo_clock_now is not None:
        if settings.app_env not in FAKE_CLOCK_ALLOWED_ENVS:
            raise ValueError(f"Fake/demo clock is forbidden when APP_ENV={settings.app_env.value}")
        initial = settings.demo_clock_now or datetime(2026, 12, 20, 1, 0, 0, tzinfo=UTC)
        return FixedClock(initial)
    return SystemClock()
