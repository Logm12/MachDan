"""SQLAlchemy 2 database configuration and schema-revision readiness probe."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import Settings

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Base(DeclarativeBase):
    """Shared SQLAlchemy declarative base for future milestone models."""


@dataclass(frozen=True, slots=True)
class ReadinessResult:
    """Outcome of database connectivity and Alembic revision checks."""

    ready: bool
    db_ok: bool
    schema_status: str
    code: str | None = None
    message: str = "Service is ready."
    expected_revisions: tuple[str, ...] = ()
    current_revisions: tuple[str, ...] = ()


class ReadinessProbe(Protocol):
    """Port checking runtime readiness without vendor dependencies."""

    def check(self) -> ReadinessResult: ...


def build_engine(settings: Settings) -> Engine:
    """Create a lazy SQLAlchemy engine (does not connect until first use)."""
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_pre_ping=True,
        future=True,
    )


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Create a non-autocommitting SQLAlchemy session factory."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_expected_alembic_heads(
    *,
    configured_revision: str | None = None,
    alembic_ini_path: Path | None = None,
) -> tuple[str, ...]:
    """Resolve expected Alembic revision head(s) from settings or migrations directory."""
    if configured_revision is not None:
        return (configured_revision,)
    ini_path = alembic_ini_path or (BACKEND_ROOT / "alembic.ini")
    if not ini_path.exists():
        return ()
    config = Config(str(ini_path))
    config.set_main_option("script_location", str(BACKEND_ROOT / "migrations"))
    script = ScriptDirectory.from_config(config)
    return tuple(sorted(script.get_heads()))


class DatabaseReadinessProbe:
    """Checks PostgreSQL reachability and Alembic schema revision match."""

    def __init__(
        self,
        engine: Engine,
        *,
        expected_revision: str | None = None,
        alembic_ini_path: Path | None = None,
    ) -> None:
        self._engine = engine
        self._expected_revision = expected_revision
        self._alembic_ini_path = alembic_ini_path

    def check(self) -> ReadinessResult:
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                has_alembic = bool(
                    conn.execute(
                        text("SELECT to_regclass('public.alembic_version') IS NOT NULL")
                    ).scalar()
                )
                if has_alembic:
                    rows = conn.execute(text("SELECT version_num FROM alembic_version")).fetchall()
                    current = tuple(sorted(str(row[0]) for row in rows))
                else:
                    current = ()
        except SQLAlchemyError:
            return ReadinessResult(
                ready=False,
                db_ok=False,
                schema_status="unknown",
                code="DB_UNAVAILABLE",
                message="Database connection is unavailable.",
            )

        expected = get_expected_alembic_heads(
            configured_revision=self._expected_revision,
            alembic_ini_path=self._alembic_ini_path,
        )
        if not expected:
            return ReadinessResult(
                ready=False,
                db_ok=True,
                schema_status="no_revisions_defined",
                code="SCHEMA_REVISION_MISSING",
                message="Database is reachable, but no Alembic migration revision is defined yet.",
                expected_revisions=(),
                current_revisions=current,
            )
        if current != expected:
            return ReadinessResult(
                ready=False,
                db_ok=True,
                schema_status="mismatch",
                code="SCHEMA_REVISION_MISMATCH",
                message="Database schema revision does not match the expected Alembic head.",
                expected_revisions=expected,
                current_revisions=current,
            )
        return ReadinessResult(
            ready=True,
            db_ok=True,
            schema_status="ok",
            expected_revisions=expected,
            current_revisions=current,
        )
