"""One method per endpoint, so a changed path is fixed in one place and not in every test."""

import json
from pathlib import Path
from typing import Any

import httpx

from core.assertions.contract import validate_openapi_response
from core.http.base_client import BaseClient

SPEC = json.loads((Path(__file__).parents[1] / "openapi.json").read_text(encoding="utf-8"))


class OrdersClient(BaseClient):
    def ready(self) -> httpx.Response:
        return self.get("/health/ready")

    def order(self, order_id: int) -> httpx.Response:
        return self.get(f"/orders/{order_id}")

    def total(self, *lines: Any) -> httpx.Response:
        return self.post("/orders/total", json={"lines": list(lines)})


def assert_matches_contract(response: httpx.Response) -> None:
    """The status code and the JSON body must be what openapi.json promises."""
    request = response.request
    validate_openapi_response(
        SPEC, request.url.path, request.method, response.status_code, response.json()
    )
