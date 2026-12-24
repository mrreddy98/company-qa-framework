"""Offline self-tests for `core.metrics` and `core.quarantine`."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from core.metrics import MetricsCollector, QualityGateThresholds
from core.quarantine import (
    business_days_between,
    find_expired_entries,
    is_quarantined,
    load_quarantine_registry,
)


@pytest.mark.core
def test_metrics_collector_summary_gates_and_json(tmp_path: Path) -> None:
    collector = MetricsCollector()
    collector.record("t1", "passed", duration_s=0.12, priority="P0")
    collector.record("t2", "passed", duration_s=0.18, priority="P1", flaky=True)
    collector.record("t3", "failed", duration_s=0.50, priority="P0")
    collector.record("t4", "skipped", duration_s=0.0, priority="P3")

    summary = collector.summary()
    assert summary.total == 4
    assert summary.passed == 2
    assert summary.failed == 1
    assert summary.skipped == 1
    assert summary.flaky == 1
    assert summary.p0_failures == 1
    assert summary.p1_failures == 0
    assert summary.pass_rate == pytest.approx(66.67, abs=0.01)
    assert summary.flake_rate == pytest.approx(25.0, abs=0.01)

    violations = collector.evaluate_gates(QualityGateThresholds())
    assert len(violations) == 3  # pass_rate, flake_rate, p0_failures

    out = collector.emit_json(tmp_path / "metrics.json", thresholds=QualityGateThresholds())
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["gate_passed"] is False
    assert data["total"] == 4


@pytest.mark.core
def test_quarantine_registry_and_5_business_day_sla(tmp_path: Path) -> None:
    assert load_quarantine_registry(tmp_path / "missing.json", missing_ok=True) == []

    # Fri 2026-12-18 to Fri 2026-12-25 is exactly 5 business days (Mon-Fri).
    assert business_days_between(date(2026, 12, 18), date(2026, 12, 25)) == 5
    assert business_days_between(date(2026, 12, 18), date(2026, 12, 28)) == 6

    reg_file = tmp_path / "quarantine.json"
    reg_file.write_text(
        json.dumps(
            {
                "entries": [
                    {
                        "test_id": "apps/demo/tests/test_a.py::test_ok",
                        "owner": "@qa",
                        "reason": "Tracking animation race",
                        "quarantined_on": "2026-12-21",
                        "expires_on": "2026-12-28",
                    },
                    {
                        "test_id": "apps/demo/tests/test_b.py::test_old",
                        "owner": "@core",
                        "reason": "Flaky external mock",
                        "quarantined_on": "2026-12-10",
                        "expires_on": "2026-12-20",
                    },
                ]
            }
        ),
        encoding="utf-8",
    )

    entries = load_quarantine_registry(reg_file)
    assert len(entries) == 2
    assert is_quarantined("apps/demo/tests/test_a.py::test_ok", entries)
    assert not is_quarantined("apps/demo/tests/test_other.py::test_x", entries)

    violations = find_expired_entries(entries, as_of=date(2026, 12, 24), max_business_days=5)
    assert len(violations) == 1
    assert violations[0].entry.test_id == "apps/demo/tests/test_b.py::test_old"
    joined = "; ".join(violations[0].reasons)
    assert "expired on 2026-12-20" in joined
    assert "exceeded 5-business-day SLA" in joined
