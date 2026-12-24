"""Blueprint OpenAPI 3.x contract test (skips cleanly when APP_API__URL is unset)."""

from __future__ import annotations

import pytest

from apps._template.client import TemplateAppClient
from apps._template.routes import APIRoutes
from core.assertions.contract import assert_pagination_envelope, validate_openapi_response


@pytest.mark.api
@pytest.mark.contract
def test_health_and_resources_match_openapi_contract(template_client: TemplateAppClient) -> None:
    spec_response = template_client.get("/openapi.json")
    if spec_response.status_code != 200:
        pytest.skip("Target app does not expose /openapi.json.")
    spec = spec_response.json()

    health = template_client.health_api()
    validate_openapi_response(
        spec,
        path=str(APIRoutes.HEALTH),
        method="GET",
        status_code=health.status_code,
        payload=health.json() if health.content else None,
    )

    resources = template_client.list_resources_api()
    if resources.status_code == 200 and isinstance(resources.json(), dict):
        assert_pagination_envelope(resources.json())
