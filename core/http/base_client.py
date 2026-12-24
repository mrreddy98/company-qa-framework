"""Base HTTP API client shared by all company application clients.

Adapted from Nikita Filonov's Apache-2.0 `python-api-tests` BaseClient pattern,
extended with Bearer JWT token management, PUT support, and custom headers.
"""

from __future__ import annotations

from typing import Any

import allure
from httpx import URL, Client, QueryParams, Response
from httpx._types import HeaderTypes, RequestData, RequestFiles

from core.config import HTTPClientConfig
from core.http.event_hooks import log_request_event_hook, log_response_event_hook


class BaseClient:
    """Thin typed wrapper over `httpx.Client` with Allure step annotations."""

    def __init__(self, client: Client):
        self.client = client

    def set_bearer_token(self, token: str) -> None:
        self.client.headers["Authorization"] = f"Bearer {token}"

    def clear_auth(self) -> None:
        self.client.headers.pop("Authorization", None)

    @allure.step("GET {url}")
    def get(
        self,
        url: URL | str,
        params: QueryParams | dict[str, Any] | None = None,
        headers: HeaderTypes | None = None,
    ) -> Response:
        return self.client.get(url, params=params, headers=headers)

    @allure.step("POST {url}")
    def post(
        self,
        url: URL | str,
        json: Any | None = None,
        data: RequestData | None = None,
        files: RequestFiles | None = None,
        headers: HeaderTypes | None = None,
    ) -> Response:
        return self.client.post(url, json=json, data=data, files=files, headers=headers)

    @allure.step("PUT {url}")
    def put(
        self,
        url: URL | str,
        json: Any | None = None,
        headers: HeaderTypes | None = None,
    ) -> Response:
        return self.client.put(url, json=json, headers=headers)

    @allure.step("PATCH {url}")
    def patch(
        self,
        url: URL | str,
        json: Any | None = None,
        headers: HeaderTypes | None = None,
    ) -> Response:
        return self.client.patch(url, json=json, headers=headers)

    @allure.step("DELETE {url}")
    def delete(
        self,
        url: URL | str,
        headers: HeaderTypes | None = None,
    ) -> Response:
        return self.client.delete(url, headers=headers)

    def close(self) -> None:
        self.client.close()


def create_http_client(
    config: HTTPClientConfig, extra_headers: dict[str, str] | None = None
) -> Client:
    """Build a configured httpx.Client with logging event hooks."""
    return Client(
        timeout=config.timeout,
        base_url=config.client_url,
        headers=extra_headers or {},
        event_hooks={
            "request": [log_request_event_hook],
            "response": [log_response_event_hook],
        },
    )
