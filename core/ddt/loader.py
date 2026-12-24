"""External CSV and XLSX test-case loaders (Pattern B DDT).

Guards against classic spreadsheet pitfalls:
- Always reads CSVs with `utf-8-sig` (handles Excel UTF-8 BOM + Unicode like `josé_müller`).
- Preserves explicit sentinel tokens (`__NULL__` -> None, `__EMPTY__` -> "").
- Never mutates raw test inputs (keeps whitespace, SQLi, XSS, leading zeros intact).
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import pytest
from openpyxl import load_workbook

NULL_TOKEN = "__NULL__"
EMPTY_TOKEN = "__EMPTY__"


def decode_token(value: Any) -> Any:
    """Decode explicit CSV sentinel tokens without stripping real whitespace."""
    if value is None:
        return ""
    text = str(value)
    if text == NULL_TOKEN:
        return None
    if text == EMPTY_TOKEN:
        return ""
    return text


def load_csv_cases(path: str | Path, decode_sentinels: bool = False) -> list[dict[str, Any]]:
    """Read rows from a UTF-8 CSV file into dicts while preserving raw string inputs."""
    file_path = Path(path)
    rows: list[dict[str, Any]] = []
    with file_path.open(mode="r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for raw in reader:
            row = {
                str(k): (decode_token(v) if decode_sentinels else ("" if v is None else str(v)))
                for k, v in raw.items()
                if k is not None
            }
            rows.append(row)
    return rows


def load_xlsx_cases(
    path: str | Path,
    sheet_name: str = "Test_Cases",
    decode_sentinels: bool = False,
) -> list[dict[str, Any]]:
    """Read rows from an Excel sheet into dicts while preserving raw string inputs."""
    wb = load_workbook(filename=Path(path), data_only=True)
    ws = wb[sheet_name]
    raw_rows = list(ws.iter_rows(values_only=True))
    if not raw_rows:
        return []
    headers = [str(h) for h in raw_rows[0]]
    cases: list[dict[str, Any]] = []
    for values in raw_rows[1:]:
        if not any(v is not None and str(v) != "" for v in values):
            continue
        row = {
            h: (decode_token(v) if decode_sentinels else ("" if v is None else str(v)))
            for h, v in zip(headers, values, strict=False)
        }
        cases.append(row)
    return cases


def as_pytest_params(rows: list[dict[str, Any]], source_tag: str = "CSV") -> list[Any]:
    """Convert loaded DDT rows into named `pytest.param` entries for crisp CI failure IDs."""
    params = []
    for idx, row in enumerate(rows, start=1):
        tc_id = row.get("test_id") or f"ROW-{idx:03d}"
        category = row.get("category") or "general"
        params.append(pytest.param(row, id=f"{source_tag}_{tc_id}_{category}"))
    return params
