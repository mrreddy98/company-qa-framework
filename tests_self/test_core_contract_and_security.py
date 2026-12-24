"""Offline self-tests for `core.assertions.contract` and `core.assertions.security`."""

from __future__ import annotations

import pytest

from core.assertions.contract import assert_pagination_envelope, validate_openapi_response
from core.assertions.security import (
    assert_auth_enforced,
    assert_no_sensitive_data_leak,
    assert_security_headers,
)

SAMPLE_SPEC = {
    "openapi": "3.1.0",
    "info": {"title": "Demo API", "version": "1.0.0"},
    "paths": {
        "/api/v1/items/{id}": {
            "get": {
                "responses": {
                    "200": {
                        "description": "OK",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/Item"},
                            }
                        },
                    },
                    "204": {"description": "No Content"},
                }
            }
        }
    },
    "components": {
        "schemas": {
            "Item": {
                "type": "object",
                "required": ["id", "name", "price"],
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string"},
                    "price": {"type": "number"},
                },
            }
        }
    },
}


@pytest.mark.core
def test_validate_openapi_response_resolves_ref_and_templates() -> None:
    validate_openapi_response(
        SAMPLE_SPEC,
        path="/api/v1/items/42?expand=true",
        method="GET",
        status_code=200,
        payload={"id": 42, "name": "Widget", "price": 9.99},
    )
    validate_openapi_response(
        SAMPLE_SPEC,
        path="/api/v1/items/42",
        method="GET",
        status_code=204,
    )

    with pytest.raises(AssertionError, match="OpenAPI contract violation"):
        validate_openapi_response(
            SAMPLE_SPEC,
            path="/api/v1/items/42",
            method="GET",
            status_code=200,
            payload={"id": "not-int", "name": "Widget"},
        )

    with pytest.raises(AssertionError, match="Status code 500 not documented"):
        validate_openapi_response(
            SAMPLE_SPEC,
            path="/api/v1/items/42",
            method="GET",
            status_code=500,
        )


@pytest.mark.core
def test_assert_pagination_envelope_invariants() -> None:
    assert_pagination_envelope(
        {"items": [{"id": 1}, {"id": 2}], "total": 10, "page": 1, "limit": 2},
        page_key="page",
        limit_key="limit",
        min_items=1,
        max_items=5,
    )

    with pytest.raises(AssertionError, match="total=1 < len"):
        assert_pagination_envelope({"items": [1, 2], "total": 1})

    with pytest.raises(AssertionError, match="missing required key"):
        assert_pagination_envelope({"items": []})


@pytest.mark.core
def test_security_headers_and_leak_and_auth_assertions() -> None:
    good_headers = {
        "Strict-Transport-Security": "max-age=63072000; includeSubDomains",
        "Content-Security-Policy": "default-src 'self'",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "strict-origin-when-cross-origin",
    }
    assert_security_headers(good_headers)

    with pytest.raises(AssertionError, match="missing header"):
        assert_security_headers({"X-Content-Type-Options": "nosniff"})

    assert_no_sensitive_data_leak('{"message": "Invalid input", "password": "***REDACTED***"}')

    with pytest.raises(AssertionError, match="python_traceback"):
        assert_no_sensitive_data_leak("Traceback (most recent call last):\n  File x.py")

    with pytest.raises(AssertionError, match="sql_error"):
        assert_no_sensitive_data_leak("sqlite3.OperationalError: no such table")

    with pytest.raises(AssertionError, match="private_key"):
        assert_no_sensitive_data_leak("-----BEGIN RSA PRIVATE KEY-----")

    assert_auth_enforced(401)
    assert_auth_enforced(403)
    with pytest.raises(AssertionError, match="Auth enforcement failure"):
        assert_auth_enforced(200, context="GET /admin")
