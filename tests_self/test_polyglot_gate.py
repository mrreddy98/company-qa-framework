"""Offline tests for the merged quality gate and the qa_gate.py command."""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

import pytest

from core.polyglot.contracts import DEFAULT_RULEBOOK, load_rulebook
from core.polyglot.gate import GateResult, run_gate
from scripts import qa_gate

pytestmark = pytest.mark.core

GATES = load_rulebook().gates
TODAY = date(2026, 6, 3)  # a Wednesday


def junit(tmp_path: Path, *names: str, file: str = "junit.xml") -> str:
    """Write a report. "FAIL name" fails, "SKIP name" is skipped, anything else passes."""
    bodies = {"FAIL": "<failure>no</failure>", "SKIP": "<skipped/>"}
    cases = ""
    for name in names:
        kind, _, rest = name.partition(" ")
        body = bodies.get(kind, "")
        cases += f'<testcase name="{rest if body else name}">{body}</testcase>'
    path = tmp_path / file
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"<testsuite>{cases}</testsuite>", encoding="utf-8")
    return str(path)


def lcov(tmp_path: Path, covered: int, total: int, file: str = "lcov.info") -> str:
    lines = "".join(f"DA:{n},{int(n <= covered)}\n" for n in range(1, total + 1))
    (tmp_path / file).write_text(f"SF:a\n{lines}end_of_record\n", encoding="utf-8")
    return f"lcov:{tmp_path / file}"


def register(tmp_path: Path, test_id: str, start: str, end: str) -> Path:
    entry = {
        "test_id": test_id,
        "owner": "team-a",
        "reason": "timing",
        "quarantined_on": start,
        "expires_on": end,
    }
    path = tmp_path / "quarantine.json"
    path.write_text(json.dumps({"entries": [entry]}), encoding="utf-8")
    return path


def evaluate(tmp_path: Path, *names: str, quarantine: Path | None = None) -> GateResult:
    return run_gate(
        GATES,
        [junit(tmp_path, *names)],
        [],
        "not measured in this test",
        quarantine or tmp_path / "none.json",
        TODAY,
    )


def test_reports_from_several_languages_are_merged(tmp_path: Path) -> None:
    junit(tmp_path, "[P0] web", file="web/a.xml")
    api = junit(tmp_path, "api", file="api/b.xml")
    # b.xml is matched twice but must be counted once.
    result = run_gate(GATES, [str(tmp_path / "**/*.xml"), api], [lcov(tmp_path, 8, 10)])
    assert result.passed, result.violations
    assert result.summary.passed == 2


def test_one_failed_test_of_low_priority_blocks(tmp_path: Path) -> None:
    result = evaluate(tmp_path, *(f"t{i}" for i in range(99)), "FAIL t99")
    assert result.violations == ["Pass rate: 99.00%, rule: at least 100.00%"]


def test_one_failure_among_thousands_is_not_rounded_away(tmp_path: Path) -> None:
    result = evaluate(tmp_path, *(f"t{i}" for i in range(29_999)), "FAIL last")
    assert result.violations == ["Pass rate: 99.99%, rule: at least 100.00%"]


@pytest.mark.parametrize("names", [[], ["SKIP a", "SKIP b"]])
def test_a_run_without_executed_tests_fails(tmp_path: Path, names: list[str]) -> None:
    result = evaluate(tmp_path, *names)
    assert "Tests executed: 0, rule: at least 1" in result.violations
    assert "Pass rate: nothing ran, rule: at least 100.00%" in result.violations


@pytest.mark.parametrize("tag", ["P0", "P1"])
def test_a_skipped_critical_test_fails_and_a_skipped_normal_one_does_not(
    tmp_path: Path, tag: str
) -> None:
    result = evaluate(tmp_path, "ok", f"SKIP [{tag}] pay", "SKIP other")
    assert result.violations == [f"{tag} test did not run (skipped): [{tag}] pay"]


def test_a_quarantined_failure_is_listed_but_does_not_block(tmp_path: Path) -> None:
    entry = register(tmp_path, "[flaky] toast", "2026-06-01", "2026-06-08")
    result = evaluate(tmp_path, "ok", "FAIL [flaky] toast", quarantine=entry)
    assert result.passed, result.violations
    assert [r.test_id for r in result.quarantined] == ["[flaky] toast"]
    assert result.summary.total == 1


