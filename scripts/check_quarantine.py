#!/usr/bin/env python3
"""Check flaky-test quarantine JSON registry against the 5-business-day SLA."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.quarantine import (  # noqa: E402
    DEFAULT_MAX_BUSINESS_DAYS,
    find_expired_entries,
    load_quarantine_registry,
)

DEFAULT_REGISTRY_PATH = ROOT / "quarantine.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate quarantine.json and fail if any test exceeds its SLA."
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_REGISTRY_PATH,
        help="Path to quarantine JSON file (default: quarantine.json).",
    )
    parser.add_argument(
        "--as-of",
        type=date.fromisoformat,
        default=None,
        help="Override evaluation date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--max-business-days",
        type=int,
        default=DEFAULT_MAX_BUSINESS_DAYS,
        help=(
            "Maximum allowed quarantine SLA in business days "
            f"(default: {DEFAULT_MAX_BUSINESS_DAYS})."
        ),
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        entries = load_quarantine_registry(args.file, missing_ok=True)
    except ValueError as exc:
        print(f"ERROR: Invalid quarantine registry {args.file}: {exc}", file=sys.stderr)
        return 1

    if not entries:
        print(f"QUARANTINE OK: no quarantined tests found ({args.file})")
        return 0

    violations = find_expired_entries(
        entries,
        as_of=args.as_of,
        max_business_days=args.max_business_days,
    )
    if violations:
        print(
            f"QUARANTINE SLA FAILED: {len(violations)} expired entr(ies) in {args.file}",
            file=sys.stderr,
        )
        for v in violations:
            joined = "; ".join(v.reasons)
            print(f"  - {v.entry.test_id} (owner={v.entry.owner}): {joined}", file=sys.stderr)
        return 1

    print(
        f"QUARANTINE OK: {len(entries)} active quarantined test(s) within "
        f"{args.max_business_days}-business-day SLA"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
