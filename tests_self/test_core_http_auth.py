"""Offline self-tests for `core.http.auth` providers."""

from __future__ import annotations

import base64

import httpx
import pytest

from core.http.auth import (
    ApiKeyAuth,
    BasicAuth,
    BearerTokenAuth,
    OAuth2ClientCredentialsProvider,
)


@pytest.mark.core
def test_bearer_api_key_and_basic_auth_providers() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200)

    transport = httpx.MockTransport(handler)
    with httpx.Client(base_url="https://api.example.com", transport=transport) as client:
        client.get("/a", auth=BearerTokenAuth("tok-1"))
        client.get("/b", auth=BearerTokenAuth(lambda: "tok-dyn"))
        client.get("/c", auth=ApiKeyAuth("key-123", name="X-Custom-Key", location="header"))
        client.get("/d", auth=ApiKeyAuth("key-q", name="api_key", location="query"))
        client.get("/e", auth=BasicAuth("alice", "s3cr3t"))

    assert seen[0].headers["Authorization"] == "Bearer tok-1"
    assert seen[1].headers["Authorization"] == "Bearer tok-dyn"
    assert seen[2].headers["X-Custom-Key"] == "key-123"
    assert seen[3].url.params["api_key"] == "key-q"
    expected_basic = base64.b64encode(b"alice:s3cr3t").decode("ascii")
    assert seen[4].headers["Authorization"] == f"Basic {expected_basic}"

    with pytest.raises(ValueError, match="location"):
        ApiKeyAuth("k", location="cookie")


@pytest.mark.core
def test_oauth2_client_credentials_caches_and_refreshes_token() -> None:
    now = 100.0
    token_calls = 0

    def token_handler(request: httpx.Request) -> httpx.Response:
        nonlocal token_calls
        token_calls += 1
        assert request.method == "POST"
        return httpx.Response(200, json={"access_token": f"jwt-{token_calls}", "expires_in": 60})

    api_auth_headers: list[str] = []

    def api_handler(request: httpx.Request) -> httpx.Response:
        api_auth_headers.append(request.headers["Authorization"])
        return httpx.Response(200)

    token_client = httpx.Client(transport=httpx.MockTransport(token_handler))
    provider = OAuth2ClientCredentialsProvider(
        token_url="https://auth.example.com/oauth/token",
        client_id="qa-client",
        client_secret="qa-secret",
        scope="read write",
        expiry_skew_seconds=10.0,
        http_client=token_client,
        clock=lambda: now,
    )

    try:
        with httpx.Client(
            base_url="https://api.example.com",
            transport=httpx.MockTransport(api_handler),
            auth=provider,
        ) as api_client:
            api_client.get("/v1/a")
            now = 120.0
            api_client.get("/v1/b")  # still cached
            now = 155.0  # within 10s skew window -> refresh
            api_client.get("/v1/c")
    finally:
        token_client.close()

    assert token_calls == 2
    assert api_auth_headers == ["Bearer jwt-1", "Bearer jwt-1", "Bearer jwt-2"]
