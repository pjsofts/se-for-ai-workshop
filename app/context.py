"""The current request's id, visible to every layer without passing it around."""

from contextvars import ContextVar

request_id: ContextVar[str] = ContextVar("request_id", default="-")
