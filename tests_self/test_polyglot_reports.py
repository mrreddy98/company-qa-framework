"""Offline tests for JUnit and coverage readers, with one sample per real dialect."""

from __future__ import annotations

from pathlib import Path

import pytest

from core.polyglot import xml_safe
from core.polyglot.coverage import parse_coverage
from core.polyglot.junit import parse_junit, priority_of
from core.polyglot.xml_safe import ReportError

pytestmark = pytest.mark.core


def report(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "report"
    path.write_text(text, encoding="utf-8")
    return path


def outcomes(tmp_path: Path, xml: str) -> dict[str, str]:
    return {r.test_id: r.outcome for r in parse_junit(report(tmp_path, xml)).records}


def test_vitest_priority_comes_from_the_test_or_its_describe_block(tmp_path: Path) -> None:
    xml = """<?xml version="1.0"?>
<testsuites name="vitest tests" tests="3" failures="1" errors="0" time="0.1">
  <testsuite name="src/a.test.ts" tests="3" failures="1" errors="0" skipped="1" time="0.1">
    <testcase classname="src/a.test.ts" name="[P0] login &gt; works" time="0.01"/>
    <testcase classname="src/a.test.ts" name="[p1] fails" time="0.02">
      <failure message="no" type="AssertionError">x</failure></testcase>
    <testcase classname="src/a.test.ts" name="later [flaky]"><skipped/></testcase>
  </testsuite></testsuites>"""
    records = parse_junit(report(tmp_path, xml)).records
    assert [(r.priority, r.outcome, r.flaky) for r in records] == [
        ("P0", "passed", False),
        ("P1", "failed", False),
        ("P2", "skipped", True),
    ]
    assert records[0].test_id == "src/a.test.ts::[P0] login > works"
    assert records[0].duration_s == 0.01


def test_surefire_bare_root_thousands_and_reruns(tmp_path: Path) -> None:
    xml = """<testsuite xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" name="ShopTest"
      time="1,234.5" tests="3" errors="1" skipped="0" failures="0">
      <properties><property name="java.version" value="21"/></properties>
      <testcase name="slow" classname="ShopTest" time="1,234.5"/>
      <testcase name="retried" classname="ShopTest" time="0.1">
        <flakyFailure message="once" type="X"><stackTrace>x</stackTrace></flakyFailure></testcase>
      <testcase name="boom" classname="ShopTest" time="0.1">
        <error type="NullPointerException"/><rerunFailure type="X"/></testcase>
    </testsuite>"""
    parsed = parse_junit(report(tmp_path, xml))
    assert [r.outcome for r in parsed.records] == ["passed", "passed", "error"]
    assert parsed.records[0].duration_s == 1234.5
    assert parsed.retried == ["ShopTest::retried"]


def test_playwright_nested_suites_inherit_the_nearest_priority(tmp_path: Path) -> None:
    xml = """<testsuites id="" name="" tests="2" failures="1" skipped="0" errors="0" time="3">
      <testsuite name="[P1] checkout" tests="2" failures="1" errors="0">
        <testsuite name="card" tests="2" failures="1" errors="0">
          <testcase name="a" classname="shop.spec.ts"/>
          <testcase name="[P0] b" classname="shop.spec.ts"><failure>x</failure>
            <system-out>[[ATTACHMENT|trace.zip]]</system-out></testcase>
        </testsuite></testsuite></testsuites>"""
    records = parse_junit(report(tmp_path, xml)).records
    assert [(r.priority, r.outcome) for r in records] == [("P1", "passed"), ("P0", "failed")]


def test_gtest_disabled_and_skipped_attributes(tmp_path: Path) -> None:
    xml = """<testsuites tests="4" failures="1" disabled="1" errors="0" name="AllTests">
      <testsuite name="Math" tests="4" failures="1" disabled="1" errors="0">
        <testcase name="Adds" status="run" result="completed" classname="Math"/>
        <testcase name="DISABLED_Old" status="notrun" result="suppressed" classname="Math"/>
        <testcase name="Skips" status="run" result="skipped" classname="Math"/>
        <testcase name="Bad" status="run" result="completed" classname="Math">
          <failure message="1"/><failure message="2"/></testcase>
      </testsuite></testsuites>"""
    assert outcomes(tmp_path, xml) == {
        "Math::Adds": "passed",
        "Math::DISABLED_Old": "skipped",
        "Math::Skips": "skipped",
        "Math::Bad": "failed",
    }


def test_go_junit_report_build_failure_and_pytest_xfail(tmp_path: Path) -> None:
    go = """<testsuites tests="2" errors="1"><testsuite name="shop/cart" tests="2" errors="1">
      <testcase name="TestAdd/[P0]_two" classname="shop/cart" time="0.0"/>
      <testcase name="[build failed]" classname="shop/cart">
      <error message="Build error"/></testcase></testsuite></testsuites>"""
    assert set(outcomes(tmp_path, go).values()) == {"passed", "error"}
    xfail = """<testsuite tests="1"><testcase name="t">
      <skipped type="pytest.xfail" message=""/></testcase></testsuite>"""
    assert outcomes(tmp_path, xfail) == {"t": "xfailed"}


@pytest.mark.parametrize(
    "xml",
    [
        '<testsuite name="s" tests="1" errors="1"><testcase name="ok"/></testsuite>',
        '<testsuite name="s" tests="1"><testcase name="ok"/><error>crash</error></testsuite>',
        '<testsuites errors="1"><testsuite name="s"><testcase name="ok"/></testsuite></testsuites>',
        '<testsuite name="s" tests="0" failures="1"/>',
    ],
)
def test_failures_outside_a_test_case_are_not_lost(tmp_path: Path, xml: str) -> None:
    assert list(outcomes(tmp_path, xml).values()).count("error") == 1


def test_an_empty_report_is_valid_but_has_no_tests(tmp_path: Path) -> None:
    assert parse_junit(report(tmp_path, '<testsuites tests="0"/>')).records == []


@pytest.mark.parametrize("time", ["", "abc", "-1", "nan", "inf"])
def test_odd_durations_do_not_break_the_report(tmp_path: Path, time: str) -> None:
    xml = f'<testsuite><testcase name="t" time="{time}"/></testsuite>'
    assert parse_junit(report(tmp_path, xml)).records[0].duration_s == 0


@pytest.mark.parametrize(
    ("xml", "message"),
    [
        ("", "empty"),
        ("<testsuite><testcase", "malformed"),
        ("not xml", "malformed"),
        ("<coverage/>", "expected <testsuites>"),
        ('<testsuite tests="3"/>', "contains no <testcase>"),
        ('<testsuite failures="many"/>', "not a number"),
        ('<!DOCTYPE testsuite SYSTEM "http://127.0.0.1/x.dtd"><testsuite/>', "DTD"),
        ('<!DOCTYPE t [<!ENTITY a "aaaa">]><testsuite name="&a;"/>', "DTD"),
        ('<!DOCTYPE t [<!ENTITY x SYSTEM "file:///etc/passwd">]><testsuite/>', "DTD"),
        ('<?xml version="1.0" encoding="no-such"?><testsuite/>', "malformed"),
    ],
)
def test_bad_or_unsafe_junit_is_rejected(tmp_path: Path, xml: str, message: str) -> None:
    with pytest.raises(ReportError, match=message):
        parse_junit(report(tmp_path, xml))


def test_missing_and_oversized_files_are_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(ReportError, match="cannot read"):
        parse_junit(tmp_path / "none.xml")
    monkeypatch.setattr(xml_safe, "MAX_REPORT_BYTES", 5)
    with pytest.raises(ReportError, match="larger than"):
        parse_junit(report(tmp_path, "<testsuite/>"))


def test_the_most_severe_tag_wins_within_a_name() -> None:
    assert priority_of("[P3] [P1] x", "[P0]") == "P1"
    assert priority_of("P0 without brackets") == "P2"


# --- coverage ---------------------------------------------------------------

COBERTURA = """<?xml version="1.0"?>
<!DOCTYPE coverage SYSTEM "http://cobertura.sourceforge.net/xml/coverage-04.dtd">
<coverage line-rate="0.5"><packages><package name="p"><classes>
<class name="A" filename="a.py"><methods><method name="m"><lines>
<line number="1" hits="1"/></lines></method></methods>
<lines><line number="1" hits="1"/><line number="2" hits="0"/></lines></class>
<class name="A.Inner" filename="a.py"><lines><line number="2" hits="3"/>
<line number="3" hits="0"/></lines></class>
</classes></package></packages></coverage>"""

JACOCO = """<?xml version="1.0"?>
<!DOCTYPE report PUBLIC "-//JACOCO//DTD Report 1.1//EN" "report.dtd">
<report name="shop"><package name="a"><counter type="LINE" missed="9" covered="0"/></package>
<counter type="BRANCH" missed="5" covered="5"/><counter type="LINE" missed="1" covered="3"/>
</report>"""


@pytest.mark.parametrize(
    ("fmt", "text", "covered", "total"),
    [
        ("lcov", "TN:\nSF:a.ts\nFN:1,f\nDA:1,2\nDA:2,0\nLF:2\nLH:1\nend_of_record\n", 1, 2),
        # The same file in two records is merged, not counted twice.
        ("lcov", "SF:a\nDA:1,0\nend_of_record\nSF:a\nDA:1,4,hash\nend_of_record", 1, 1),
        ("cobertura", COBERTURA, 2, 3),
        ("cobertura", '<coverage lines-valid="10" lines-covered="7"/>', 7, 10),
        ("jacoco", JACOCO, 3, 4),
    ],
)
def test_coverage_formats(tmp_path: Path, fmt: str, text: str, covered: int, total: int) -> None:
    result = parse_coverage(fmt, report(tmp_path, text))
    assert (result.covered, result.total) == (covered, total)
    assert result.percent == covered / total * 100


@pytest.mark.parametrize(
    ("fmt", "text", "message"),
    [
        ("clover", "x", "unknown coverage format"),
        ("lcov", " ", "empty"),
        ("lcov", "TN:\n", "measures no lines"),
        ("lcov", "SF:a\nDA:1,1", "truncated"),
        ("lcov", "SF:a\nDA:1,1\nSF:b\nend_of_record", "no end_of_record"),
        ("lcov", "DA:1,1", "outside a source file"),
        ("lcov", "SF:a\nDA:1,-1\nend_of_record", "whole number"),
        ("lcov", "SF:a\nDA:1\nend_of_record", "whole number"),
        ("cobertura", "<report/>", "expected <coverage>"),
        ("cobertura", '<coverage line-rate="1"/>', "whole number"),
        ("cobertura", '<coverage lines-valid="1" lines-covered="2"/>', "impossible"),
        ("cobertura", '<!DOCTYPE c [<!ENTITY a "b">]><coverage/>', "DTD"),
        ("jacoco", "<coverage/>", "expected <report>"),
        ("jacoco", "<report/>", "no LINE counter"),
        ("jacoco", '<report><counter type="LINE" missed="0" covered="0"/></report>', "no lines"),
    ],
)
def test_bad_coverage_is_rejected(tmp_path: Path, fmt: str, text: str, message: str) -> None:
    with pytest.raises(ReportError, match=message):
        parse_coverage(fmt, report(tmp_path, text))


def test_binary_lcov_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "lcov.info"
    path.write_bytes(b"\xff\xfe\x00")
    with pytest.raises(ReportError, match="UTF-8"):
        parse_coverage("lcov", path)
