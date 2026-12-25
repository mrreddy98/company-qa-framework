"""Offline self-tests for `scripts/` scaffolding and validation CLIs."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import check_ddt_schema, check_quarantine, new_app, validate_rtm  # noqa: E402


@pytest.mark.core
def test_new_app_scaffolds_and_rewrites_identifiers(tmp_path: Path) -> None:
    dry_files = new_app.scaffold_app("billing_demo", dest_root=tmp_path, dry_run=True)
    assert dry_files
    assert not (tmp_path / "billing_demo").exists()

    created = new_app.scaffold_app("billing_demo", dest_root=tmp_path)
    assert len(created) == len(dry_files)

    client_py = (tmp_path / "billing_demo" / "client.py").read_text(encoding="utf-8")
    assert "class BillingDemoClient" in client_py
    assert f"{tmp_path.name}.billing_demo.routes" in client_py
    assert "apps._template" not in client_py
    assert (tmp_path / "billing_demo" / "tests" / "ddt" / "test_billing_demo_ddt.py").exists()

    with pytest.raises(ValueError, match="snake_case"):
        new_app.validate_app_name("Bad-AppName")


@pytest.mark.core
def test_validate_rtm_passes_repo_template_and_catches_bad_rows(tmp_path: Path) -> None:
    assert validate_rtm.main([]) == 0

    bad_rtm = tmp_path / "rtm.csv"
    bad_rtm.write_text(
        "req_id,app,requirement_summary,priority,manual_case_ids,automated_test_path,defect_issue,coverage_status\n"
        "REQ-1,demo,First,P0,TC-1,does/not/exist.py,,GAP\n"
        "REQ-1,demo,Dup,P1,TC-2,,,GAP\n",
        encoding="utf-8",
    )
    count, errors = validate_rtm.validate_rtm(bad_rtm, repo_root=tmp_path)
    assert count == 2
    joined = " | ".join(errors)
    assert "duplicate req_id" in joined
    assert "missing automated_test_path" in joined
    assert "does not exist" in joined


@pytest.mark.core
def test_check_ddt_schema_cli_passes_defaults() -> None:
    assert check_ddt_schema.main([]) == 0


@pytest.mark.core
def test_check_quarantine_cli_handles_missing_and_expired(tmp_path: Path) -> None:
    assert check_quarantine.main(["--file", str(tmp_path / "none.json")]) == 0

    expired_file = tmp_path / "quarantine.json"
    expired_file.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "test_id": "apps/demo/test_x.py::test_flaky",
                        "owner": "@qa",
                        "reason": "timeout",
                        "quarantined_on": "2026-12-01",
                        "expires_on": "2026-12-08",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    assert check_quarantine.main(["--file", str(expired_file), "--as-of", "2026-12-24"]) == 1


@pytest.mark.core
def test_new_app_suite_runs_in_another_repository(tmp_path: Path) -> None:
    dest = tmp_path / "shop" / "qa"
    assert new_app.main(["--name", "orders", "--dest", str(dest)]) == 0
    # The template's CSV and JSON tests need no running app.
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-m", "ddt", "-q"],
        cwd=dest,
        env={**os.environ, "PYTHONPATH": str(ROOT), "QA_ENV": "local"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.core
def test_new_app_refuses_to_write_into_this_repository(tmp_path: Path) -> None:
    assert new_app.main(["--name", "orders", "--dest", str(ROOT / "apps")]) == 1
    assert not (ROOT / "apps" / "orders").exists()
    assert new_app.main(["--name", "orders", "--dest", str(tmp_path / "not-a-name")]) == 1
