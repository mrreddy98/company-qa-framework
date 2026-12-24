"""Offline self-tests for `core.assertions`."""

from decimal import Decimal

import pytest
from jsonschema import ValidationError

from core.assertions.base import (
    assert_contains,
    assert_decimal_equal,
    assert_equal,
    assert_fields_match,
    assert_status_code,
    compute_field_diffs,
)
from core.assertions.schema import validate_json_schema


@pytest.mark.core
def test_status_and_equality_assertions() -> None:
    assert_status_code(200, 200)
    assert_equal("ok", "ok", "status")
    assert_contains("Minimum order for FLAT50 is 500.00", "FLAT50", "error")
    assert_decimal_equal("89.96", Decimal("89.96"), "total")

    with pytest.raises(AssertionError, match="Diff: -0.01"):
        assert_decimal_equal("89.95", "89.96", "total")


@pytest.mark.core
def test_multi_field_diffs_reports_all_mismatches() -> None:
    diffs = compute_field_diffs(
        expected={"status": "SUCCESS", "total": "450.00", "error": ""},
        actual={"status": "ERROR", "total": "", "error": "Min 500"},
    )
    assert len(diffs) == 3
    with pytest.raises(AssertionError, match="Mismatches in checkout"):
        assert_fields_match({"a": 1, "b": 2}, {"a": 9, "b": 2}, label="checkout")


@pytest.mark.core
def test_json_schema_validation() -> None:
    schema = {
        "type": "object",
        "required": ["id", "email"],
        "properties": {"id": {"type": "integer"}, "email": {"type": "string", "format": "email"}},
    }
    validate_json_schema({"id": 1, "email": "qa@example.com"}, schema)
    with pytest.raises(ValidationError):
        validate_json_schema({"id": "bad", "email": "not-an-email"}, schema)
