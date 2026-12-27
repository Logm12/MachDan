"""Redacted structured JSON logging."""

import json
import logging
import re
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from app.core.request_context import get_request_id

REDACTED_VALUE = "[REDACTED]"

SENSITIVE_KEYS: frozenset[str] = frozenset(
    {
        "authorization",
        "cookie",
        "set-cookie",
        "password",
        "secret",
        "token",
        "access_token",
        "refresh_token",
        "api_key",
        "x-api-key",
        "database_url",
        "raw_text",
        "content",
        "body",
        "note",
        "phone",
        "email",
        "cccd",
        "id_number",
    }
)

_BEARER_PATTERN = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]+")
_DSN_PASSWORD_PATTERN = re.compile(r"(?i)(://[^:/\s]+:)([^@/\s]+)(@)")
_BASIC_PATTERN = re.compile(r"(?i)\bbasic\s+[A-Za-z0-9+/=]+")


def redact_text(value: str) -> str:
    """Mask tokens and DSN passwords in free-form log strings."""
    sanitized = _BEARER_PATTERN.sub(f"Bearer {REDACTED_VALUE}", value)
    sanitized = _BASIC_PATTERN.sub(f"Basic {REDACTED_VALUE}", sanitized)
    return _DSN_PASSWORD_PATTERN.sub(rf"\1{REDACTED_VALUE}\3", sanitized)


def redact_data(value: Any) -> Any:
    """Recursively redact sensitive mapping keys and string patterns."""
    if isinstance(value, Mapping):
        result: dict[str, Any] = {}
        for raw_key, item in value.items():
            key = str(raw_key)
            if key.casefold() in SENSITIVE_KEYS:
                result[key] = REDACTED_VALUE
            else:
                result[key] = redact_data(item)
        return result
    if isinstance(value, list | tuple):
        return [redact_data(item) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    return value


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON with request_id and redaction."""

    _RESERVED_ATTRS: frozenset[str] = frozenset(
        {
            "name",
            "msg",
            "args",
            "levelname",
            "levelno",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "stack_info",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            "message",
            "asctime",
        }
    )

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": get_request_id(),
            "message": redact_text(record.getMessage()),
        }
        extras = {
            key: value
            for key, value in record.__dict__.items()
            if key not in self._RESERVED_ATTRS and not key.startswith("_")
        }
        if extras:
            payload["fields"] = redact_data(extras)
        if record.exc_info:
            payload["exception"] = redact_text(self.formatException(record.exc_info))
        return json.dumps(payload, ensure_ascii=False, default=str)


def configure_logging(level: str = "INFO") -> None:
    """Configure root logger with redacted JSON output."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
