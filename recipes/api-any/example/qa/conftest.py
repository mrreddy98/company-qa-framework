"""Connects the tests to the API at APP_API__URL and adds [P0], [P1] and [flaky] to the report."""

from collections.abc import Generator, Iterator
from typing import Any

import pytest
from orders_client import OrdersClient

from core.config import FrameworkSettings
from core.http.base_client import create_http_client

LABELS = {"p0": "[P0]", "p1": "[P1]", "flaky": "[flaky]"}


@pytest.fixture(scope="session")
def api() -> Iterator[OrdersClient]:
    settings = FrameworkSettings()
    if settings.app_api is None:
        pytest.fail("Set APP_API__URL to the API under test, e.g. http://127.0.0.1:8099")
    # When QA_ENV=prod this client refuses to send POST, PUT, PATCH and DELETE.
    with OrdersClient(create_http_client(settings.app_api)) as client:
        yield client


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> Generator[None, Any, Any]:
    report = yield
    # Only when writing a report, so that `pytest --lf` still finds tests by their real name.
    if item.config.getoption("xmlpath"):
        report.nodeid += "".join(
            label for marker, label in LABELS.items() if item.get_closest_marker(marker)
        )
    return report
