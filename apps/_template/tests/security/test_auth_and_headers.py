"""Blueprint security test checking auth enforcement, headers, and leak hygiene."""

from __future__ import annotations

import pytest

from apps._template.client import TemplateAppClient
from apps._template.routes import APIRoutes
from core.assertions.security import (
    assert_auth_enforced,
    assert_no_sensitive_data_leak,
    assert_security_headers,
)


@pytest.mark.api
@pytest.mark.security
def test_protected_endpoint_enforces_auth_and_hides_internals(
    template_client: TemplateAppClient,
) -> None:
    template_client.clear_auth()
    response = template_client.get(APIRoutes.RESOURCES)
    assert_auth_enforced(response.status_code, context=f"GET {APIRoutes.RESOURCES}")
    assert_no_sensitive_data_leak(response.text)


@pytest.mark.api
@pytest.mark.security
def test_health_response_includes_security_headers(template_client: TemplateAppClient) -> None:
    response = template_client.health_api()
    assert_no_sensitive_data_leak(response.text)
    assert_security_headers(response.headers)
