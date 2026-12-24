"""Offline self-tests for `core.ddt.validator` and `core.ddt.json_loader`."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from core.ddt.json_loader import as_pytest_params, load_json_cases, load_jsonl_cases
from core.ddt.validator import validate_ddt_file, validate_ddt_rows


@pytest.mark.core
def test_ddt_validator_passes_repo_datasets() -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("examples/data/test_cases.csv", "apps/_template/data/sample_cases.csv"):
        report = validate_ddt_file(root / rel)
        assert report.is_valid, f"{rel} failed: {report.errors}"
        assert report.row_count > 0


@pytest.mark.core
def test_ddt_validator_catches_duplicates_priority_expected_and_pii() -> None:
    bad_rows = [
        {
            "test_id": "TC-1",
            "category": "Positive",
            "priority": "P9",
            "description": "Invalid priority and SSN",
            "note": "123-45-6789",
            "expected_status": "",
        },
        {
            "test_id": "TC-1",
            "category": "Negative",
            "priority": "P0",
            "description": "Duplicate ID and card",
            "note": "4111 1111 1111 1111",
            "expected_status": "ERROR",
        },
    ]
    strict_report = validate_ddt_rows(bad_rows, fail_on_pii=True)
    assert not strict_report.is_valid
    messages = " | ".join(e.message for e in strict_report.errors)
    assert "Invalid priority" in messages
    assert "Duplicate test_id" in messages
    assert "no expected_* assertion value" in messages
    assert "SSN-like pattern" in messages
    assert "Luhn-valid card number" in messages

    warn_report = validate_ddt_rows(bad_rows, fail_on_pii=False)
    assert len(warn_report.warnings) == 2


@pytest.mark.core
def test_json_and_jsonl_loaders_preserve_native_types(tmp_path: Path) -> None:
    sample_cases = [
        {
            "test_id": "J-001",
            "category": "Positive",
            "payload": {"count": 3, "active": True, "note": None, "tags": ["a", "b"]},
        },
        {
            "test_id": "J-002",
            "category": "Negative",
            "payload": {"count": 0, "active": False, "note": "", "tags": []},
        },
    ]
    json_path = tmp_path / "cases.json"
    json_path.write_text(json.dumps({"cases": sample_cases}), encoding="utf-8")

    loaded = load_json_cases(json_path)
    assert loaded[0]["payload"]["count"] == 3
    assert loaded[0]["payload"]["active"] is True
    assert loaded[0]["payload"]["note"] is None
    assert loaded[0]["payload"]["tags"] == ["a", "b"]

    params = as_pytest_params(loaded, source_tag="API")
    assert len(params) == 2
    assert params[0].id == "API_J-001_Positive"

    jsonl_path = tmp_path / "cases.jsonl"
    jsonl_path.write_text(
        "\n".join(json.dumps(item) for item in sample_cases) + "\n\n", encoding="utf-8"
    )
    loaded_jl = load_jsonl_cases(jsonl_path)
    assert len(loaded_jl) == 2
    assert loaded_jl[1]["payload"]["active"] is False
