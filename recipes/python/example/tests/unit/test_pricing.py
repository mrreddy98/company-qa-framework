import pytest

from orders.pricing import Line, OrderError, order_total

p0 = pytest.mark.p0
p1 = pytest.mark.p1


@pytest.mark.parametrize(
    ("lines", "expected_cents"),
    [
        pytest.param([Line(1_999, 2), Line(500, 1)], 4_498, id="adds up lines", marks=p0),
        pytest.param([Line(9_999, 1)], 9_999, id="just below discount", marks=p0),
        pytest.param([Line(10_000, 1)], 9_000, id="exactly at discount", marks=p0),
        # 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        pytest.param([Line(10_005, 1)], 9_004, id="half cent rounds up", marks=p0),
        pytest.param([Line(10_004, 1)], 9_004, id="below half rounds down"),
        pytest.param([Line(0, 1)], 0, id="free item"),
        pytest.param([Line(1, 999)], 999, id="largest quantity"),
        pytest.param([Line(10_000_000, 1)], 9_000_000, id="largest price"),
    ],
)
def test_order_total(lines: list[Line], expected_cents: int) -> None:
    assert order_total(lines) == expected_cents


@pytest.mark.parametrize(
    ("lines", "message"),
    [
        pytest.param([], "no lines", id="empty order", marks=p1),
        pytest.param([Line(100, 0)], "quantity", id="quantity zero", marks=p1),
        pytest.param([Line(100, -1)], "quantity", id="quantity negative"),
        pytest.param([Line(100, 1_000)], "quantity", id="quantity too large"),
        pytest.param([Line(-1, 1)], "unit price", id="price negative", marks=p1),
        pytest.param([Line(10_000_001, 1)], "unit price", id="price too large"),
        pytest.param([Line(100, 1), Line(100, 0)], "quantity", id="second line is bad"),
    ],
)
def test_order_total_rejects(lines: list[Line], message: str) -> None:
    with pytest.raises(OrderError, match=message):
        order_total(lines)
