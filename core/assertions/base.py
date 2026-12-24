"""Core multi-field assertion helpers reporting exact Expected vs Actual diffs."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import allure

from core.logger import get_logger

logger = get_logger("BASE_ASSERTIONS")


@allure.step("Check status code == {expected}")
def assert_status_code(actual: int, expected: int, context: str = "") -> None:
    logger.info("Assert status_code: expected=%s actual=%s", expected, actual)
    suffix = f" | context={context}" if context else ""
    assert actual == expected, (
        f"Status code mismatch. Expected: {expected}. Actual: {actual}{suffix}"
    )


@allure.step("Check '{name}' == {expected!r}")
def assert_equal(actual: Any, expected: Any, name: str) -> None:
    logger.info("Assert %s: expected=%r actual=%r", name, expected, actual)
    assert actual == expected, (
        f"Field mismatch for '{name}'. Expected: {expected!r}. Actual: {actual!r}"
    )


@allure.step("Check '{name}' contains {substring!r}")
def assert_contains(actual: str, substring: str, name: str) -> None:
    logger.info("Assert %s contains %r", name, substring)
    assert substring in actual, (
        f"Substring missing in '{name}'. Expected to contain: {substring!r}. Actual: {actual!r}"
    )


@allure.step("Check decimal '{name}' == {expected}")
def assert_decimal_equal(
    actual: Decimal | str | int | float, expected: Decimal | str | int | float, name: str
) -> None:
    dec_actual = Decimal(str(actual))
    dec_expected = Decimal(str(expected))
    diff = dec_actual - dec_expected
    logger.info("Assert decimal %s: expected=%s actual=%s", name, dec_expected, dec_actual)
    assert dec_actual == dec_expected, (
        f"Decimal mismatch for '{name}'. "
        f"Expected: {dec_expected}. Actual: {dec_actual}. Diff: {diff:+}"
    )


def compute_field_diffs(expected: dict[str, Any], actual: dict[str, Any]) -> list[str]:
    """Compare all fields at once so failures reveal EVERY mismatch in one shot."""
    diffs: list[str] = []
    for key, exp_val in expected.items():
        act_val = actual.get(key)
        if act_val != exp_val:
            diffs.append(f"{key}: exp={exp_val!r} vs act={act_val!r}")
    return diffs


@allure.step("Check multi-field match: {label}")
def assert_fields_match(
    expected: dict[str, Any], actual: dict[str, Any], label: str = "record"
) -> None:
    diffs = compute_field_diffs(expected, actual)
    assert not diffs, f"Mismatches in {label}: " + " | ".join(diffs)
