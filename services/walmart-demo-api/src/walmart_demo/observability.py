"""Request-scoped, secret-free product call telemetry."""

from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar, Token
from dataclasses import dataclass


@dataclass(slots=True)
class RequestTelemetry:
    cache_status: str = "NOT_APPLICABLE"
    bright_data_called: bool = False


_current: ContextVar[RequestTelemetry | None] = ContextVar(
    "request_telemetry", default=None
)


def begin_request() -> tuple[RequestTelemetry, Token]:
    telemetry = RequestTelemetry()
    return telemetry, _current.set(telemetry)


def end_request(token: Token) -> None:
    _current.reset(token)


def mark_cache(status: str) -> None:
    telemetry = _current.get()
    if telemetry is not None:
        telemetry.cache_status = status


def mark_bright_data_called() -> None:
    telemetry = _current.get()
    if telemetry is not None:
        telemetry.bright_data_called = True


def current_cache_status() -> str:
    telemetry = _current.get()
    return telemetry.cache_status if telemetry is not None else "NOT_APPLICABLE"


class StructuredJSONFormatter(logging.Formatter):
    """Serialize only the approved request telemetry fields as one JSON line."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "event": record.getMessage(),
            "level": record.levelname,
        }
        for field in (
            "request_id", "route", "status", "duration_ms",
            "cache_status", "bright_data_called", "error_type",
        ):
            if hasattr(record, field):
                payload[field] = getattr(record, field)
        return json.dumps(payload, separators=(",", ":"), ensure_ascii=True)


def configure_structured_logging() -> None:
    """Ensure stock Uvicorn emits application telemetry to stdout as JSON."""

    for name, level in (
        ("walmart_demo.request", logging.INFO),
        ("walmart_demo.app", logging.ERROR),
    ):
        logger = logging.getLogger(name)
        logger.setLevel(level)
        if not any(getattr(handler, "_walmart_json", False) for handler in logger.handlers):
            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(StructuredJSONFormatter())
            handler._walmart_json = True  # type: ignore[attr-defined]
            logger.addHandler(handler)
        # These telemetry streams own their JSON handlers. MCP configures a root
        # handler at startup, so propagation would emit a second plain-text line.
        logger.propagate = False
