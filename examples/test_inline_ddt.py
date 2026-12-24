"""Pattern A example: inline raw inputs inside code via `pytest.mark.parametrize`."""

from decimal import Decimal

import pytest

from core.assertions.base import assert_fields_match
from examples.sample_checkout import process_checkout

INLINE_CASES = [
    pytest.param(
        "rahul_sharma",
        "rahul@example.com",
        "28",
        "100.00",
        "",
        "SUCCESS",
        Decimal("100.00"),
        "",
        id="TC-001_happy_no_promo",
    ),
    pytest.param(
        "priya_m",
        "priya@example.com",
        "26",
        "500.00",
        "FLAT50",
        "SUCCESS",
        Decimal("450.00"),
        "",
        id="TC-004_bva_flat50_exact_min",
    ),
    pytest.param(
        "dec_user",
        "dec@example.com",
        "29",
        "99.95",
        "SAVE10",
        "SUCCESS",
        Decimal("89.96"),
        "",
        id="TC-012_decimal_round_half_up",
    ),
    pytest.param(
        "josé_müller",
        "jose@example.com",
        "34",
        "120.00",
        "",
        "SUCCESS",
        Decimal("120.00"),
        "",
        id="TC-016_unicode_username",
    ),
    pytest.param(
        "sec_user",
        "sec@example.com",
        "29",
        "100.00",
        "' OR '1'='1",
        "ERROR",
        None,
        "Invalid promo code",
        id="TC-017_sqli_promo",
    ),
    pytest.param(
        "<script>alert(1)</script>",
        "xss@example.com",
        "29",
        "100.00",
        "",
        "ERROR",
        None,
        "Username contains forbidden characters",
        id="TC-018_xss_username",
    ),
]


@pytest.mark.ddt
@pytest.mark.example
@pytest.mark.smoke
@pytest.mark.parametrize(
    "username,email,age,amount,promo,exp_status,exp_total,exp_error",
    INLINE_CASES,
)
def test_checkout_inline(
    username: str,
    email: str,
    age: str,
    amount: str,
    promo: str,
    exp_status: str,
    exp_total: Decimal | None,
    exp_error: str,
) -> None:
    actual = process_checkout(username, email, age, amount, promo)
    assert_fields_match(
        expected={"status": exp_status, "total": exp_total, "error": exp_error},
        actual={"status": actual.status, "total": actual.total, "error": actual.error},
        label=f"checkout({username!r}, {amount}, {promo!r})",
    )
