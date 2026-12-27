"""Tests for structured JSON logging and sensitive data redaction."""

import json
import logging

from app.core.logging import REDACTED_VALUE, JsonFormatter, redact_data, redact_text
from app.core.request_context import reset_request_id, set_request_id


def test_redact_text_masks_bearer_basic_and_dsn_passwords() -> None:
    raw = (
        "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.abc.def "
        "postgresql+psycopg://app:very-secret@db:5432/machdan "
        "Basic dXNlcjpwYXNz"
    )
    cleaned = redact_text(raw)
    assert "eyJhbGciOiJIUzI1NiJ9" not in cleaned
    assert "very-secret" not in cleaned
    assert "dXNlcjpwYXNz" not in cleaned
    assert cleaned.count(REDACTED_VALUE) == 3


def test_redact_data_masks_sensitive_keys_recursively() -> None:
    payload = {
        "method": "POST",
        "raw_text": "Noi dung nguoi dan co SDT 0900000000",
        "nested": {
            "Authorization": "Bearer secret-tok",
            "phone": "0900000000",
            "safe_field": "ok",
        },
    }
    cleaned = redact_data(payload)
    assert cleaned["raw_text"] == REDACTED_VALUE
    assert cleaned["nested"]["Authorization"] == REDACTED_VALUE
    assert cleaned["nested"]["phone"] == REDACTED_VALUE
    assert cleaned["nested"]["safe_field"] == "ok"


def test_json_formatter_includes_request_id_and_redacts_extras() -> None:
    formatter = JsonFormatter()
    token = set_request_id("req-log-123")
    try:
        record = logging.LogRecord(
            name="app.test",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="token leak Bearer abc.def.ghi",
            args=(),
            exc_info=None,
        )
        record.raw_text = "private report"
        record.status_code = 200
        data = json.loads(formatter.format(record))
    finally:
        reset_request_id(token)

    assert data["request_id"] == "req-log-123"
    assert "abc.def.ghi" not in data["message"]
    assert data["fields"]["raw_text"] == REDACTED_VALUE
    assert data["fields"]["status_code"] == 200
