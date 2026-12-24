"""Audit-ready CSV and color-coded Excel (XLSX) execution report generator.

Produces the 2-tab Senior SDET Audit Workbook:
  1. `Summary_Dashboard` — KPIs, pass rate, category breakdown, and failed-defect list.
  2. `Execution_Results` — Full Expected vs Actual matrix with exact diff notes, UTC timestamp,
     and latency (`duration_ms`).
"""

from __future__ import annotations

import csv
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

NAVY_FILL = PatternFill("solid", fgColor="0F172A")
INDIGO_FILL = PatternFill("solid", fgColor="4F46E5")
EXPECTED_FILL = PatternFill("solid", fgColor="065F46")
PASS_FILL = PatternFill("solid", fgColor="DCFCE7")
FAIL_FILL = PatternFill("solid", fgColor="FEE2E2")
ZEBRA_FILL = PatternFill("solid", fgColor="F8FAFC")
RED_FILL = PatternFill("solid", fgColor="991B1B")

HDR_FONT = Font(color="FFFFFF", bold=True, size=9)
PASS_FONT = Font(color="166534", bold=True, size=9)
FAIL_FONT = Font(color="991B1B", bold=True, size=9)
BODY_FONT = Font(color="0F172A", size=9)

THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def utc_timestamp() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%SZ")


