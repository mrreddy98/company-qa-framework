"""Property tests: Hypothesis invents the orders, we state what must always be true."""

from decimal import ROUND_HALF_UP, Decimal

from hypothesis import given
from hypothesis import strategies as st

from orders.pricing import Line, order_total

valid_lines = st.lists(
    st.builds(
        Line,
        unit_price_cents=st.integers(min_value=0, max_value=10_000_000),
        quantity=st.integers(min_value=1, max_value=999),
    ),
    min_size=1,
    max_size=20,
)


@given(valid_lines)
def test_matches_decimal_arithmetic(lines: list[Line]) -> None:
    subtotal = sum(line.unit_price_cents * line.quantity for line in lines)
    discount = Decimal(0)
    if subtotal >= 10_000:
        discount = (Decimal(subtotal) / 10).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    assert order_total(lines) == subtotal - discount


@given(valid_lines)
def test_line_order_does_not_change_the_total(lines: list[Line]) -> None:
    assert order_total(lines) == order_total(lines[::-1])
