"""Offline self-tests for `core.logger` and `core.fakers`."""

from decimal import Decimal

import pytest

from core.fakers import TestDataFactory, round_money, unique_run_tag
from core.logger import get_logger, redact_secrets


@pytest.mark.core
def test_logger_does_not_duplicate_handlers() -> None:
    name = "TEST_DEDUP_LOGGER"
    l1 = get_logger(name)
    l2 = get_logger(name)
    assert l1 is l2
    assert len(l1.handlers) == 1


@pytest.mark.core
def test_secret_redaction_masks_tokens_and_passwords() -> None:
    raw = (
        "Header Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.abc.def | "
        '{"password":"mySecretPassword123"}'
    )
    safe = redact_secrets(raw)
    assert "eyJhbGciOiJIUzI1NiJ9" not in safe
    assert "mySecretPassword123" not in safe
    assert "***REDACTED***" in safe


@pytest.mark.core
def test_seeded_factory_and_decimal_rounding() -> None:
    assert round_money(Decimal("99.95") * Decimal("0.90")) == Decimal("89.96")
    f1 = TestDataFactory(seed=42)
    f2 = TestDataFactory(seed=42)
    assert f1.username() == f2.username()
    assert f1.money() == f2.money()
    assert unique_run_tag("run").startswith("run_")
    assert unique_run_tag("run") != unique_run_tag("run")
