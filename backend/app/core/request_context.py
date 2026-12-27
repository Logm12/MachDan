"""Context-local request ID management."""

from contextvars import ContextVar, Token

_request_id_var: ContextVar[str] = ContextVar("request_id", default="system")


def get_request_id() -> str:
    """Return the active request ID or 'system' outside HTTP requests."""
    return _request_id_var.get()


def set_request_id(request_id: str) -> Token[str]:
    """Bind a request ID for the current execution context."""
    return _request_id_var.set(request_id)


def reset_request_id(token: Token[str]) -> None:
    """Restore the previous request ID context value."""
    _request_id_var.reset(token)
