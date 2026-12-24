"""httpx event hooks that log traffic safely without exposing tokens or secrets."""

from __future__ import annotations

import contextlib

from httpx import Request, Response

from core.logger import get_logger

logger = get_logger("HTTP_CLIENT")


def log_request_event_hook(request: Request) -> None:
    logger.info("-> %s %s", request.method, request.url)


def log_response_event_hook(response: Response) -> None:
    elapsed = ""
    with contextlib.suppress(RuntimeError):
        elapsed = f" ({response.elapsed.total_seconds() * 1000:.1f}ms)"
    logger.info(
        "<- %s %s from %s%s", response.status_code, response.reason_phrase, response.url, elapsed
    )
