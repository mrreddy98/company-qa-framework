"""Offline self-tests for `core.http.retry`."""

from __future__ import annotations

import random
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

import httpx
import pytest

from core.http.retry import (
    RetryingTransport,
    RetryPolicy,
    compute_backoff_delay,
    parse_retry_after,
)


@pytest.mark.core
def test_retry_policy_validation_and_defaults() -> None:
    policy = RetryPolicy()
    assert policy.is_method_retryable("GET")
    assert policy.is_method_retryable("put")
    assert policy.is_method_retryable("DELETE")
    assert not policy.is_method_retryable("POST")
    assert not policy.is_method_retryable("PATCH")
    assert policy.is_status_retryable(429)
    assert policy.is_status_retryable(503)
    assert not policy.is_status_retryable(400)

    with pytest.raises(ValueError):
        RetryPolicy(max_retries=-1)
    with pytest.raises(ValueError):
        RetryPolicy(base_delay=5.0, max_delay=1.0)


@pytest.mark.core
def test_parse_retry_after_seconds_and_http_date() -> None:
    assert parse_retry_after(None) is None
    assert parse_retry_after("") is None
    assert parse_retry_after("not-a-date") is None
    assert parse_retry_after("2.5") == 2.5

    now = datetime(2026, 12, 24, 12, 0, 0, tzinfo=UTC)
    future_hdr = format_datetime(now + timedelta(seconds=7), usegmt=True)
    assert parse_retry_after(future_hdr, now=now) == pytest.approx(7.0, abs=0.5)

    past_hdr = format_datetime(now - timedelta(seconds=5), usegmt=True)
    assert parse_retry_after(past_hdr, now=now) == 0.0


@pytest.mark.core
def test_compute_backoff_delay_honors_retry_after_and_cap() -> None:
    policy = RetryPolicy(base_delay=1.0, max_delay=5.0, jitter=0.2)
    rng = random.Random(0)
    assert compute_backoff_delay(0, policy, retry_after="3", rng=rng) == 3.0
    assert compute_backoff_delay(0, policy, retry_after="99", rng=rng) == 5.0
    delay = compute_backoff_delay(1, policy, rng=rng)
    assert 2.0 <= delay <= 2.4


@pytest.mark.core
def test_retrying_transport_retries_idempotent_get_and_respects_retry_after() -> None:
    calls = 0
    sleeps: list[float] = []

    def handler(_: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503)
        if calls == 2:
            return httpx.Response(429, headers={"Retry-After": "1.5"})
        return httpx.Response(200, json={"ok": True})

    transport = RetryingTransport(
        wrapped=httpx.MockTransport(handler),
        policy=RetryPolicy(max_retries=3, base_delay=0.1, max_delay=5.0, jitter=0.0),
        sleep_fn=sleeps.append,
    )
    with httpx.Client(base_url="https://api.example.com", transport=transport) as client:
        response = client.get("/items")

    assert response.status_code == 200
    assert calls == 3
    assert sleeps == [0.1, 1.5]


@pytest.mark.core
def test_retrying_transport_never_retries_post_blindly() -> None:
    calls = 0
    sleeps: list[float] = []

    def handler(_: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(503)

    transport = RetryingTransport(
        wrapped=httpx.MockTransport(handler),
        policy=RetryPolicy(max_retries=3, base_delay=0.1, jitter=0.0),
        sleep_fn=sleeps.append,
    )
    with httpx.Client(base_url="https://api.example.com", transport=transport) as client:
        response = client.post("/orders", json={"qty": 1})

    assert response.status_code == 503
    assert calls == 1
    assert sleeps == []


@pytest.mark.core
def test_retrying_transport_retries_transient_transport_error() -> None:
    calls = 0
    sleeps: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            raise httpx.ConnectError("boom", request=request)
        return httpx.Response(200)

    transport = RetryingTransport(
        wrapped=httpx.MockTransport(handler),
        policy=RetryPolicy(max_retries=2, base_delay=0.2, jitter=0.0),
        sleep_fn=sleeps.append,
    )
    with httpx.Client(base_url="https://api.example.com", transport=transport) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert calls == 2
    assert sleeps == [0.2]
