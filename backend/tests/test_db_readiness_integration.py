"""Integration tests requiring a live PostgreSQL/PostGIS instance."""

import os

import pytest
from sqlalchemy import create_engine, text

from app.infrastructure.db import DatabaseReadinessProbe


@pytest.mark.integration
def test_database_readiness_probe_against_live_postgres() -> None:
    database_url = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL")
    if not database_url:
        pytest.skip("TEST_DATABASE_URL / DATABASE_URL not set for integration test")
    engine = create_engine(database_url, pool_pre_ping=True, future=True)
    try:
        with engine.connect() as conn:
            postgis_version = conn.execute(text("SELECT PostGIS_Version()")).scalar()
            assert isinstance(postgis_version, str) and postgis_version
        probe = DatabaseReadinessProbe(engine)
        result = probe.check()
        assert result.db_ok is True
    finally:
        engine.dispose()
