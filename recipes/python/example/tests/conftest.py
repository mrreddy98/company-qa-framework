"""Copies the priority marker into the test name in the JUnit report, for the QA gate.

@pytest.mark.p0 on test_total is reported as "test_total[P0]".
"""

from collections.abc import Generator
from typing import Any

import pytest

LABELS = {"p0": "[P0]", "p1": "[P1]", "flaky": "[flaky]"}


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item) -> Generator[None, Any, Any]:
    report = yield
    # Only when writing a report, so that `pytest --lf` still finds tests by their real name.
    if item.config.getoption("xmlpath"):
        report.nodeid += "".join(
            label for marker, label in LABELS.items() if item.get_closest_marker(marker)
        )
    return report
