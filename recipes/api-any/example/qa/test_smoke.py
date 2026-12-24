"""Quick read-only checks. They run after every deploy, including in production."""

import pytest
from orders_client import OrdersClient, assert_matches_contract

pytestmark = [pytest.mark.api, pytest.mark.prod_safe, pytest.mark.p0]


def test_api_is_ready(api: OrdersClient) -> None:
    assert api.ready().status_code == 200


def test_can_read_the_test_accounts_order(api: OrdersClient) -> None:
    response = api.order(1)  # belongs to the test account, never to a customer

    assert response.status_code == 200
    assert_matches_contract(response)
