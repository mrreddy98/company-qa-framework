"""Request and response logging for `httpx` clients. Query values are never logged."""

from __future__ import annotations

import httpx

from core.logger import get_logger

logger = get_logger("HTTP_CLIENT")


def _address(url: httpx.URL) -> str:
    """Host and path only: query strings can carry tokens and personal data."""
    shown = str(url.copy_with(query=None, fragment=None, username=None, password=None))
    return f"{shown}?..." if url.query else shown


def log_request_event_hook(request: httpx.Request) -> None:
    logger.info("send %s %s", request.method, _address(request.url))


def log_response_event_hook(response: httpx.Response) -> None:
    request = response.request
    logger.info("got %d for %s %s", response.status_code, request.method, _address(request.url))
