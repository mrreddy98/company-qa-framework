"""Lightweight visual snapshot comparison helper (pure-Python safe).

Uses SHA-256 byte-hash baseline matching by default so it never crashes when
Pillow is absent in lightweight CI containers. Saves `.actual.png` artifacts
automatically on mismatch for triage.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from playwright.sync_api import Page


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@dataclass(frozen=True)
class VisualDiffResult:
    matched: bool
    baseline_path: Path
    actual_hash: str
    baseline_hash: str | None
    artifact_path: Path | None = None
    reason: str = ""


def compare_bytes_baseline(
    actual_bytes: bytes,
    baseline_path: str | Path,
    *,
    update_baseline: bool = False,
    diff_dir: str | Path | None = None,
) -> VisualDiffResult:
    """Compare raw screenshot bytes against a stored baseline image file."""
    baseline = Path(baseline_path)
    actual_hash = sha256_hex(actual_bytes)

    if update_baseline or not baseline.exists():
        baseline.parent.mkdir(parents=True, exist_ok=True)
        baseline.write_bytes(actual_bytes)
        reason = "Baseline created/updated" if update_baseline else "Baseline initialized"
        return VisualDiffResult(
            matched=True,
            baseline_path=baseline,
            actual_hash=actual_hash,
            baseline_hash=actual_hash,
            reason=reason,
        )

    baseline_bytes = baseline.read_bytes()
    baseline_hash = sha256_hex(baseline_bytes)
    if actual_hash == baseline_hash:
        return VisualDiffResult(
            matched=True,
            baseline_path=baseline,
            actual_hash=actual_hash,
            baseline_hash=baseline_hash,
            reason="Exact SHA-256 match",
        )

    out_dir = Path(diff_dir) if diff_dir is not None else baseline.parent / "diffs"
    out_dir.mkdir(parents=True, exist_ok=True)
    artifact = out_dir / f"{baseline.stem}.actual{baseline.suffix}"
    artifact.write_bytes(actual_bytes)
    return VisualDiffResult(
        matched=False,
        baseline_path=baseline,
        actual_hash=actual_hash,
        baseline_hash=baseline_hash,
        artifact_path=artifact,
        reason=(
            f"Visual snapshot mismatch: baseline={baseline_hash[:12]} "
            f"actual={actual_hash[:12]} (saved {artifact})"
        ),
    )


def assert_visual_match(
    page: Page,
    baseline_path: str | Path,
    *,
    full_page: bool = True,
    update_baseline: bool = False,
    diff_dir: str | Path | None = None,
) -> VisualDiffResult:
    """Capture a Playwright page screenshot and assert it matches the baseline."""
    actual_bytes: bytes = page.screenshot(full_page=full_page)
    result = compare_bytes_baseline(
        actual_bytes,
        baseline_path,
        update_baseline=update_baseline,
        diff_dir=diff_dir,
    )
    assert result.matched, result.reason
    return result
