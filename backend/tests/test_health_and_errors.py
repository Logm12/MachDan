"""Tests for health probes, request IDs, cache headers and typed error responses."""

from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.errors import StaleVersionError
from app.infrastructure.db import ReadinessResult
from app.integrations.factory import ProviderBundle
from app.integrations.unavailable import (
    UnconfiguredLiveDeliveryProvider,
    UnconfiguredLiveSentimentProvider,
    UnconfiguredLiveTrendProvider,
)
from app.main import create_app
from tests.conftest import StubReadinessProbe


def test_liveness_is_independent_of_db_and_vendors(test_settings: Settings) -> None:
    probe = StubReadinessProbe(
        ReadinessResult(
            ready=False,
            db_ok=False,
            schema_status="unknown",
            code="DB_UNAVAILABLE",
            message="Database connection is unavailable.",
        )
    )
    app = create_app(
        test_settings,
        readiness_probe=probe,
        providers=ProviderBundle(
            trend=UnconfiguredLiveTrendProvider(),
            sentiment=UnconfiguredLiveSentimentProvider(),
            delivery=UnconfiguredLiveDeliveryProvider(),
        ),
    )
    client = TestClient(app)
    res = client.get("/health/live", headers={"X-Request-ID": "req-live-1"})
    assert res.status_code == 200
    assert res.headers["X-Request-ID"] == "req-live-1"
    assert res.headers["Cache-Control"] == "no-store"
    assert res.json() == {
        "status": "alive",
        "service": test_settings.app_name,
        "request_id": "req-live-1",
    }


def test_readiness_returns_200_when_db_and_revision_match_without_vendor(
    test_settings: Settings,
) -> None:
    probe = StubReadinessProbe(
        ReadinessResult(
            ready=True,
            db_ok=True,
            schema_status="ok",
            expected_revisions=("0001_init",),
            current_revisions=("0001_init",),
        )
    )
    app = create_app(
        test_settings,
        readiness_probe=probe,
        providers=ProviderBundle(
            trend=UnconfiguredLiveTrendProvider(),
            sentiment=UnconfiguredLiveSentimentProvider(),
            delivery=UnconfiguredLiveDeliveryProvider(),
        ),
    )
    client = TestClient(app)
    res = client.get("/health/ready")
    assert res.status_code == 200
    assert res.headers["Cache-Control"] == "no-store"
    assert res.headers["X-Request-ID"]
    body = res.json()
    assert body["status"] == "ready"
    assert body["db"] == "ok"
    assert body["schema"] == "ok"
    assert body["current_revisions"] == ["0001_init"]


def test_readiness_returns_503_on_revision_mismatch(test_settings: Settings) -> None:
    probe = StubReadinessProbe(
        ReadinessResult(
            ready=False,
            db_ok=True,
            schema_status="mismatch",
            code="SCHEMA_REVISION_MISMATCH",
            message="Database schema revision does not match the expected Alembic head.",
            expected_revisions=("0002_next",),
            current_revisions=("0001_init",),
        )
    )
    app = create_app(test_settings, readiness_probe=probe)
    client = TestClient(app)
    res = client.get("/health/ready")
    assert res.status_code == 503
    body = res.json()
    assert body["code"] == "SCHEMA_REVISION_MISMATCH"
    assert body["request_id"] == res.headers["X-Request-ID"]
    assert body["db"] == "ok"


def test_unimplemented_business_routes_return_404_error_shape(test_settings: Settings) -> None:
    probe = StubReadinessProbe(ReadinessResult(ready=True, db_ok=True, schema_status="ok"))
    app = create_app(test_settings, readiness_probe=probe)
    client = TestClient(app)
    res = client.get("/api/v1/tickets")
    assert res.status_code == 404
    body = res.json()
    assert body["code"] == "NOT_FOUND"
    assert body["request_id"] == res.headers["X-Request-ID"]


def test_invalid_request_id_header_is_replaced(test_settings: Settings) -> None:
    probe = StubReadinessProbe(ReadinessResult(ready=True, db_ok=True, schema_status="ok"))
    app = create_app(test_settings, readiness_probe=probe)
    client = TestClient(app)
    res = client.get("/health/live", headers={"X-Request-ID": "bad id with spaces"})
    assert res.status_code == 200
    assert res.headers["X-Request-ID"] != "bad id with spaces"


def test_typed_app_error_and_unexpected_error_handlers(test_settings: Settings) -> None:
    probe = StubReadinessProbe(ReadinessResult(ready=True, db_ok=True, schema_status="ok"))
    app = create_app(test_settings, readiness_probe=probe)

    @app.get("/_test/stale")
    def _stale() -> None:
        raise StaleVersionError("Record changed.", current_version=3)

    @app.get("/_test/boom")
    def _boom() -> None:
        raise RuntimeError("SELECT * FROM secret_table WHERE password='abc'")

    client = TestClient(app, raise_server_exceptions=False)
    stale_res = client.get("/_test/stale", headers={"X-Request-ID": "req-stale"})
    assert stale_res.status_code == 409
    assert stale_res.json() == {
        "code": "STALE_VERSION",
        "message": "Record changed.",
        "request_id": "req-stale",
        "current_version": 3,
    }

    boom_res = client.get("/_test/boom", headers={"X-Request-ID": "req-boom"})
    assert boom_res.status_code == 500
    assert boom_res.json() == {
        "code": "INTERNAL_ERROR",
        "message": "An unexpected internal error occurred.",
        "request_id": "req-boom",
    }
    assert "secret_table" not in boom_res.text
    assert "password" not in boom_res.text
