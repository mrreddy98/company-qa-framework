"""In production, run only the tests that were marked safe for it."""

from __future__ import annotations

import pytest

from core.config import FrameworkSettings
from core.environments import get_environment


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    try:
        environment = get_environment(FrameworkSettings().qa_env)
    except ValueError as exc:
        raise pytest.UsageError(str(exc)) from exc
    marker = environment.only_tests_marked
    if marker is None:
        return
    dropped = [item for item in items if item.get_closest_marker(marker) is None]
    if dropped:
        config.hook.pytest_deselected(items=dropped)
        items[:] = [item for item in items if item.get_closest_marker(marker)]
