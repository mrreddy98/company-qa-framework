"""Order total. Money is always whole cents (int), never float.

- Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
- A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
- An empty order, or a value outside those limits, is an error.
"""

from collections.abc import Sequence
from dataclasses import dataclass

DISCOUNT_THRESHOLD_CENTS = 10_000
DISCOUNT_PERCENT = 10
MAX_PRICE_CENTS = 10_000_000
MAX_QUANTITY = 999


class OrderError(ValueError):
    """The order breaks a business rule."""


@dataclass(frozen=True)
class Line:
    unit_price_cents: int
    quantity: int


def order_total(lines: Sequence[Line]) -> int:
    """Return the amount to pay, in cents."""
    if not lines:
        raise OrderError("order has no lines")

    subtotal = 0
    for line in lines:
        if not 1 <= line.quantity <= MAX_QUANTITY:
            raise OrderError("quantity must be 1 to 999")
        if not 0 <= line.unit_price_cents <= MAX_PRICE_CENTS:
            raise OrderError("unit price must be 0 to 10000000 cents")
        subtotal += line.unit_price_cents * line.quantity

    if subtotal < DISCOUNT_THRESHOLD_CENTS:
        return subtotal
    discount = (subtotal * DISCOUNT_PERCENT + 50) // 100  # +50 rounds half up
    return subtotal - discount
