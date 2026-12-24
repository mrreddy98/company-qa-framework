"""JUnit XML reader for the dialects real tools write.

Covers pytest, Vitest, Jest, Playwright, Surefire, Gradle, gtest and go-junit-report.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree.ElementTree import Element

from core.metrics import MetricsCollector, TestResultRecord
from core.polyglot.xml_safe import ReportError, parse_xml

DEFAULT_PRIORITY = "P2"
_PRIORITY_RE = re.compile(r"\[(P[0-4])\]", re.IGNORECASE)
_FLAKY_RE = re.compile(r"\[flaky\]", re.IGNORECASE)


@dataclass
class JUnitReport:
    """Records of one file. `record.flaky` means the test carries the [flaky] tag."""

    records: list[TestResultRecord] = field(default_factory=list)
    retried: list[str] = field(default_factory=list)  # passed only after a retry


def priority_of(*names: str) -> str:
    """Return the tag from the first name that has one; the most severe wins within a name."""
    for name in names:
        if tags := _PRIORITY_RE.findall(name):
            return min(tag.upper() for tag in tags)
    return DEFAULT_PRIORITY


def _duration(raw: str | None) -> float:
    try:
        # Surefire writes thousands separators: "1,234.5".
        value = float((raw or "0").replace(",", ""))
    except ValueError:
        return 0.0
    return value if math.isfinite(value) and value >= 0 else 0.0


def _outcome(case: Element) -> str:
    tags = {child.tag for child in case}
    if "error" in tags:
        return "error"
    if "failure" in tags:
        return "failed"
    skipped = case.find("skipped")
    if skipped is not None:
        return "xfailed" if skipped.get("type") == "pytest.xfail" else "skipped"
    # gtest marks disabled and skipped tests with attributes, not always with an element.
    marks = {case.get("status"), case.get("result")}
    if marks & {"notrun", "skipped", "disabled", "suppressed"}:
        return "skipped"
    return "passed"


def _declared_problems(path: Path, suite: Element) -> int:
    try:
        return sum(int(suite.get(name) or 0) for name in ("failures", "errors"))
    except ValueError as exc:
        raise ReportError(f"{path}: suite failure count is not a number") from exc


def _read_suite(
    path: Path,
    suite: Element,
    parents: tuple[str, ...],
    out: MetricsCollector,
    retried: list[str],
) -> tuple[int, int]:
    """Record all cases below `suite`; return (test cases, failures and errors) seen."""
    name = suite.get("name") or ""
    names = (name, *parents)
    cases = problems = 0
    for child in suite:
        if child.tag in {"testsuite", "testsuites"}:
            sub_cases, sub_problems = _read_suite(path, child, names, out, retried)
            cases += sub_cases
            problems += sub_problems
        elif child.tag == "testcase":
            case_name = child.get("name") or "(unnamed test)"
            class_name = child.get("classname") or ""
            labels = (case_name, class_name, *names)
            test_id = f"{class_name}::{case_name}" if class_name else case_name
            out.record(
                test_id,
                _outcome(child),
                duration_s=_duration(child.get("time")),
                priority=priority_of(*labels),
                flaky=any(_FLAKY_RE.search(label) for label in labels),
            )
            if any(c.tag in {"flakyFailure", "flakyError"} for c in child):
                retried.append(test_id)
            cases += 1
            problems += sum(c.tag in {"failure", "error"} for c in child)
    # A suite can fail outside any test case: compile error, crash, failed setup hook.
    # Those only show as a direct child or in the suite counters, and must not be lost.
    outside = sum(c.tag in {"failure", "error"} for c in suite)
    missing = max(outside, _declared_problems(path, suite) - problems)
    for _ in range(missing):
        out.record(
            f"{name or path.name}::(failure outside a test case)",
            "error",
            priority=priority_of(*names),
        )
    return cases, problems + missing


def parse_junit(path: Path) -> JUnitReport:
    """Read one JUnit file. An empty but valid report returns no records."""
    root = parse_xml(path)
    if root.tag not in {"testsuites", "testsuite"}:
        raise ReportError(f"{path}: expected <testsuites> or <testsuite>, found <{root.tag}>")
    collector = MetricsCollector()
    retried: list[str] = []
    _read_suite(path, root, (), collector, retried)
    declares_tests = any(s.get("tests", "0") not in {"", "0"} for s in root.iter())
    if not collector.records and declares_tests:
        raise ReportError(f"{path}: declares tests but contains no <testcase>")
    return JUnitReport(collector.records, retried)
