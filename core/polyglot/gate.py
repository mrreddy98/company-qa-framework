"""Merge reports from any mix of languages and apply the rulebook gates."""

from __future__ import annotations

import glob
import math
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from core.metrics import MetricsCollector, RunMetricsSummary, TestResultRecord
from core.polyglot.contracts import Gates
from core.polyglot.coverage import LineCoverage, parse_coverage
from core.polyglot.junit import parse_junit
from core.polyglot.xml_safe import ReportError
from core.quarantine import find_expired_entries, load_quarantine_registry

MAX_LISTED = 50
CRITICAL = frozenset({"P0", "P1"})
FAILED = frozenset({"failed", "error"})
NOT_RUN = frozenset({"skipped", "xfailed"})


@dataclass(frozen=True)
class RunInfo:
    """Where a result comes from, so that it can be trusted and collected later."""

    framework_version: str
    rulebook_sha256: str
    official: bool  # the rulebook is byte-identical to the one shipped with the framework
    app: str | None = None
    commit: str | None = None
    stage: str | None = None


@dataclass(frozen=True)
class Check:
    """One row of the result table."""

    name: str
    result: str
    rule: str
    passed: bool


@dataclass
class GateResult:
    summary: RunMetricsSummary  # tests that count, without the quarantined ones
    junit_files: list[str]
    checks: list[Check]
    problems: list[str]  # reasons that are not a row in the table
    coverage: list[LineCoverage] = field(default_factory=list)
    no_coverage_reason: str | None = None
    warnings: list[str] = field(default_factory=list)
    waivers: list[str] = field(default_factory=list)
    failed_tests: list[TestResultRecord] = field(default_factory=list)
    quarantined: list[TestResultRecord] = field(default_factory=list)

    @property
    def violations(self) -> list[str]:
        broken = [f"{c.name}: {c.result}, rule: {c.rule}" for c in self.checks if not c.passed]
        return self.problems + broken

    @property
    def passed(self) -> bool:
        return not self.violations


def expand(pattern: str) -> list[Path]:
    """Resolve a path or glob. No match is an error: a missing report is not a pass."""
    literal = Path(pattern)
    if literal.is_file():
        return [literal]
    found = sorted(Path(p) for p in glob.glob(pattern, recursive=True) if Path(p).is_file())
    if not found:
        raise ReportError(f"{pattern}: no report found; did the test step run?")
    return found


def _floor(value: float) -> float:
    """Two decimals, rounded down, so 99.996% is never shown as 100%."""
    return math.floor(value * 100) / 100


def _quarantine_problems(
    quarantined: list[TestResultRecord], registry: Path, today: date
) -> list[str]:
    """Every quarantined test needs an entry that is in date and inside the fix deadline."""
    if not quarantined:
        return []
    try:
        entries = {e.test_id: e for e in load_quarantine_registry(registry)}
    except (ValueError, OSError) as exc:
        return [f"{registry}: invalid quarantine file ({exc})"]
    expired = {
        v.entry.test_id: "; ".join(v.reasons)
        for v in find_expired_entries(entries.values(), as_of=today)
    }
    problems = []
    for test_id in dict.fromkeys(r.test_id for r in quarantined):
        if test_id not in entries:
            problems.append(f"quarantined test has no entry in {registry}: {test_id}")
        elif test_id in expired:
            problems.append(f"quarantine {expired[test_id]}: {test_id}")
        elif entries[test_id].quarantined_on > today:
            # A future start date would postpone the fix deadline without limit.
            problems.append(f"quarantine starts in the future: {test_id}")
    return problems


