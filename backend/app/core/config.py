"""Typed application settings with strict environment and clock guards."""

from datetime import datetime
from enum import StrEnum
from functools import lru_cache

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.domain.enums import IntegrationMode


class AppEnv(StrEnum):
    LOCAL = "local"
    TEST = "test"
    DEMO = "demo"
    STAGING = "staging"
    PRODUCTION = "production"


FAKE_CLOCK_ALLOWED_ENVS: frozenset[AppEnv] = frozenset({AppEnv.TEST, AppEnv.DEMO})


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_env: AppEnv = AppEnv.LOCAL
    app_name: str = "mach-dan-api"
    log_level: str = "INFO"

    database_url: SecretStr = Field(
        default=SecretStr(
            "postgresql+psycopg://machdan:change-me-local-only@localhost:5432/machdan"
        )
    )
    expected_db_revision: str | None = None

    auth_issuer: str = "https://issuer.local.invalid"
    auth_audience: str = "mach-dan-api"

    vnsocial_mode: IntegrationMode = IntegrationMode.SIMULATED
    delivery_mode: IntegrationMode = IntegrationMode.SIMULATED
    smartbot_mode: IntegrationMode = IntegrationMode.DISABLED
    smartvoice_mode: IntegrationMode = IntegrationMode.DISABLED

    vnsocial_api_key: SecretStr | None = None
    delivery_api_key: SecretStr | None = None
    vnsocial_timeout_seconds: float = Field(default=5.0, gt=0.0, le=60.0)
    delivery_timeout_seconds: float = Field(default=5.0, gt=0.0, le=60.0)

    demo_clock_enabled: bool = False
    demo_clock_now: datetime | None = None

    @field_validator("log_level")
    @classmethod
    def _normalize_log_level(cls, value: str) -> str:
        normalized = value.strip().upper()
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if normalized not in allowed:
            raise ValueError(f"log_level must be one of {sorted(allowed)}")
        return normalized

    @field_validator("expected_db_revision", mode="before")
    @classmethod
    def _empty_str_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("demo_clock_now", mode="before")
    @classmethod
    def _empty_clock_to_none(cls, value: object) -> object:
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @model_validator(mode="after")
    def _validate_demo_clock(self) -> "Settings":
        if self.demo_clock_now is not None and (
            self.demo_clock_now.tzinfo is None or self.demo_clock_now.utcoffset() is None
        ):
            raise ValueError("DEMO_CLOCK_NOW must include timezone information")
        if (
            self.demo_clock_enabled or self.demo_clock_now is not None
        ) and self.app_env not in FAKE_CLOCK_ALLOWED_ENVS:
            raise ValueError(
                f"Fake/demo clock is forbidden when APP_ENV={self.app_env.value}; "
                "allowed environments: test, demo"
            )
        return self

    @property
    def is_vnsocial_live_configured(self) -> bool:
        """No vendor endpoint/SDK contract is approved yet, so live requires explicit wiring."""
        return False

    @property
    def is_delivery_live_configured(self) -> bool:
        """No vendor endpoint/SDK contract is approved yet, so live requires explicit wiring."""
        return False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached runtime settings for default entrypoint."""
    return Settings()
