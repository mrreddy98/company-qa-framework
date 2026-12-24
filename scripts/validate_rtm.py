#!/usr/bin/env python3
"""Audit the Requirements Traceability Matrix (`manual_qa/rtm_template.csv`).

Checks:
- Required columns exist
- Unique, non-empty `req_id` values
- Valid priority (`P0`, `P1`, `P2`, `P3`)
- Every P0/P1 requirement has an `automated_test_path`
- Every referenced `automated_test_path` exists on disk
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RTM_PATH = ROOT / "manual_qa" / "rtm_template.csv"

REQUIRED_COLUMNS: tuple[str, ...] = (
    "req_id",
    "app",
    "requirement_summary",
    "priority",
    "manual_case_ids",
    "automated_test_path",
    "defect_issue",
    "coverage_status",
)
VALID_PRIORITIES: frozenset[str] = frozenset({"P0", "P1", "P2", "P3"})


def validate_rtm(rtm_path: Path, repo_root: Path = ROOT) -> tuple[int, list[str]]:
    """Validate an RTM CSV file and return `(row_count, errors)`."""
    if not rtm_path.exists():
        return 0, [f"RTM file not found: {rtm_path}"]

    errors: list[str] = []
    with rtm_path.open(mode="r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        for col in REQUIRED_COLUMNS:
            if col not in fieldnames:
                errors.append(f"Missing required column: '{col}'")
        if errors:
            return 0, errors

        rows = list(reader)

    if not rows:
        return 0, ["RTM file contains no requirement rows"]

    seen_ids: dict[str, int] = {}
    for idx, row in enumerate(rows, start=1):
        req_id = (row.get("req_id") or "").strip()
        priority = (row.get("priority") or "").strip().upper()
        auto_path = (row.get("automated_test_path") or "").strip()

        if not req_id:
            errors.append(f"Row {idx}: empty req_id")
        elif req_id in seen_ids:
            errors.append(
                f"Row {idx}: duplicate req_id '{req_id}' (first at row {seen_ids[req_id]})"
            )
        else:
            seen_ids[req_id] = idx

        if priority not in VALID_PRIORITIES:
            errors.append(f"Row {idx} ({req_id or '?'}): invalid priority '{priority}'")

        if priority in {"P0", "P1"} and not auto_path:
            errors.append(
                f"Row {idx} ({req_id or '?'}): {priority} requirement missing automated_test_path"
            )

        if auto_path:
            candidate = repo_root / auto_path.split("::", 1)[0]
            if not candidate.exists():
                errors.append(
                    f"Row {idx} ({req_id or '?'}): automated_test_path does not exist: {auto_path}"
                )

    return len(rows), errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate an RTM CSV file.")
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_RTM_PATH,
        help="Path to RTM CSV file (default: manual_qa/rtm_template.csv).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=ROOT,
        help="Repository root used to resolve automated_test_path entries.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    row_count, errors = validate_rtm(args.file, repo_root=args.root)
    if errors:
        print(f"RTM VALIDATION FAILED ({args.file}): {len(errors)} error(s)", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"RTM OK: {args.file} ({row_count} requirement(s) verified)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
