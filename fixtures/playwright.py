"""Reusable Playwright fixtures with automatic screenshot + trace capture on failure."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import allure
import pytest

from core.config import FrameworkSettings
from core.environments import READ_ONLY_METHODS, get_environment


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Any:
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


@pytest.fixture
def ui_context_options(settings: FrameworkSettings) -> dict[str, Any]:
    return {
        "viewport": {
            "width": settings.pw_viewport_width,
            "height": settings.pw_viewport_height,
        },
        "ignore_https_errors": settings.qa_env == "local",
    }


@pytest.fixture
def traced_page(
    request: pytest.FixtureRequest,
    context: Any,
    settings: FrameworkSettings,
) -> Any:
    """Wrap a Playwright page with tracing & failure screenshot attached to Allure."""
    if settings.pw_trace_on_failure:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)

    if not get_environment(settings.qa_env).writes:
        # Production is read-only: stop the browser from sending anything that changes data.
        context.route(
            "**/*",
            lambda route: (
                route.continue_()
                if route.request.method in READ_ONLY_METHODS
                else route.abort("blockedbyclient")
            ),
        )

    page = context.new_page()
    yield page

    failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed
    artifacts_dir = Path(settings.qa_artifacts_dir)
    safe_name = request.node.name.replace("/", "_").replace(" ", "_")

    if failed and settings.pw_screenshot_on_failure:
        shot_path = artifacts_dir / "screenshots" / f"{safe_name}.png"
        shot_path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(shot_path), full_page=True)
        allure.attach.file(
            str(shot_path), name=f"{safe_name}.png", attachment_type=allure.attachment_type.PNG
        )

    if settings.pw_trace_on_failure:
        if failed:
            trace_path = artifacts_dir / "traces" / f"{safe_name}.zip"
            trace_path.parent.mkdir(parents=True, exist_ok=True)
            context.tracing.stop(path=str(trace_path))
            allure.attach.file(str(trace_path), name=f"{safe_name}-trace.zip")
        else:
            context.tracing.stop()

    page.close()