def _checks(
    gates: Gates,
    summary: RunMetricsSummary,
    quarantined: int,
    coverage: list[LineCoverage],
) -> list[Check]:
    s = summary
    executed = s.passed + s.failed + s.errors
    # Computed here because summary.pass_rate is rounded: 1 failure in 30,000 would read 100%.
    pass_rate = s.passed / executed * 100 if executed else 0.0
    everything = s.total + quarantined
    share = quarantined / everything * 100 if everything else 0.0
    return [
        Check(
            "Tests executed",
            str(executed),
            f"at least {gates.min_tests}",
            executed >= gates.min_tests,
        ),
        Check(
            "Pass rate",
            f"{_floor(pass_rate):.2f}%" if executed else "nothing ran",
            f"at least {gates.min_pass_rate:.2f}%",
            executed > 0 and pass_rate >= gates.min_pass_rate,
        ),
        Check(
            "P0 failures",
            str(s.p0_failures),
            f"at most {gates.max_p0_failures}",
            s.p0_failures <= gates.max_p0_failures,
        ),
        Check(
            "P1 failures",
            str(s.p1_failures),
            f"at most {gates.max_p1_failures}",
            s.p1_failures <= gates.max_p1_failures,
        ),
        Check(
            "Quarantined tests",
            f"{quarantined} ({share:.2f}%)",
            f"at most 1 test or {gates.max_flake_rate:.2f}%",
            quarantined <= 1 or share <= gates.max_flake_rate,
        ),
        # Each report is judged alone: a well-tested backend cannot hide an untested front end.
        *(
            Check(
                f"Line coverage of {c.path}",
                f"{_floor(c.percent):.2f}%",
                f"at least {gates.min_line_coverage:.2f}%",
                c.percent >= gates.min_line_coverage,
            )
            for c in coverage
        ),
    ]


def run_gate(
    gates: Gates,
    junit: list[str],
    coverage: list[str],
    no_coverage_reason: str | None = None,
    quarantine: Path = Path("quarantine.json"),
    today: date | None = None,
) -> GateResult:
    """Evaluate every report. Problems are collected so one run shows all of them."""
    problems: list[str] = []
    warnings: list[str] = []
    records: list[TestResultRecord] = []

    files: dict[Path, Path] = {}
    for pattern in junit:
        try:
            files.update({p.resolve(): p for p in expand(pattern)})
        except ReportError as exc:
            problems.append(str(exc))
    for path in files.values():
        try:
            report = parse_junit(path)
        except ReportError as exc:
            problems.append(str(exc))
            continue
        if not report.records:
            # Typical for a suite that crashed on start while the other suites passed.
            problems.append(f"{path}: contains no tests")
        warnings += [f"passed only after a retry: {test_id}" for test_id in report.retried]
        records += report.records

    measured: list[LineCoverage] = []
    for spec in coverage:
        fmt, separator, pattern = spec.partition(":")
        try:
            if not separator or not pattern:
                raise ReportError(f"{spec!r}: write coverage as FORMAT:PATH")
            measured += [parse_coverage(fmt, path) for path in expand(pattern)]
        except ReportError as exc:
            problems.append(str(exc))
    if not coverage and not no_coverage_reason and gates.min_line_coverage > 0:
        problems.append("no coverage report given; pass --coverage, or --no-coverage with a reason")

    quarantined = [r for r in records if r.flaky and r.priority not in CRITICAL]
    counted = [r for r in records if not r.flaky or r.priority in CRITICAL]
    for r in counted:
        if r.flaky:
            problems.append(f"{r.priority} test cannot be quarantined: {r.test_id}")
        if r.priority in CRITICAL and r.outcome in NOT_RUN:
            problems.append(f"{r.priority} test did not run ({r.outcome}): {r.test_id}")
    problems += _quarantine_problems(quarantined, quarantine, today or date.today())

    summary = MetricsCollector(records=counted).summary()
    return GateResult(
        summary=summary,
        junit_files=[str(p) for p in files.values()],
        checks=_checks(gates, summary, len(quarantined), measured),
        problems=problems,
        coverage=measured,
        no_coverage_reason=no_coverage_reason,
        warnings=warnings,
        failed_tests=sorted(
            (r for r in counted if r.outcome in FAILED), key=lambda r: (r.priority, r.test_id)
        ),
        quarantined=quarantined,
    )


