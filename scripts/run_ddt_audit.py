"""Standalone DDT Audit Runner CLI.

Reads a 21-column CSV matrix, builds a styled input Excel workbook, executes the
target suite, captures Expected vs Actual diffs + UTC timestamps + latency, and
writes both `test_results.csv` and a color-coded 2-tab `test_results.xlsx`.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.assertions.base import compute_field_diffs  # noqa: E402
from core.ddt.loader import load_csv_cases  # noqa: E402
from core.ddt.reporter import (  # noqa: E402
    utc_timestamp,
    write_input_xlsx,
    write_results_csv,
    write_results_xlsx,
)
from core.fakers import round_money  # noqa: E402
from examples.sample_checkout import process_checkout  # noqa: E402

HEADERS = [
    "test_id",
    "req_id",
    "category",
    "technique",
    "priority",
    "description",
    "username",
    "email",
    "age",
    "order_amount",
    "promo_code",
    "expected_status",
    "expected_total",
    "expected_error",
    "actual_status",
    "actual_total",
    "actual_error",
    "result",
    "diff_notes",
    "executed_at",
    "duration_ms",
]

RULES = [
    ("Raw Input Columns", "Keep raw strings intact (including whitespace, Unicode, SQLi, XSS)."),
    (
        "Expected Columns",
        "Declared BEFORE execution from PRD/spec — never copied blindly from SUT.",
    ),
    ("Promo SAVE10", "10% discount, case-insensitive, Decimal ROUND_HALF_UP to 2 decimals."),
    ("Promo FLAT50", "50.00 off when order_amount >= 500.00 (inclusive boundary)."),
    ("Age Rule", "Integer between 18 and 120 inclusive."),
    ("Priority Scale", "P0 = Blocker | P1 = Critical | P2 = Medium | P3 = Low."),
]


def main() -> int:
    input_csv = ROOT / "examples" / "data" / "test_cases.csv"
    reports_dir = ROOT / "reports" / "ddt"
    input_xlsx = reports_dir / "test_cases_styled.xlsx"
    output_csv = reports_dir / "test_results.csv"
    output_xlsx = reports_dir / "test_results.xlsx"

    rows = load_csv_cases(input_csv)
    write_input_xlsx(rows, HEADERS, input_xlsx, rules=RULES)

    executed: list[dict[str, str]] = []
    for row in rows:
        t0 = time.perf_counter()
        actual = process_checkout(
            row["username"], row["email"], row["age"], row["order_amount"], row["promo_code"]
        )
        duration_ms = (time.perf_counter() - t0) * 1000

        exp_total = (
            f"{round_money(row['expected_total']):.2f}" if row["expected_total"].strip() else ""
        )
        act_total = f"{actual.total:.2f}" if actual.total is not None else ""

        diffs = compute_field_diffs(
            expected={
                "status": row["expected_status"].strip(),
                "total": exp_total,
                "error": row["expected_error"].strip(),
            },
            actual={
                "status": actual.status,
                "total": act_total,
                "error": actual.error,
            },
        )
        enriched = {h: row.get(h, "") for h in HEADERS}
        enriched.update(
            {
                "actual_status": actual.status,
                "actual_total": act_total,
                "actual_error": actual.error,
                "result": "PASS" if not diffs else "FAIL",
                "diff_notes": " | ".join(diffs) if diffs else "Exact match",
                "executed_at": utc_timestamp(),
                "duration_ms": f"{duration_ms:.3f}",
            }
        )
        executed.append(enriched)

    write_results_csv(executed, HEADERS, output_csv)
    write_results_xlsx(executed, HEADERS, output_xlsx)

    passed = sum(1 for r in executed if r["result"] == "PASS")
    failed = len(executed) - passed
    rate = passed / len(executed) * 100
    print(f"Total: {len(executed)} | PASS: {passed} | FAIL: {failed} | Pass Rate: {rate:.1f}%")
    print(f"Wrote: {input_xlsx}")
    print(f"Wrote: {output_csv}")
    print(f"Wrote: {output_xlsx}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
