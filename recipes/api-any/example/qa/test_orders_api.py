import pytest
from orders_client import OrdersClient, assert_matches_contract

pytestmark = [pytest.mark.api, pytest.mark.contract]

p0 = pytest.mark.p0
p1 = pytest.mark.p1


def line(unit_price_cents: object, quantity: object) -> dict[str, object]:
    return {"unit_price_cents": unit_price_cents, "quantity": quantity}


@pytest.mark.parametrize(
    ("lines", "expected_cents"),
    [
        pytest.param([line(1_999, 2), line(500, 1)], 4_498, id="adds up lines", marks=p0),
        pytest.param([line(9_999, 1)], 9_999, id="just below discount", marks=p0),
        pytest.param([line(10_000, 1)], 9_000, id="exactly at discount", marks=p0),
        # 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        pytest.param([line(10_005, 1)], 9_004, id="half cent rounds up", marks=p0),
        pytest.param([line(10_000_000, 1)], 9_000_000, id="largest price"),
    ],
)
def test_total(api: OrdersClient, lines: list[object], expected_cents: int) -> None:
    response = api.total(*lines)

    assert response.status_code == 200
    assert response.json() == {"total_cents": expected_cents}
    assert_matches_contract(response)


@pytest.mark.parametrize(
    "lines",
    [
        pytest.param([], id="empty order", marks=p1),
        pytest.param([line(100, 0)], id="quantity zero", marks=p1),
        pytest.param([line(100, 1_000)], id="quantity too large"),
        pytest.param([line(-1, 1)], id="price negative", marks=p1),
        pytest.param([line(10.5, 1)], id="fractional cents"),
        pytest.param([line("100", 1)], id="text price"),
        pytest.param([{"unit_price_cents": 100}], id="missing quantity"),
    ],
)
def test_bad_order_returns_400(api: OrdersClient, lines: list[object]) -> None:
    response = api.total(*lines)

    assert response.status_code == 400
    assert_matches_contract(response)


def test_unknown_order_returns_404(api: OrdersClient) -> None:
    response = api.order(999_999)

    assert response.status_code == 404
    assert_matches_contract(response)
