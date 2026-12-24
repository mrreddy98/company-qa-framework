"""Clean Playwright-Python LoginPage Page Object template.

Follows best practices:
- Accessible semantic locators (`get_by_label`, `get_by_role`) instead of brittle XPaths.
- Fluent chaining returning self or next Page Object.
- Zero hardcoded URLs or credentials.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import allure

from core.ui.base_page import BasePage

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page


class LoginPage(BasePage):
    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url=base_url)
        self._email_input: Locator = page.get_by_label("Email")
        self._password_input: Locator = page.get_by_label("Password")
        self._submit_btn: Locator = page.get_by_role("button", name="Sign in")
        self._error_banner: Locator = page.get_by_role("alert")

    @allure.step("Open login page")
    def open(self) -> LoginPage:
        self.goto("/login")
        return self

    @allure.step("Submit credentials for {email}")
    def login(self, email: str, password: str) -> LoginPage:
        self._email_input.fill(email)
        self._password_input.fill(password)
        self._submit_btn.click()
        return self

    @property
    def error_banner(self) -> Locator:
        return self._error_banner