def write_results_csv(
    rows: list[dict[str, Any]], headers: list[str], output_path: str | Path
) -> Path:
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open(mode="w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return out


def _style_matrix_sheet(
    ws: Any, rows: list[dict[str, Any]], headers: list[str], include_results: bool
) -> None:
    ws.append(headers)
    for col_idx, name in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = HDR_FONT
        if name.startswith("expected_"):
            cell.fill = EXPECTED_FILL
        elif name.startswith("actual_") or name in ("result", "diff_notes"):
            cell.fill = INDIGO_FILL
        else:
            cell.fill = NAVY_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER

    for r_idx, row in enumerate(rows, start=2):
        ws.append([row.get(h, "") for h in headers])
        is_fail = include_results and row.get("result") == "FAIL"
        for c_idx, name in enumerate(headers, start=1):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            # Store raw values as Text (@) so Excel preserves leading zeros & strings
            cell.number_format = "@"
            if r_idx % 2 == 1:
                cell.fill = ZEBRA_FILL
            if include_results and name == "result":
                if row.get("result") == "PASS":
                    cell.fill = PASS_FILL
                    cell.font = PASS_FONT
                else:
                    cell.fill = FAIL_FILL
                    cell.font = FAIL_FONT
                cell.alignment = Alignment(horizontal="center", vertical="center")
            elif is_fail and (name.startswith("actual_") or name == "diff_notes"):
                cell.fill = FAIL_FILL

    for col_idx, name in enumerate(headers, start=1):
        width = 16
        if name in ("description", "diff_notes", "expected_error", "actual_error"):
            width = 38
        elif name in ("test_id", "priority", "result"):
            width = 10
        elif name in ("technique", "email", "username"):
            width = 22
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.freeze_panes = "B2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(len(rows), 1) + 1}"
    ws.row_dimensions[1].height = 24


def write_input_xlsx(
    rows: list[dict[str, Any]],
    headers: list[str],
    output_path: str | Path,
    rules: list[tuple[str, str]] | None = None,
) -> Path:
    """Export styled Excel input workbook with optional `Legend_&_Rules` reference tab."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Test_Cases"
    _style_matrix_sheet(ws, rows, headers, include_results=False)

    if rules:
        ws_rules = wb.create_sheet("Legend_&_Rules")
        ws_rules.append(["Field / Rule", "Description"])
        for col in (1, 2):
            c = ws_rules.cell(row=1, column=col)
            c.fill = NAVY_FILL
            c.font = HDR_FONT
            c.border = BORDER
        for r_idx, (key, desc) in enumerate(rules, start=2):
            ws_rules.append([key, desc])
            ws_rules.cell(row=r_idx, column=1).font = Font(bold=True, size=9, color="0F172A")
            ws_rules.cell(row=r_idx, column=2).font = BODY_FONT
            ws_rules.cell(row=r_idx, column=1).border = BORDER
            ws_rules.cell(row=r_idx, column=2).border = BORDER
        ws_rules.column_dimensions["A"].width = 26
        ws_rules.column_dimensions["B"].width = 76

    wb.save(out)
    return out


def write_results_xlsx(
    rows: list[dict[str, Any]],
    headers: list[str],
    output_path: str | Path,
    title: str = "DATA-DRIVEN TEST EXECUTION SUMMARY",
) -> Path:
    """Write color-coded 2-tab Excel audit workbook (`Summary_Dashboard` + `Execution_Results`)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()

    ws_sum = wb.active
    ws_sum.title = "Summary_Dashboard"
    total = len(rows)
    passed = sum(1 for r in rows if r.get("result") == "PASS")
    failed = total - passed
    rate = (passed / total * 100) if total else 0.0

    ws_sum["A1"] = title
    ws_sum["A1"].font = Font(bold=True, size=13, color="FFFFFF")
    ws_sum["A1"].fill = NAVY_FILL
    ws_sum.merge_cells("A1:D1")
    ws_sum.row_dimensions[1].height = 28

    kpis = [
        ("Total Test Cases", total, "4F46E5"),
        ("Passed", passed, "166534"),
        ("Failed (Defects Found)", failed, "991B1B" if failed else "166534"),
        ("Pass Rate", f"{rate:.1f}%", "166534" if failed == 0 else "991B1B"),
        ("Executed At (UTC)", utc_timestamp(), "4F46E5"),
    ]
    for idx, (label, val, color) in enumerate(kpis, start=3):
        c1 = ws_sum.cell(row=idx, column=1, value=label)
        c2 = ws_sum.cell(row=idx, column=2, value=val)
        c1.font = Font(bold=True, size=10, color="0F172A")
        c2.font = Font(bold=True, size=11, color=color)
        c1.border = BORDER
        c2.border = BORDER

    ws_sum.cell(row=9, column=1, value="Category Breakdown").font = Font(
        bold=True, size=11, color="0F172A"
    )
    for c_idx, heading in enumerate(["Category", "Total", "PASS", "FAIL"], start=1):
        c = ws_sum.cell(row=10, column=c_idx, value=heading)
        c.fill = INDIGO_FILL
        c.font = HDR_FONT
        c.border = BORDER
        c.alignment = Alignment(horizontal="center")

    categories = sorted({str(r.get("category", "general")) for r in rows})
    for row_num, cat in enumerate(categories, start=11):
        cat_rows = [r for r in rows if str(r.get("category", "general")) == cat]
        cp = sum(1 for r in cat_rows if r.get("result") == "PASS")
        cf = len(cat_rows) - cp
        for col, val in enumerate([cat, len(cat_rows), cp, cf], start=1):
            c = ws_sum.cell(row=row_num, column=col, value=val)
            c.border = BORDER
            c.font = BODY_FONT
            if col > 1:
                c.alignment = Alignment(horizontal="center")

    fail_start = 11 + len(categories) + 2
    ws_sum.cell(row=fail_start - 1, column=1, value="Failed Cases — Action Required").font = Font(
        bold=True, size=11, color="991B1B"
    )
    for col, heading in enumerate(
        ["Test ID", "Priority", "Description", "Diff (Expected vs Actual)"], start=1
    ):
        c = ws_sum.cell(row=fail_start, column=col, value=heading)
        c.fill = RED_FILL
        c.font = HDR_FONT
        c.border = BORDER

    failed_rows = [r for r in rows if r.get("result") == "FAIL"]
    for offset, r in enumerate(failed_rows, start=1):
        for col, val in enumerate(
            [
                r.get("test_id", ""),
                r.get("priority", ""),
                r.get("description", ""),
                r.get("diff_notes", ""),
            ],
            start=1,
        ):
            c = ws_sum.cell(row=fail_start + offset, column=col, value=val)
            c.fill = FAIL_FILL
            c.font = BODY_FONT
            c.border = BORDER
            c.alignment = Alignment(wrap_text=True, vertical="center")

    ws_sum.column_dimensions["A"].width = 24
    ws_sum.column_dimensions["B"].width = 14
    ws_sum.column_dimensions["C"].width = 40
    ws_sum.column_dimensions["D"].width = 58

    ws_res = wb.create_sheet("Execution_Results")
    _style_matrix_sheet(ws_res, rows, headers, include_results=True)

    wb.save(out)
    return out
