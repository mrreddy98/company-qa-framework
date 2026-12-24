"""Lightweight test run metrics collector, quality gate evaluator, and JSON emitter."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

VALID_OUTCOMES: frozenset[str] = frozenset({"passed", "failed", "skipped", "error", "xfailed"})


@dataclass(frozen=True)
class TestResultRecord:
    test_id: str
    outcome: str
    duration_s: float = 0.0
    priority: str = "P2"
    flaky: bool = False

    def __post_init__(self) -> None:
        if self.outcome not in VALID_OUTCOMES:
            raise ValueError(
                f"Invalid outcome {self.outcome!r}; expected one of {sorted(VALID_OUTCOMES)}"
            )
        if self.duration_s < 0:
            raise ValueError("duration_s must be >= 0")


@dataclass(frozen=True)
class QualityGateThresholds:
    """Release-gate thresholds evaluated against a `RunMetricsSummary`."""

    min_pass_rate: float = 100.0
    max_flake_rate: float = 1.0
    max_p0_failures: int = 0
    max_p1_failures: int = 0


@dataclass(frozen=True)
class RunMetricsSummary:
    generated_at: str
    total: int
    passed: int
    failed: int
    skipped: int
    errors: int
    xfailed: int
    flaky: int
    duration_s: float
    pass_rate: float
    flake_rate: float
    p0_failures: int
    p1_failures: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class MetricsCollector:
    """Accumulates per-test outcomes and emits CI-friendly JSON summaries."""

    records: list[TestResultRecord] = field(default_factory=list)

    def record(
        self,
        test_id: str,
        outcome: str,
        *,
        duration_s: float = 0.0,
        priority: str = "P2",
        flaky: bool = False,
    ) -> TestResultRecord:
        entry = TestResultRecord(
            test_id=test_id,
            outcome=outcome.lower(),
            duration_s=duration_s,
            priority=priority.upper(),
            flaky=flaky,
        )
        self.records.append(entry)
        return entry

    def summary(self) -> RunMetricsSummary:
        total = len(self.records)
        passed = sum(1 for r in self.records if r.outcome == "passed")
        failed = sum(1 for r in self.records if r.outcome == "failed")
        skipped = sum(1 for r in self.records if r.outcome == "skipped")
        errors = sum(1 for r in self.records if r.outcome == "error")
        xfailed = sum(1 for r in self.records if r.outcome == "xfailed")
        flaky = sum(1 for r in self.records if r.flaky)
        duration_s = round(sum(r.duration_s for r in self.records), 4)

        executed = passed + failed + errors
        pass_rate = round((passed / executed * 100.0) if executed else 100.0, 2)
        if passed < executed:
            pass_rate = min(pass_rate, 99.99)  # 29,999 of 30,000 must never read as 100%
        flake_rate = round((flaky / total * 100.0) if total else 0.0, 2)

        p0_failures = sum(
            1 for r in self.records if r.priority == "P0" and r.outcome in ("failed", "error")
        )
        p1_failures = sum(
            1 for r in self.records if r.priority == "P1" and r.outcome in ("failed", "error")
        )

        return RunMetricsSummary(
            generated_at=datetime.now(UTC).isoformat(),
            total=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            errors=errors,
            xfailed=xfailed,
            flaky=flaky,
            duration_s=duration_s,
            pass_rate=pass_rate,
            flake_rate=flake_rate,
            p0_failures=p0_failures,
            p1_failures=p1_failures,
        )

    def evaluate_gates(self, thresholds: QualityGateThresholds | None = None) -> list[str]:
        """Return human-readable gate violations (empty list means all gates passed)."""
        rules = thresholds or QualityGateThresholds()
        s = self.summary()
        violations: list[str] = []

        if s.pass_rate < rules.min_pass_rate:
            violations.append(f"pass_rate {s.pass_rate:.2f}% < required {rules.min_pass_rate:.2f}%")
        if s.flake_rate > rules.max_flake_rate:
            violations.append(
                f"flake_rate {s.flake_rate:.2f}% > allowed {rules.max_flake_rate:.2f}%"
            )
        if s.p0_failures > rules.max_p0_failures:
            violations.append(f"p0_failures {s.p0_failures} > allowed {rules.max_p0_failures}")
        if s.p1_failures > rules.max_p1_failures:
            violations.append(f"p1_failures {s.p1_failures} > allowed {rules.max_p1_failures}")
        return violations

    def emit_json(
        self,
        output_path: str | Path,
        thresholds: QualityGateThresholds | None = None,
    ) -> Path:
        """Write run metrics summary (and optional gate evaluation) to JSON."""
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        payload: dict[str, Any] = self.summary().to_dict()
        if thresholds is not None:
            violations = self.evaluate_gates(thresholds)
            payload["gate_passed"] = not violations
            payload["gate_violations"] = violations
        out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        return out