def test_only_quarantined_tests_is_the_same_as_no_tests(tmp_path: Path) -> None:
    entry = register(tmp_path, "[flaky] toast", "2026-06-01", "2026-06-08")
    assert not evaluate(tmp_path, "[flaky] toast", quarantine=entry).passed


@pytest.mark.parametrize(
    ("start", "end", "problem"),
    [
        ("2026-05-26", "2026-06-02", "expired on 2026-06-02"),
        ("2026-05-01", "2026-12-31", "exceeded 5-business-day SLA"),
        ("2099-01-01", "2099-12-31", "starts in the future"),
    ],
)
def test_a_quarantine_entry_must_be_in_date(
    tmp_path: Path, start: str, end: str, problem: str
) -> None:
    entry = register(tmp_path, "[flaky] toast", start, end)
    violations = evaluate(tmp_path, "ok", "[flaky] toast", quarantine=entry).violations
    assert len(violations) == 1
    assert problem in violations[0]


def test_a_quarantined_test_without_entry_or_with_a_broken_register_fails(tmp_path: Path) -> None:
    assert "no entry in" in evaluate(tmp_path, "ok", "[flaky] x").violations[0]
    broken = tmp_path / "broken.json"
    broken.write_text("{", encoding="utf-8")
    result = evaluate(tmp_path, "ok", "[flaky] x", quarantine=broken)
    assert "invalid quarantine file" in result.violations[0]


@pytest.mark.parametrize("tag", ["P0", "P1"])
def test_critical_tests_cannot_be_quarantined(tmp_path: Path, tag: str) -> None:
    entry = register(tmp_path, f"[{tag}] [flaky] pay", "2026-06-01", "2026-06-08")
    violations = evaluate(tmp_path, "ok", f"FAIL [{tag}] [flaky] pay", quarantine=entry).violations
    assert f"{tag} test cannot be quarantined: [{tag}] [flaky] pay" in violations
    assert f"{tag} failures: 1, rule: at most 0" in violations


@pytest.mark.parametrize(("normal", "allowed"), [(198, True), (197, False)])
def test_above_one_test_the_quarantine_share_is_limited(
    tmp_path: Path, normal: int, allowed: bool
) -> None:
    names = [*(f"t{i}" for i in range(normal)), "[flaky] a", "[flaky] b"]
    rows = {c.name: c.passed for c in evaluate(tmp_path, *names).checks}
    assert rows["Quarantined tests"] is allowed  # 2 of 200 is exactly 1%


def test_each_coverage_report_must_pass_alone(tmp_path: Path) -> None:
    good, bad = lcov(tmp_path, 100, 100, "good.info"), lcov(tmp_path, 7, 10, "bad.info")
    result = run_gate(GATES, [junit(tmp_path, "ok")], [good, bad])
    assert len(result.violations) == 1
    assert "bad.info: 70.00%, rule: at least 80.00%" in result.violations[0]
    assert run_gate(GATES, [junit(tmp_path, "ok")], [lcov(tmp_path, 8, 10)]).passed


@pytest.mark.parametrize(
    ("spec", "message"),
    [
        ("lcov:missing.info", "no report found"),
        ("lcov", "FORMAT:PATH"),
        ("lcov:", "FORMAT:PATH"),
        ("clover:{junit}", "unknown coverage format"),
        ("lcov:{junit}", "measures no lines"),
    ],
)
def test_wrong_coverage_arguments_fail_the_gate(tmp_path: Path, spec: str, message: str) -> None:
    path = junit(tmp_path, "ok")
    result = run_gate(GATES, [path], [spec.format(junit=path)])
    assert len(result.violations) == 1
    assert message in result.violations[0]


def test_missing_malformed_and_unmeasured_are_all_reported_in_one_run(tmp_path: Path) -> None:
    (tmp_path / "bad.xml").write_text("<testsuite>", encoding="utf-8")
    result = run_gate(
        GATES, [str(tmp_path / "bad.xml"), str(tmp_path / "*.none"), junit(tmp_path, "ok")], []
    )
    text = " | ".join(result.violations)
    assert "malformed XML" in text
    assert "no report found" in text
    assert "no coverage report given" in text


