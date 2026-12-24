"""Offline self-tests for `core.ui.components`, `core.ui.a11y`, and `core.ui.visual`."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from core.ui import a11y
from core.ui.components import (
    ModalComponent,
    PaginationComponent,
    TableComponent,
    ToastComponent,
)
from core.ui.visual import assert_visual_match, compare_bytes_baseline


@pytest.mark.core
def test_ui_components_use_semantic_locators() -> None:
    page = MagicMock()
    modal = ModalComponent(page, title="Confirm Delete")
    page.get_by_role.assert_called_with("dialog", name="Confirm Delete")
    modal.confirm("Delete")
    modal.root.get_by_role.assert_called_with("button", name="Delete")

    table = TableComponent(page, name="Orders")
    assert table.body_rows is not None
    assert table.header_cells is not None
    table.root.get_by_role.assert_called_with("columnheader")

    toast = ToastComponent(page)
    assert toast.root is not None

    pager = PaginationComponent(page, label="Orders Pagination")
    pager.go_to_page(2)
    pager.root.get_by_role.assert_called_with("button", name="2", exact=True)


@pytest.mark.core
def test_a11y_formatting_and_graceful_skip(monkeypatch: pytest.MonkeyPatch) -> None:
    report = a11y.parse_axe_results(
        {
            "violations": [
                {
                    "id": "color-contrast",
                    "impact": "serious",
                    "description": "Insufficient color contrast",
                    "helpUrl": "https://dequeuniversity.com/rules/axe/4.10/color-contrast",
                    "nodes": [{"target": ["#submit-btn"]}],
                },
                {
                    "id": "region",
                    "impact": "moderate",
                    "description": "Content should be in landmark",
                    "helpUrl": "https://dequeuniversity.com/rules/axe/4.10/region",
                    "nodes": [{"target": ["main"]}],
                },
            ]
        },
        url="https://app.example.com/login",
    )
    blocking = report.blocking_violations()
    assert len(blocking) == 1
    formatted = a11y.format_violations(blocking)
    assert "[SERIOUS] color-contrast" in formatted
    assert "#submit-btn" in formatted

    monkeypatch.setattr(a11y, "_load_axe_class", lambda: None)
    with pytest.raises(pytest.skip.Exception):
        a11y.run_a11y_audit(MagicMock(), skip_if_missing=True)


@pytest.mark.core
def test_visual_baseline_create_match_and_diff_artifact(tmp_path: Path) -> None:
    baseline = tmp_path / "baselines" / "home.png"
    diff_dir = tmp_path / "diffs"

    created = compare_bytes_baseline(b"png-v1", baseline, diff_dir=diff_dir)
    assert created.matched
    assert baseline.exists()

    matched = compare_bytes_baseline(b"png-v1", baseline, diff_dir=diff_dir)
    assert matched.matched

    mismatch = compare_bytes_baseline(b"png-v2", baseline, diff_dir=diff_dir)
    assert not mismatch.matched
    assert mismatch.artifact_path is not None
    assert mismatch.artifact_path.read_bytes() == b"png-v2"

    fake_page = MagicMock()
    fake_page.screenshot.return_value = b"png-v1"
    res = assert_visual_match(fake_page, baseline, diff_dir=diff_dir)
    assert res.matched
