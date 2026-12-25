"""The API client every app client builds on.

All calls go through `send`, so there is one place for logging, report steps and safety.
Methods return the raw `httpx.Response`: negative tests need to look at 4xx and 5xx bodies.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any, Self

import allure
import httpx

from core.config import FrameworkSettings, HTTPClientConfig
from core.environments import get_environment, write_lock
from core.http.event_hooks import log_request_event_hook, log_response_event_hook


class BaseClient:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        self.client.close()

    def send(self, method: str, url: str, **options: Any) -> httpx.Response:
        """Send one request. `options` are those of `httpx.Client.request`."""
        with allure.step(f"{method} {url}"):
            return self.client.request(method, url, **options)

    def get(self, url: str, **options: Any) -> httpx.Response:
        return self.send("GET", url, **options)

    def post(self, url: str, **options: Any) -> httpx.Response:
        return self.send("POST", url, **options)

    def put(self, url: str, **options: Any) -> httpx.Response:
        return self.send("PUT", url, **options)

    def patch(self, url: str, **options: Any) -> httpx.Response:
        return self.send("PATCH", url, **options)

    def delete(self, url: str, **options: Any) -> httpx.Response:
        return self.send("DELETE", url, **options)

    def set_bearer_token(self, token: str) -> None:
        self.client.headers["Authorization"] = f"Bearer {token}"

    def clear_auth(self) -> None:
        self.client.headers.pop("Authorization", None)


def create_http_client(
    config: HTTPClientConfig,
    extra_headers: Mapping[str, str] | None = None,
    *,
    qa_env: str | None = None,
    allowed_post_paths: Iterable[str] = (),
    transport: httpx.BaseTransport | None = None,
) -> httpx.Client:
    """Create a client for one app. In production it can read but not write.

    `qa_env` defaults to the QA_ENV setting. Pass the login path in `allowed_post_paths`
    if production smoke tests need to sign in.
    """
    environment = get_environment(qa_env or FrameworkSettings().qa_env)
    return httpx.Client(
        base_url=config.client_url,
        timeout=config.timeout,
        headers=dict(extra_headers or {}),
        transport=transport,
        event_hooks={
            "request": [write_lock(environment, allowed_post_paths), log_request_event_hook],
            "response": [log_response_event_hook],
        },
    )
