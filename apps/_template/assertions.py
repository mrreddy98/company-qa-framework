"""Domain-specific assertion helpers for the template application."""

from __future__ import annotations

import allure

from apps._template.schemas import CreateResourceSchema, ResourceSchema
from core.assertions.base import assert_decimal_equal, assert_equal


@allure.step("Verify created resource matches request")
def assert_resource_created(actual: ResourceSchema, expected: CreateResourceSchema) -> None:
    assert_equal(actual.name, expected.name, "name")
    assert_decimal_equal(actual.amount, expected.amount, "amount")
