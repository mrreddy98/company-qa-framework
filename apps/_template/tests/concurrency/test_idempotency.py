"""Blueprint concurrency/idempotency test using ThreadPoolExecutor."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pytest

from apps._template.client import TemplateAppClient
from apps._template.routes import APIRoutes


@pytest.mark.api
@pytest.mark.concurrency
def test_concurrent_reads_are_consistent_and_idempotent(
    template_client: TemplateAppClient,
) -> None:
    workers = 5

    def _call(_: int) -> int:
        response = template_client.get(APIRoutes.HEALTH)
        return response.status_code

    with ThreadPoolExecutor(max_workers=workers) as pool:
        statuses = list(pool.map(_call, range(workers)))

    assert all(code == 200 for code in statuses), f"Non-200 status observed: {statuses}"
