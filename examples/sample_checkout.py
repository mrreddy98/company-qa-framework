"""Reference System Under Test (SUT) demonstrating Decimal money math & BVA rules.

Used solely by `examples/` and `scripts/run_ddt_audit.py` so the framework can be
verified 100% offline before wiring any company application.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from core.fakers import round_money

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FORBIDDEN_USERNAME_RE = re.compile(r"[<>\"';]")


@dataclass(frozen=True)
class CheckoutResult:
    status: str  # "SUCCESS" or "ERROR"
    total: Decimal | None = None
    error: str = ""


def process_checkout(
    username: str | None,
    email: str | None,
    age_raw: str | int | None,
    amount_raw: str | float | Decimal | None,
    promo_code: str | None,
) -> CheckoutResult:
    if username is None or str(username).strip() == "":
        return CheckoutResult(status="ERROR", error="Username is required")
    clean_user = str(username).strip()
    if FORBIDDEN_USERNAME_RE.search(clean_user):
        return CheckoutResult(status="ERROR", error="Username contains forbidden characters")

    if email is None or not EMAIL_RE.match(str(email).strip()):
        return CheckoutResult(status="ERROR", error="Invalid email format")

    try:
        age = int(str(age_raw).strip())
    except (ValueError, TypeError):
        return CheckoutResult(status="ERROR", error="Invalid age: must be an integer")
    if age < 18:
        return CheckoutResult(status="ERROR", error="User must be at least 18 years old")
    if age > 120:
        return CheckoutResult(status="ERROR", error="Invalid age: must be between 18 and 120")

    try:
        amount = Decimal(str(amount_raw).strip())
    except (InvalidOperation, ValueError, TypeError):
        return CheckoutResult(status="ERROR", error="Invalid order amount")
    if not amount.is_finite() or amount <= Decimal("0"):
        return CheckoutResult(status="ERROR", error="Order amount must be greater than 0")

    code = str(promo_code or "").strip().upper()
    if code == "":
        total = round_money(amount)
    elif code == "SAVE10":
        # Decimal ROUND_HALF_UP avoids binary-float banker's rounding (99.95 * 0.90 -> 89.96).
        total = round_money(amount * Decimal("0.90"))
    elif code == "FLAT50":
        # Inclusive boundary (`>= 500.00`, not `> 500.00`).
        if amount >= Decimal("500.00"):
            total = round_money(amount - Decimal("50.00"))
        else:
            return CheckoutResult(status="ERROR", error="Minimum order for FLAT50 is 500.00")
    else:
        return CheckoutResult(status="ERROR", error="Invalid promo code")

    return CheckoutResult(status="SUCCESS", total=total)
