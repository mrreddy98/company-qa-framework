"""Blueprint DDT test demonstrating CSV and nested JSON fixtures side-by-side."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from core.ddt.json_loader import as_pytest_params as json_params
from core.ddt.json_loader import load_json_cases
from core.ddt.loader import as_pytest_params as csv_params
from core.ddt.loader import load_csv_cases

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CSV_CASES = load_csv_cases(DATA_DIR / "sample_cases.csv")
JSON_CASES = load_json_cases(DATA_DIR / "sample_cases.json")


@pytest.mark.ddt
@pytest.mark.parametrize("case", csv_params(CSV_CASES, source_tag="TPL_CSV"))
def test_template_csv_case_shape(case: dict[str, Any]) -> None:
    """Replace this assertion body with calls to your application client/domain."""
    assert case["test_id"].startswith("TPL-")
    assert case["priority"] in {"P0", "P1", "P2", "P3"}
    assert case["expected_status"] in {"SUCCESS", "ERROR"}


@pytest.mark.ddt
@pytest.mark.parametrize("case", json_params(JSON_CASES, source_tag="TPL_JSON"))
def test_template_json_case_preserves_types(case: dict[str, Any]) -> None:
    """Nested JSON fixtures preserve native bool, int, float, list, dict, and null types."""
    payload = case["payload"]
    assert isinstance(payload, dict)
    assert isinstance(payload["active"], bool)
    assert isinstance(payload["metadata"]["tags"], list)
    assert isinstance(case["expected_status"], int)
