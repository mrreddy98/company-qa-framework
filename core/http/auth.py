"""Pluggable HTTP authentication providers compatible with `httpx.Auth`."""

from __future__ import annotations

import base64
import threading
import time
from collections.abc import Callable, Generator
from dataclasses import dataclass

import httpx


class BearerTokenAuth(httpx.Auth):
    """Attach a static or dynamically supplied Bearer token header."""

    def __init__(self, token: str | Callable[[], str]) -> None:
        self._token = token

    def _resolve_token(self) -> str:
        return self._token() if callable(self._token) else self._token

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        request.headers["Authorization"] = f"Bearer {self._resolve_token()}"
        yield request


class ApiKeyAuth(httpx.Auth):
    """Attach an API key in a configurable header or query parameter."""

    def __init__(
        self,
        api_key: str,
        name: str = "X-API-Key",
        location: str = "header",
    ) -> None:
        if location not in ("header", "query"):
            raise ValueError("location must be 'header' or 'query'")
        self.api_key = api_key
        self.name = name
        self.location = location

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        if self.location == "header":
            request.headers[self.name] = self.api_key
        else:
            request.url = request.url.copy_set_param(self.name, self.api_key)
        yield request


class BasicAuth(httpx.Auth):
    """Attach RFC 7617 HTTP Basic Authentication header."""

    def __init__(self, username: str, password: str) -> None:
        raw = f"{username}:{password}".encode()
        self._encoded = base64.b64encode(raw).decode("ascii")

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        request.headers["Authorization"] = f"Basic {self._encoded}"
        yield request


@dataclass
class _CachedToken:
    access_token: str
    expires_at: float


class OAuth2ClientCredentialsProvider(httpx.Auth):
    """OAuth2 `client_credentials` auth provider with thread-safe token caching.

    Accepts a custom `http_client` so unit tests and offline runs can inject
    `httpx.Client(transport=httpx.MockTransport(...))`.
    """

    def __init__(
        self,
        token_url: str,
        client_id: str,
        client_secret: str,
        scope: str | None = None,
        expiry_skew_seconds: float = 30.0,
        http_client: httpx.Client | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.token_url = token_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.scope = scope
        self.expiry_skew_seconds = expiry_skew_seconds
        self._external_client = http_client
        self._clock = clock
        self._lock = threading.Lock()
        self._cached: _CachedToken | None = None

    def _is_valid(self, cached: _CachedToken | None) -> bool:
        if cached is None:
            return False
        return self._clock() < (cached.expires_at - self.expiry_skew_seconds)

    def _fetch_token(self) -> _CachedToken:
        data: dict[str, str] = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        if self.scope:
            data["scope"] = self.scope

        owns_client = self._external_client is None
        client = self._external_client or httpx.Client(timeout=15.0)
        try:
            response = client.post(self.token_url, data=data)
            response.raise_for_status()
            payload = response.json()
        finally:
            if owns_client:
                client.close()

        access_token = payload.get("access_token")
        if not isinstance(access_token, str) or not access_token:
            raise ValueError("OAuth2 token response missing non-empty 'access_token'")

        expires_in = float(payload.get("expires_in", 3600))
        return _CachedToken(
            access_token=access_token,
            expires_at=self._clock() + max(expires_in, 0.0),
        )

    def get_access_token(self, force_refresh: bool = False) -> str:
        with self._lock:
            if force_refresh or not self._is_valid(self._cached):
                self._cached = self._fetch_token()
            assert self._cached is not None
            return self._cached.access_token

    def clear_cache(self) -> None:
        with self._lock:
            self._cached = None

    def auth_flow(self, request: httpx.Request) -> Generator[httpx.Request, httpx.Response, None]:
        request.headers["Authorization"] = f"Bearer {self.get_access_token()}"
        yield request
