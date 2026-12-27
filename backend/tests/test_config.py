"""Tests for typed Settings validation and environment guards."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from app.core.config import AppEnv, Settings
from app.domain.enums import IntegrationMode


def test_default_modes_do_not_enable_live_or_fake_clock() -> None:
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.app_env is AppEnv.LOCAL
    assert settings.vnsocial_mode is IntegrationMode.SIMULATED
    assert settings.delivery_mode is IntegrationMode.SIMULATED
    assert settings.smartbot_mode is IntegrationMode.DISABLED
    assert settings.smartvoice_mode is IntegrationMode.DISABLED
    assert settings.demo_clock_enabled is False
    assert settings.demo_clock_now is None


@pytest.mark.parametrize("env", [AppEnv.LOCAL, AppEnv.STAGING, AppEnv.PRODUCTION])
def test_rejects_demo_clock_outside_test_or_demo(env: AppEnv) -> None:
    with pytest.raises(ValidationError, match="forbidden"):
        Settings(
            _env_file=None,  # type: ignore[call-arg]
            app_env=env,
            demo_clock_enabled=True,
        )


@pytest.mark.parametrize("env", [AppEnv.LOCAL, AppEnv.STAGING, AppEnv.PRODUCTION])
def test_rejects_demo_clock_now_outside_test_or_demo(env: AppEnv) -> None:
    with pytest.raises(ValidationError, match="forbidden"):
        Settings(
            _env_file=None,  # type: ignore[call-arg]
            app_env=env,
            demo_clock_now=datetime(2026, 12, 20, 8, 0, tzinfo=UTC),
        )


@pytest.mark.parametrize("env", [AppEnv.TEST, AppEnv.DEMO])
def test_allows_demo_clock_in_test_and_demo(env: AppEnv) -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        app_env=env,
        demo_clock_enabled=True,
        demo_clock_now=datetime(2026, 12, 20, 8, 0, tzinfo=UTC),
    )
    assert settings.demo_clock_enabled is True


def test_rejects_naive_demo_clock_now() -> None:
    with pytest.raises(ValidationError, match="timezone"):
        Settings(
            _env_file=None,  # type: ignore[call-arg]
            app_env=AppEnv.TEST,
            demo_clock_now=datetime(2026, 12, 20, 8, 0),
        )


def test_secrets_are_masked_in_repr() -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        database_url="postgresql+psycopg://user:super-secret-pw@localhost/db",
        vnsocial_api_key="tok-secret-123",
        delivery_api_key="deliv-secret-456",
    )
    rendered = repr(settings)
    assert "super-secret-pw" not in rendered
    assert "tok-secret-123" not in rendered
    assert "deliv-secret-456" not in rendered
