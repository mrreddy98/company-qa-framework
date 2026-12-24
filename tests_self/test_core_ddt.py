"""Offline self-tests for `core.ddt` loaders and styled Excel audit reporter."""

from pathlib import Path

import pytest
from openpyxl import load_workbook

from core.ddt.loader import load_csv_cases, load_xlsx_cases
from core.ddt.reporter import write_input_xlsx, write_results_csv, write_results_xlsx


@pytest.mark.core
def test_csv_utf8_bom_and_sentinel_decoding(tmp_path: Path) -> None:
    csv_file = tmp_path / "cases.csv"
    csv_file.write_text(
        "test_id,user,note,raw_code\n"
        "TC-1,josé_müller,__NULL__,007\n"
        "TC-2,   ,__EMPTY__,' OR '1'='1\n",
        encoding="utf-8-sig",
    )
    rows = load_csv_cases(csv_file, decode_sentinels=True)
    assert rows[0]["user"] == "josé_müller"
    assert rows[0]["note"] is None
    assert rows[0]["raw_code"] == "007"
    assert rows[1]["user"] == "   "
    assert rows[1]["note"] == ""
    assert rows[1]["raw_code"] == "' OR '1'='1"


@pytest.mark.core
def test_styled_xlsx_round_trip(tmp_path: Path) -> None:
    headers = [
        "test_id",
        "category",
        "priority",
        "description",
        "expected_status",
        "actual_status",
        "result",
        "diff_notes",
    ]
    rows = [
        {
            "test_id": "TC-1",
            "category": "Positive",
            "priority": "P0",
            "description": "Happy path",
            "expected_status": "SUCCESS",
            "actual_status": "SUCCESS",
            "result": "PASS",
            "diff_notes": "Exact match",
        },
        {
            "test_id": "TC-2",
            "category": "Boundary",
            "priority": "P0",
            "description": "Boundary fail",
            "expected_status": "SUCCESS",
            "actual_status": "ERROR",
            "result": "FAIL",
            "diff_notes": "status mismatch",
        },
    ]
    in_xlsx = write_input_xlsx(rows, headers, tmp_path / "input.xlsx", rules=[("Rule", "Desc")])
    out_csv = write_results_csv(rows, headers, tmp_path / "results.csv")
    out_xlsx = write_results_xlsx(rows, headers, tmp_path / "results.xlsx")

    assert out_csv.exists()
    loaded = load_xlsx_cases(in_xlsx, sheet_name="Test_Cases")
    assert len(loaded) == 2

    wb = load_workbook(out_xlsx)
    assert wb.sheetnames == ["Summary_Dashboard", "Execution_Results"]
    assert wb["Summary_Dashboard"]["B3"].value == 2
    assert wb["Summary_Dashboard"]["B4"].value == 1
    assert wb["Summary_Dashboard"]["B5"].value == 1
