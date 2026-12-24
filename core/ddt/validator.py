"""Pre-execution validator for CSV/XLSX DDT test-case matrices.

Catches bad test data before CI spends time executing suites:
- Missing required columns (`test_id`, `priority`, etc.)
- Empty or duplicate `test_id` values
- Invalid priority values (must be `P0`, `P1`, `P2`, or `P3`)
- Rows missing any non-empty `expected_*` column
- PII-like patterns (US SSN format or Luhn-valid credit card numbers)
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from core.ddt.loader import load_csv_cases, load_xlsx_cases

DEFAULT_REQUIRED_COLUMNS: tuple[str, ...] = (
    "test_id",
    "category",
    "priority",
    "description",
)
VALID_PRIORITIES: frozenset[str] = frozenset({"P0", "P1", "P2", "P3"})

_SSN_RE = re.compile(r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b")
_CARD_CANDIDATE_RE = re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")


def _passes_luhn(digits: str) -> bool:
    if not digits.isdigit() or not (13 <= len(digits) <= 19):
        return False
    total = 0
    reverse_digits = digits[::-1]
    for idx, ch in enumerate(reverse_digits):
        n = int(ch)
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def _detect_pii_kind(value: str) -> str | None:
    if _SSN_RE.search(value):
        return "SSN-like pattern"
    for match in _CARD_CANDIDATE_RE.finditer(value):
        digits = re.sub(r"[ -]", "", match.group(0))
        if _passes_luhn(digits):
            return "Luhn-valid card number"
    return None


@dataclass(frozen=True)
class DDTValidationIssue:
    severity: str  # "error" | "warning"
    row_index: int | None
    field: str
    message: str


@dataclass
class DDTValidationReport:
    source: str
    row_count: int
    issues: list[DDTValidationIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[DDTValidationIssue]:
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[DDTValidationIssue]:
        return [i for i in self.issues if i.severity == "warning"]

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_ddt_rows(
    rows: Sequence[dict[str, Any]],
    *,
    source: str = "<memory>",
    required_columns: Iterable[str] = DEFAULT_REQUIRED_COLUMNS,
    fail_on_pii: bool = True,
) -> DDTValidationReport:
    """Validate loaded DDT rows against schema, integrity, and synthetic-data rules."""
    report = DDTValidationReport(source=source, row_count=len(rows))
    if not rows:
        report.issues.append(
            DDTValidationIssue("error", None, "<file>", "DDT dataset contains no test rows")
        )
        return report

    columns = set(rows[0].keys())
    for col in required_columns:
        if col not in columns:
            report.issues.append(
                DDTValidationIssue("error", None, col, f"Missing required column '{col}'")
            )

    expected_cols = [c for c in columns if c.startswith("expected_")]
    if not expected_cols:
        report.issues.append(
            DDTValidationIssue(
                "error", None, "expected_*", "Dataset must contain at least one expected_* column"
            )
        )

    seen_ids: dict[str, int] = {}
    for row_idx, row in enumerate(rows, start=1):
        raw_id = str(row.get("test_id", "")).strip()
        if not raw_id:
            report.issues.append(DDTValidationIssue("error", row_idx, "test_id", "Empty test_id"))
        elif raw_id in seen_ids:
            report.issues.append(
                DDTValidationIssue(
                    "error",
                    row_idx,
                    "test_id",
                    f"Duplicate test_id '{raw_id}' (first seen at row {seen_ids[raw_id]})",
                )
            )
        else:
            seen_ids[raw_id] = row_idx

        if "priority" in columns:
            priority = str(row.get("priority", "")).strip().upper()
            if priority not in VALID_PRIORITIES:
                report.issues.append(
                    DDTValidationIssue(
                        "error",
                        row_idx,
                        "priority",
                        f"Invalid priority '{priority}'; expected one of P0, P1, P2, P3",
                    )
                )

        if expected_cols and not any(str(row.get(col, "")).strip() for col in expected_cols):
            report.issues.append(
                DDTValidationIssue(
                    "error",
                    row_idx,
                    "expected_*",
                    f"Row '{raw_id or row_idx}' has no expected_* assertion value",
                )
            )

        pii_severity = "error" if fail_on_pii else "warning"
        for col_name, value in row.items():
            if value is None:
                continue
            pii_kind = _detect_pii_kind(str(value))
            if pii_kind:
                report.issues.append(
                    DDTValidationIssue(
                        pii_severity,
                        row_idx,
                        col_name,
                        f"Potential PII detected ({pii_kind}) in column '{col_name}'",
                    )
                )

    return report


def validate_ddt_file(
    path: str | Path,
    *,
    sheet_name: str = "Test_Cases",
    required_columns: Iterable[str] = DEFAULT_REQUIRED_COLUMNS,
    fail_on_pii: bool = True,
) -> DDTValidationReport:
    """Load and validate a CSV or XLSX DDT file."""
    file_path = Path(path)
    if file_path.suffix.lower() == ".csv":
        rows = load_csv_cases(file_path)
    elif file_path.suffix.lower() in (".xlsx", ".xlsm"):
        rows = load_xlsx_cases(file_path, sheet_name=sheet_name)
    else:
        raise ValueError(f"Unsupported DDT file format: {file_path.suffix!r}")

    return validate_ddt_rows(
        rows,
        source=str(file_path),
        required_columns=required_columns,
        fail_on_pii=fail_on_pii,
    )
