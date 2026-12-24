"""Accessibility (WCAG) audit helper integrating `axe-core` when available."""

from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from playwright.sync_api import Page

DEFAULT_WCAG_TAGS: tuple[str, ...] = ("wcag2a", "wcag2aa", "wcag21aa")
DEFAULT_FAIL_IMPACTS: frozenset[str] = frozenset({"critical", "serious"})


@dataclass(frozen=True)
class AxeViolation:
    id: str
    impact: str
    description: str
    help_url: str
    nodes: tuple[str, ...] = ()


@dataclass
class A11yReport:
    url: str
    violations: list[AxeViolation] = field(default_factory=list)

    def blocking_violations(
        self, fail_on_impacts: frozenset[str] = DEFAULT_FAIL_IMPACTS
    ) -> list[AxeViolation]:
        return [v for v in self.violations if v.impact.lower() in fail_on_impacts]


def parse_axe_results(raw: dict[str, Any], url: str = "") -> A11yReport:
    """Convert raw axe-core JSON output into a structured `A11yReport`."""
    violations: list[AxeViolation] = []
    for item in raw.get("violations", []):
        node_targets = tuple(
            " ".join(str(t) for t in node.get("target", [])) for node in item.get("nodes", [])
        )
        violations.append(
            AxeViolation(
                id=str(item.get("id", "unknown")),
                impact=str(item.get("impact") or "minor"),
                description=str(item.get("description", "")),
                help_url=str(item.get("helpUrl", "")),
                nodes=node_targets,
            )
        )
    return A11yReport(url=url, violations=violations)


def format_violations(violations: list[AxeViolation]) -> str:
    """Format WCAG violations cleanly for CI failure output and Allure attachments."""
    if not violations:
        return "No accessibility violations detected."
    lines: list[str] = []
    for v in violations:
        targets = ", ".join(v.nodes[:5]) if v.nodes else "<page>"
        extra = f" (+{len(v.nodes) - 5} more)" if len(v.nodes) > 5 else ""
        lines.append(
            f"[{v.impact.upper()}] {v.id}: {v.description} | "
            f"Targets: {targets}{extra} | Ref: {v.help_url}"
        )
    return "\n".join(lines)


def _load_axe_class() -> Any | None:
    """Return `Axe` class from `axe-playwright-python` if installed, else `None`."""
    try:
        mod = importlib.import_module("axe_playwright_python.sync_playwright")
        return getattr(mod, "Axe", None)
    except ImportError:
        return None


def run_a11y_audit(
    page: Page,
    *,
    tags: tuple[str, ...] = DEFAULT_WCAG_TAGS,
    fail_on_impacts: frozenset[str] = DEFAULT_FAIL_IMPACTS,
    skip_if_missing: bool = True,
    assert_clean: bool = True,
) -> A11yReport:
    """Run an axe-core WCAG scan on the active Playwright page.

    Skips gracefully in headless CI when `axe-playwright-python` is not installed.
    """
    axe_cls = _load_axe_class()
    if axe_cls is None:
        if skip_if_missing:
            pytest.skip("axe-playwright-python is not installed; skipping a11y audit.")
        raise RuntimeError(
            "axe-playwright-python is required for accessibility audits "
            "(install via `pip install axe-playwright-python`)."
        )

    axe = axe_cls()
    options = {"runOnly": {"type": "tag", "values": list(tags)}}
    raw_result = axe.run(page, options=options)
    raw_dict = raw_result.response if hasattr(raw_result, "response") else raw_result
    report = parse_axe_results(raw_dict, url=str(getattr(page, "url", "")))

    if assert_clean:
        blocking = report.blocking_violations(fail_on_impacts=fail_on_impacts)
        assert not blocking, (
            f"WCAG accessibility check failed on {report.url or '<page>'} "
            f"({len(blocking)} blocking violation(s)):\n{format_violations(blocking)}"
        )
    return report