def test_an_empty_report_beside_a_good_one_fails(tmp_path: Path) -> None:
    reports = [junit(tmp_path, "ok"), junit(tmp_path, file="crashed.xml")]
    result = run_gate(GATES, reports, [lcov(tmp_path, 1, 1)])
    assert result.violations == [f"{tmp_path / 'crashed.xml'}: contains no tests"]


def test_a_test_that_passed_only_after_a_retry_is_a_warning(tmp_path: Path) -> None:
    retried = tmp_path / "retried.xml"
    retried.write_text(
        '<testsuite><testcase name="t"><flakyFailure/></testcase></testsuite>', encoding="utf-8"
    )
    result = run_gate(GATES, [str(retried)], [lcov(tmp_path, 1, 1)])
    assert result.passed
    assert result.warnings == ["passed only after a retry: t"]


# --- command line -------------------------------------------------------------


def test_cli_writes_markdown_and_one_flat_record(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    md, record_file = tmp_path / "out" / "gate.md", tmp_path / "out" / "gate.json"
    args = ["--junit", junit(tmp_path, "[P0] ok"), "--coverage", lcov(tmp_path, 9, 10)]
    args += ["--commit", "abc123", "--stage", "pr", "--markdown", str(md), "--json"]
    assert qa_gate.main([*args, str(record_file)]) == 0

    text = md.read_text(encoding="utf-8")
    digest = hashlib.sha256(DEFAULT_RULEBOOK.read_bytes()).hexdigest()
    assert text == capsys.readouterr().out
    assert "## Quality gate: PASSED\n" in text
    assert digest in text
    record = json.loads(record_file.read_text(encoding="utf-8"))
    assert record["rulebook_sha256"] == digest
    assert record["official"] is True
    assert record["framework_version"]
    assert (record["commit"], record["stage"], record["app"]) == ("abc123", "pr", None)
    assert (record["tests_passed"], record["line_coverage_lowest"]) == (1, 90.0)
    for value in record.values():
        assert not isinstance(value, dict)
        assert not isinstance(value, list) or all(isinstance(v, str) for v in value)


def test_cli_marks_a_changed_rulebook_as_not_official(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    own = tmp_path / "rulebook.yaml"
    rules = DEFAULT_RULEBOOK.read_text(encoding="utf-8")
    own.write_text(rules.replace("min_pass_rate: 100.0", "min_pass_rate: 1.0"), encoding="utf-8")
    args = ["--junit", junit(tmp_path, "ok", "FAIL b"), "--no-coverage", "test"]
    assert qa_gate.main([*args, "--rulebook", str(own)]) == 3
    assert "PASSED (NOT OFFICIAL)" in capsys.readouterr().out
    assert qa_gate.main(args) == 1


def test_cli_exit_codes_for_failure_and_wrong_use(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ok = junit(tmp_path, "ok")
    assert qa_gate.main(["--junit", str(tmp_path / "none.xml"), "--no-coverage", "x"]) == 1
    assert qa_gate.main(["--junit", ok, "--no-coverage", "x", "--rulebook", "none.yaml"]) == 2
    for wrong in (
        ["--no-coverage", " "],
        ["--app", "."],
        ["--no-coverage", "x", "--coverage", "y"],
    ):
        with pytest.raises(SystemExit) as stopped:
            qa_gate.main(["--junit", ok, *wrong])
        assert stopped.value.code == 2
    capsys.readouterr()


def test_markdown_shows_names_from_reports_as_plain_text(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    hostile = "FAIL `&lt;img src=x&gt;` ![x](http://127.0.0.1) @team"
    names = [hostile, *(f"FAIL t{i}" for i in range(60))]
    assert qa_gate.main(["--junit", junit(tmp_path, *names), "--no-coverage", "a`b"]) == 1
    out = capsys.readouterr().out
    assert "- P2 `'<img src=x>' ![x](http://127.0.0.1) @team`" in out
    assert "- and 11 more" in out
    assert "Coverage not measured: `a'b`" in out
