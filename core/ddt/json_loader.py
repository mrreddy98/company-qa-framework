"""JSON and JSONL Pattern-B DDT fixture loader preserving native Python types."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest


def load_json_cases(path: str | Path) -> list[dict[str, Any]]:
    """Load DDT cases from a JSON array (or `{"cases": [...]}`) preserving native types."""
    file_path = Path(path)
    data = json.loads(file_path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict) and isinstance(data.get("cases"), list):
        items = data["cases"]
    elif isinstance(data, list):
        items = data
    else:
        raise ValueError(
            f"Expected a JSON array or object with 'cases' list in {file_path}, "
            f"got {type(data).__name__}"
        )

    for idx, item in enumerate(items, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Case #{idx} in {file_path} must be a JSON object")
    return items


def load_jsonl_cases(path: str | Path) -> list[dict[str, Any]]:
    """Load DDT cases from a newline-delimited JSON (JSONL) file."""
    file_path = Path(path)
    cases: list[dict[str, Any]] = []
    for line_no, raw_line in enumerate(
        file_path.read_text(encoding="utf-8-sig").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line:
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise ValueError(f"Line {line_no} in {file_path} must be a JSON object")
        cases.append(item)
    return cases


def as_pytest_params(rows: list[dict[str, Any]], source_tag: str = "JSON") -> list[Any]:
    """Convert loaded JSON/JSONL DDT rows into named `pytest.param` entries."""
    params = []
    for idx, row in enumerate(rows, start=1):
        tc_id = row.get("test_id") or f"ROW-{idx:03d}"
        category = row.get("category") or "general"
        params.append(pytest.param(row, id=f"{source_tag}_{tc_id}_{category}"))
    return params