def to_record(result: GateResult, run: RunInfo) -> dict[str, Any]:
    """One flat record per run: only plain values and lists of text, ready for one table."""
    s = result.summary
    return {
        "generated_at": s.generated_at,
        "app": run.app,
        "commit": run.commit,
        "stage": run.stage,
        "framework_version": run.framework_version,
        "rulebook_sha256": run.rulebook_sha256,
        "official": run.official,
        "gate_passed": result.passed,
        "tests_total": s.total + len(result.quarantined),
        "tests_passed": s.passed,
        "tests_failed": s.failed,
        "tests_errors": s.errors,
        "tests_skipped": s.skipped,
        "tests_xfailed": s.xfailed,
        "tests_quarantined": len(result.quarantined),
        "p0_failures": s.p0_failures,
        "p1_failures": s.p1_failures,
        "duration_s": s.duration_s,
        # The gate judges each report alone, so the lowest one is the number that matters.
        "line_coverage_lowest": min((_floor(c.percent) for c in result.coverage), default=None),
        "no_coverage_reason": result.no_coverage_reason,
        "violations": result.violations,
        "warnings": result.warnings,
        "waivers": result.waivers,
        "failed_tests": [r.test_id for r in result.failed_tests],
        "quarantined_tests": [r.test_id for r in result.quarantined],
    }


def _code(text: str) -> str:
    """Show text taken from a report as inert Markdown: no links, images, HTML or mentions."""
    return f"`{' '.join(text.replace('`', chr(39)).split())[:300]}`"


def to_markdown(result: GateResult, run: RunInfo) -> str:
    s = result.summary
    mark = "" if run.official else " (NOT OFFICIAL)"
    lines = [f"## Quality gate: {'PASSED' if result.passed else 'FAILED'}{mark}", ""]
    if not run.official:
        lines += [
            "**NOT OFFICIAL:** the rulebook used here differs from the company rulebook. "
            "This result cannot approve a release.",
            "",
        ]
    lines += ["| Gate | Result | Rule | Status |", "| :--- | ---: | ---: | :--- |"]
    for c in result.checks:
        name = c.name.replace("|", "\\|").replace("<", "&lt;")
        lines.append(f"| {name} | {c.result} | {c.rule} | {'pass' if c.passed else '**FAIL**'} |")
    lines += [
        "",
        f"{s.passed} passed, {s.failed} failed, {s.errors} errors, {s.skipped} skipped, "
        f"{s.xfailed} expected failures, {len(result.quarantined)} quarantined, "
        f"from {len(result.junit_files)} report file(s).",
    ]
    if result.no_coverage_reason:
        lines += ["", f"Coverage not measured: {_code(result.no_coverage_reason)}"]
    for title, items in (
        ("Why it failed", [_code(v) for v in result.violations]),
        ("Failed tests", [f"{r.priority} {_code(r.test_id)}" for r in result.failed_tests]),
        ("Quarantined", [f"{r.outcome}: {_code(r.test_id)}" for r in result.quarantined]),
        ("Waived", [_code(w) for w in result.waivers]),
        ("Warnings", [_code(w) for w in result.warnings]),
    ):
        if items:
            lines += ["", f"### {title}", "", *(f"- {item}" for item in items[:MAX_LISTED])]
            if len(items) > MAX_LISTED:
                lines.append(f"- and {len(items) - MAX_LISTED} more")
    known = (("App", run.app), ("Commit", run.commit), ("Stage", run.stage))
    footer = [f"{label} {_code(value)}" for label, value in known if value]
    footer += [f"Framework {run.framework_version}", f"Rulebook SHA-256 `{run.rulebook_sha256}`"]
    return "\n".join([*lines, "", ". ".join(footer) + "."]) + "\n"
