"""Tests a call to another service, without needing that service."""

import socket
import time
from collections.abc import Iterator

import httpx2
import pytest
from fastapi.testclient import TestClient

from orders.api import app
from orders.stock import get_stock_client


@pytest.fixture(autouse=True)
def _reset_overrides() -> Iterator[None]:
    yield
    app.dependency_overrides.clear()


def use_stock_service(client: httpx2.Client) -> None:
    app.dependency_overrides[get_stock_client] = lambda: client


def test_returns_units_from_the_stock_service() -> None:
    def fake_service(request: httpx2.Request) -> httpx2.Response:
        assert request.url.path == "/stock/pen"
        return httpx2.Response(200, json={"units": 7})

    transport = httpx2.MockTransport(fake_service)
    use_stock_service(httpx2.Client(base_url="http://stock.test", transport=transport))

    response = TestClient(app).get("/products/pen/stock")

    assert response.status_code == 200
    assert response.json() == {"units": 7}


@pytest.mark.p1
def test_slow_stock_service_gives_a_quick_503() -> None:
    # This socket accepts the connection but never replies, like a frozen service.
    with socket.create_server(("127.0.0.1", 0)) as frozen:
        url = f"http://127.0.0.1:{frozen.getsockname()[1]}"
        use_stock_service(httpx2.Client(base_url=url, timeout=0.2))

        start = time.monotonic()
        response = TestClient(app).get("/products/pen/stock")
        seconds = time.monotonic() - start

    assert response.status_code == 503
    assert response.json() == {"detail": "stock service unavailable"}
    assert seconds < 2


def test_the_real_client_has_a_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STOCK_API_URL", "http://stock.test")

    client = next(get_stock_client())

    assert client.timeout == httpx2.Timeout(2.0)
