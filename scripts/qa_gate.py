#!/usr/bin/env python3
"""Apply the company quality gates to test reports from any language, on any CI host.

Example:
    python scripts/qa_gate.py --junit 'reports/junit/*.xml' --coverage lcov:coverage/lcov.info
    python scripts/qa_gate.py --junit 'web/**/*.xml' 'api/junit.xml' \\
        --coverage lcov:web/lcov.info --coverage cobertura:api/coverage.xml \\
        --app . --stage merge --markdown gate.md --json gate.json

Exit codes: 0 all gates pass, 1 a gate or report failed, 2 wrong usage or broken configuration,
3 passed, but with a changed rulebook, which cannot approve anything.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.polyglot.contracts import (  # noqa: E402
    DEFAULT_RULEBOOK,
    ContractError,
    load_recipes,
    load_rulebook,
)
from core.polyglot.gate import RunInfo, run_gate, to_markdown, to_record  # noqa: E402
from core.polyglot.planner import (  # noqa: E402
    STAGES,
    active_waivers,
    build_plan,
    half_covered,
    release_blockers,
)


def _reason(value: str) -> str:
    if not value.strip():
        raise argparse.ArgumentTypeError("give a reason")
    return value.strip()


def _framework_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    return str(tomllib.loads(text)["project"]["version"])


def build_parser(prog: str | None = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog, description="Merge JUnit and coverage reports and apply the rulebook gates."
    )
    parser.add_argument(
        "--junit",
        nargs="+",
        action="extend",
        required=True,
        metavar="GLOB",
        help="JUnit XML files or quoted globs. Each one must match at least one file.",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--coverage",
        nargs="+",
        action="extend",
        default=[],
        metavar="FORMAT:PATH",
        help="lcov:PATH, cobertura:PATH or jacoco:PATH. Each report must meet the gate.",
    )
    group.add_argument(
        "--no-coverage",
        type=_reason,
        metavar="REASON",
        help="State why coverage cannot be measured, e.g. black-box tests of a deployed app.",
    )
    parser.add_argument(
        "--app",
        type=Path,
        metavar="PATH",
        help="Also fail on required categories that the app's plan leaves uncovered.",
    )
    parser.add_argument(
        "--stage", choices=STAGES, help="Current stage. Required with --app; includes earlier ones."
    )
    parser.add_argument("--commit", metavar="ID", help="Commit to name in the result.")
    parser.add_argument(
        "--quarantine",
        type=Path,
        default=Path("quarantine.json"),
        metavar="FILE",
        help="Register of [flaky] tests with owner and expiry (default: ./quarantine.json).",
    )
    parser.add_argument("--rulebook", type=Path, default=DEFAULT_RULEBOOK)
    parser.add_argument("--markdown", type=Path, metavar="FILE", help="Write a Markdown summary.")
    parser.add_argument("--json", type=Path, metavar="FILE", help="Write one flat JSON record.")
    return parser


def main(argv: list[str] | None = None, prog: str | None = None) -> int:
    parser = build_parser(prog)
    args = parser.parse_args(argv)
    if args.app and not args.stage:
        parser.error("--app needs --stage")

    blockers: list[str] = []
    waivers: list[str] = []
    warnings: list[str] = []
    try:
        rulebook = load_rulebook(args.rulebook)
        if args.app:
            plan = build_plan(args.app, rulebook, load_recipes(rulebook), ROOT / "manual_qa")
            blockers = release_blockers(plan, args.stage)
            blockers += [f"{p}: no recipe covers this project" for p in plan.uncovered]
            waivers = active_waivers(plan)
            warnings = half_covered(plan, args.stage)
        rules = args.rulebook.read_bytes()
        official = rules == DEFAULT_RULEBOOK.read_bytes()
        run = RunInfo(
            framework_version=_framework_version(),
            rulebook_sha256=hashlib.sha256(rules).hexdigest(),
            official=official,
            app=args.app.resolve().name if args.app else None,
            commit=args.commit,
            stage=args.stage,
        )
    except (ContractError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    result = run_gate(rulebook.gates, args.junit, args.coverage, args.no_coverage, args.quarantine)
    result.problems += blockers
    result.warnings += warnings
    result.waivers = waivers
    markdown = to_markdown(result, run)
    record = json.dumps(to_record(result, run), indent=2) + "\n"
    for path, text in ((args.markdown, markdown), (args.json, record)):
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    print(markdown, end="")
    if not result.passed:
        return 1
    return 0 if official else 3  # a changed rulebook can never turn CI green


if __name__ == "__main__":
    raise SystemExit(main())
