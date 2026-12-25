"""Runs the real FastAPI app in memory: routing, validation, rules and JSON together."""

import pytest
from fastapi.testclient import TestClient

from orders.api import app

client = TestClient(app)


@pytest.mark.p0
def test_returns_discounted_total() -> None:
    response = client.post(
        "/orders/total", json={"lines": [{"unit_price_cents": 5_000, "quantity": 2}]}
    )

    assert response.status_code == 200
    assert response.json() == {"total_cents": 9_000}


@pytest.mark.p1
def test_broken_rule_returns_400_with_a_reason() -> None:
    response = client.post("/orders/total", json={"lines": []})

    assert response.status_code == 400
    assert response.json() == {"detail": "order has no lines"}


@pytest.mark.parametrize(
    "line",
    [
        pytest.param({"unit_price_cents": 10.5, "quantity": 1}, id="fractional cents"),
        pytest.param({"unit_price_cents": "100", "quantity": 1}, id="text price"),
        pytest.param({"unit_price_cents": 100, "quantity": True}, id="boolean quantity"),
        pytest.param({"unit_price_cents": 100}, id="missing quantity"),
        pytest.param({"unit_price_cents": 100, "quantity": 1, "x": 1}, id="unknown field"),
    ],
)
def test_malformed_line_returns_422(line: dict[str, object]) -> None:
    response = client.post("/orders/total", json={"lines": [line]})

    assert response.status_code == 422
