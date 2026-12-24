"""Blueprint WCAG accessibility test using Playwright + `core.ui.a11y`."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from core.ui.a11y import run_a11y_audit

if TYPE_CHECKING:
    from playwright.sync_api import Page


@pytest.mark.e2e
@pytest.mark.a11y
def test_login_page_meets_wcag_aa(page: Page, app_web_url: str) -> None:
    page.goto(f"{app_web_url}/login", wait_until="domcontentloaded")
    run_a11y_audit(page, skip_if_missing=True)
