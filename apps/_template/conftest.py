"""App-level pytest fixtures for the template application.

Follows API-first setup/teardown hygiene:
- Create prerequisites via HTTP API (fast, deterministic), never by clicking UI forms.
- Track created resource IDs and tear them down in reverse order after each test.
- Skip live-target tests cleanly when `APP_API__URL` / `APP_WEB__URL` are unset.
"""

from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

from apps._template.client import TemplateAppClient, build_template_client
from core.config import HTTPClientConfig


@pytest.fixture(scope="session")
def app_api_url() -> str:
    url = os.getenv("APP_API__URL", "").strip()
    if not url:
        pytest.skip("APP_API__URL is not configured; skipping live API template test.")
    return url.rstrip("/")


@pytest.fixture(scope="session")
def app_web_url() -> str:
    url = os.getenv("APP_WEB__URL", "").strip()
    if not url:
        pytest.skip("APP_WEB__URL is not configured; skipping live E2E/A11y template test.")
    return url.rstrip("/")


@pytest.fixture
def template_client(app_api_url: str) -> Iterator[TemplateAppClient]:
    """Yield a typed `TemplateAppClient` connected to the configured target URL."""
    config = HTTPClientConfig(url=app_api_url)
    client = build_template_client(config)
    try:
        yield client
    finally:
        client.close()


@pytest.fixture
def created_resource_ids(template_client: TemplateAppClient) -> Iterator[list[str | int]]:
    """Example API-first cleanup fixture: append IDs during test, delete on teardown."""
    ids: list[str | int] = []
    yield ids
    for resource_id in reversed(ids):
        template_client.delete_resource_api(resource_id)
