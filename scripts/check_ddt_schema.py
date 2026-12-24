#!/usr/bin/env python3
"""Validate DDT CSV/XLSX matrices via `core.ddt.validator`.

Defaults to validating:
- `examples/data/test_cases.csv`
- `apps/_template/data/sample_cases.csv`
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.ddt.validator import validate_ddt_file  # noqa: E402

DEFAULT_FILES: tuple[Path, ...] = (
    ROOT / "examples" / "data" / "test_cases.csv",
    ROOT / "apps" / "_template" / "data" / "sample_cases.csv",
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate DDT CSV/XLSX files for schema, unique IDs, priorities, and PII."
    )
    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        help="Optional DDT CSV/XLSX paths to validate.",
    )
    parser.add_argument(
        "--allow-pii-warnings",
        action="store_true",
        help="Downgrade PII-like pattern findings from errors to warnings.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    targets = tuple(args.files) if args.files else DEFAULT_FILES
    fail_on_pii = not args.allow_pii_warnings

    any_failed = False
    for path in targets:
        if not path.exists():
            print(f"ERROR: DDT file not found: {path}", file=sys.stderr)
            any_failed = True
            continue
        report = validate_ddt_file(path, fail_on_pii=fail_on_pii)
        if report.warnings:
            for warn in report.warnings:
                loc = f"row {warn.row_index}" if warn.row_index is not None else "file"
                print(f"WARN  [{path}] {loc} ({warn.field}): {warn.message}")
        if not report.is_valid:
            any_failed = True
            print(
                f"FAIL  [{path}]: {len(report.errors)} error(s) across {report.row_count} row(s)",
                file=sys.stderr,
            )
            for err in report.errors:
                loc = f"row {err.row_index}" if err.row_index is not None else "file"
                print(f"  - {loc} ({err.field}): {err.message}", file=sys.stderr)
        else:
            print(f"OK    [{path}]: {report.row_count} row(s) valid")

    return 1 if any_failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
