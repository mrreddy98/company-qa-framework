"""Blueprint Playwright POM E2E test showing semantic locators & zero sleeps."""

import pytest

from apps._template.pages.login_page import LoginPage
from core.config import FrameworkSettings


@pytest.mark.e2e
@pytest.mark.smoke
def test_login_invalid_credentials(
    settings: FrameworkSettings, request: pytest.FixtureRequest
) -> None:
    if not settings.app_web:
        pytest.skip("Set APP_WEB__URL in .env to run template E2E test against a live web app")

    page = request.getfixturevalue("traced_page")
    login_page = LoginPage(page, base_url=settings.app_web.base_url).open()
    login_page.login("invalid@example.com", "wrong-password-123")
    login_page.expect_visible(login_page.error_banner)
