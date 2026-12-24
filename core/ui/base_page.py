"""BasePage for Playwright-Python Page Object Model (POM) suites.

Enforces senior UI automation hygiene:
- Zero blind sleeps (use Playwright auto-waiting `expect(...)`)
- Prefer semantic accessible locators (`get_by_role`, `get_by_label`, `get_by_test_id`)
- Typed methods + Allure steps + failure screenshot helper
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import allure

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page


class BasePage:
    """Shared foundation for all application Page Objects."""

    def __init__(self, page: Page, base_url: str = ""):
        self.page = page
        self.base_url = base_url.rstrip("/")

    @allure.step("Navigate to {path}")
    def goto(self, path: str = "/") -> None:
        target = f"{self.base_url}{path}" if path.startswith("/") and self.base_url else path
        self.page.goto(target, wait_until="domcontentloaded")

    @allure.step("Expect element visible")
    def expect_visible(self, locator: Locator, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(locator).to_be_visible(timeout=timeout_ms)

    @allure.step("Expect text {text!r}")
    def expect_text(self, locator: Locator, text: str, timeout_ms: int = 10_000) -> None:
        from playwright.sync_api import expect

        expect(locator).to_have_text(text, timeout=timeout_ms)

    @allure.step("Expect no horizontal overflow at width {max_width}px")
    def expect_no_horizontal_overflow(self, max_width: int) -> None:
        scroll_width: int = self.page.evaluate("() => document.documentElement.scrollWidth")
        assert scroll_width <= max_width, (
            f"Horizontal overflow detected. Expected scrollWidth <= {max_width}, got {scroll_width}"
        )

    def screenshot(self, path: str | Path, full_page: bool = False) -> Path:
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self.page.screenshot(path=str(out), full_page=full_page)
        return out

    def wait_for_api_response(self, url_substring: str, status: int | None = None) -> Any:
        """Deterministic wait for a matching network response (no sleep!)."""

        def _predicate(response: Any) -> bool:
            matches_url = url_substring in response.url
            matches_status = status is None or response.status == status
            return matches_url and matches_status

        return self.page.expect_response(_predicate)
