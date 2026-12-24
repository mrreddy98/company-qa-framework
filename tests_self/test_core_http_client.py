"""Offline self-tests for `core.http.base_client` using httpx.MockTransport."""

from http import HTTPStatus

import httpx
import pytest

from core.http.base_client import BaseClient
from core.http.event_hooks import log_request_event_hook, log_response_event_hook


@pytest.mark.core
def test_base_client_auth_and_verbs() -> None:
    seen: list[tuple[str, str, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.method, str(request.url), request.headers.get("Authorization")))
        return httpx.Response(HTTPStatus.OK, json={"ok": True})

    transport = httpx.MockTransport(handler)
    raw_client = httpx.Client(
        base_url="https://api.example.com",
        transport=transport,
        event_hooks={"request": [log_request_event_hook], "response": [log_response_event_hook]},
    )
    client = BaseClient(raw_client)
    try:
        client.set_bearer_token("demo-jwt-token")
        assert client.get("/health").status_code == 200
        assert client.post("/items", json={"name": "box"}).status_code == 200
        assert client.patch("/items/1", json={"name": "crate"}).status_code == 200
        client.clear_auth()
        assert client.delete("/items/1").status_code == 200
    finally:
        client.close()

    assert seen[0] == ("GET", "https://api.example.com/health", "Bearer demo-jwt-token")
    assert seen[1][0] == "POST"
    assert seen[2][0] == "PATCH"
    assert seen[3] == ("DELETE", "https://api.example.com/items/1", None)
