"""Client for the stock service, another team's API that we do not control."""

import os
from collections.abc import Iterator

import httpx2


class StockUnavailable(Exception):
    """The stock service was too slow, unreachable or returned an error."""


def get_stock_client() -> Iterator[httpx2.Client]:
    # Always set a timeout. Without one, a slow dependency makes our API hang as well.
    with httpx2.Client(base_url=os.environ["STOCK_API_URL"], timeout=2.0) as client:
        yield client


def units_in_stock(client: httpx2.Client, sku: str) -> int:
    try:
        response = client.get(f"/stock/{sku}")
        response.raise_for_status()
    except httpx2.HTTPError as error:
        raise StockUnavailable from error
    return int(response.json()["units"])
