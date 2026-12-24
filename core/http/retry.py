"""Exponential backoff + jitter retry policy for idempotent HTTP requests.

Design rules:
- Retries ONLY idempotent HTTP methods by default (`GET`, `HEAD`, `OPTIONS`, `PUT`, `DELETE`).
- Never retries non-idempotent `POST` or `PATCH` blindly.
- Retries transient status codes (`429`, `502`, `503`, `504`) and honors `Retry-After`.
"""

from __future__ import annotations

import random
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import httpx

from core.logger import get_logger

logger = get_logger("HTTP_RETRY")

IDEMPOTENT_METHODS: frozenset[str] = frozenset({"GET", "HEAD", "OPTIONS", "PUT", "DELETE"})
TRANSIENT_STATUS_CODES: frozenset[int] = frozenset({429, 502, 503, 504})


@dataclass(frozen=True)
class RetryPolicy:
    """Configuration for exponential backoff with bounded jitter."""

    max_retries: int = 3
    base_delay: float = 0.25
    max_delay: float = 10.0
    jitter: float = 0.25
    retry_statuses: frozenset[int] = field(default_factory=lambda: TRANSIENT_STATUS_CODES)
    retry_methods: frozenset[str] = field(default_factory=lambda: IDEMPOTENT_METHODS)

    def __post_init__(self) -> None:
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")
        if self.base_delay < 0:
            raise ValueError("base_delay must be >= 0")
        if self.max_delay < self.base_delay:
            raise ValueError("max_delay must be >= base_delay")
        if self.jitter < 0:
            raise ValueError("jitter must be >= 0")

    def is_method_retryable(self, method: str) -> bool:
        return method.upper() in {m.upper() for m in self.retry_methods}

    def is_status_retryable(self, status_code: int) -> bool:
        return status_code in self.retry_statuses


def parse_retry_after(header_value: str | None, now: datetime | None = None) -> float | None:
    """Parse an HTTP `Retry-After` header (delta-seconds or HTTP-date) into seconds."""
    if not header_value:
        return None
    raw = header_value.strip()
    if not raw:
        return None

    try:
        seconds = float(raw)
        return max(0.0, seconds)
    except ValueError:
        pass

    try:
        target = parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        return None

    if target.tzinfo is None:
        target = target.replace(tzinfo=UTC)
    ref = now or datetime.now(UTC)
    return max(0.0, (target - ref).total_seconds())


def compute_backoff_delay(
    attempt: int,
    policy: RetryPolicy,
    retry_after: str | None = None,
    rng: random.Random | None = None,
    now: datetime | None = None,
) -> float:
    """Compute sleep seconds for retry `attempt` (0-indexed), honoring `Retry-After`."""
    header_delay = parse_retry_after(retry_after, now=now)
    if header_delay is not None:
        return min(header_delay, policy.max_delay)

    exp_delay = min(policy.base_delay * (2**attempt), policy.max_delay)
    if policy.jitter <= 0:
        return exp_delay
    generator = rng or random.Random()
    jitter_delta = generator.uniform(0.0, exp_delay * policy.jitter)
    return min(exp_delay + jitter_delta, policy.max_delay)


class RetryingTransport(httpx.BaseTransport):
    """`httpx.BaseTransport` wrapper adding idempotent retries with backoff + jitter."""

    def __init__(
        self,
        wrapped: httpx.BaseTransport | None = None,
        policy: RetryPolicy | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self._wrapped = wrapped or httpx.HTTPTransport()
        self.policy = policy or RetryPolicy()
        self._sleep = sleep_fn
        self._rng = rng

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        retryable_method = self.policy.is_method_retryable(request.method)
        max_attempts = self.policy.max_retries + 1 if retryable_method else 1

        last_response: httpx.Response | None = None
        for attempt in range(max_attempts):
            try:
                response = self._wrapped.handle_request(request)
            except httpx.TransportError as exc:
                if not retryable_method or attempt >= max_attempts - 1:
                    raise
                delay = compute_backoff_delay(attempt, self.policy, rng=self._rng)
                logger.warning(
                    "Transport error on %s %s (%s); retry %d/%d in %.3fs",
                    request.method,
                    request.url,
                    type(exc).__name__,
                    attempt + 1,
                    self.policy.max_retries,
                    delay,
                )
                self._sleep(delay)
                continue

            if (
                not retryable_method
                or not self.policy.is_status_retryable(response.status_code)
                or attempt >= max_attempts - 1
            ):
                return response

            last_response = response
            retry_after = response.headers.get("Retry-After")
            delay = compute_backoff_delay(
                attempt, self.policy, retry_after=retry_after, rng=self._rng
            )
            logger.warning(
                "Transient status %d on %s %s; retry %d/%d in %.3fs",
                response.status_code,
                request.method,
                request.url,
                attempt + 1,
                self.policy.max_retries,
                delay,
            )
            response.close()
            self._sleep(delay)

        if last_response is not None:  # pragma: no cover - defensive fallback
            return last_response
        raise RuntimeError("Retry loop exited without a response")  # pragma: no cover

    def close(self) -> None:
        self._wrapped.close()
