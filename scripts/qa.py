#!/usr/bin/env python3
"""The one command for testing any app, in every environment.

    python scripts/qa.py plan APP                          what to test and what is missing
    python scripts/qa.py run APP --env local --stage pr    run the tests
    python scripts/qa.py gate --junit ... --coverage ...   may this be merged or released?

Exit codes of run: 0 all commands passed, 1 a command failed, 2 refused or wrong usage.
"""

from __future__ import annotations

import argparse
import sys
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.environments import get_environment  # noqa: E402
from core.polyglot.contracts import ContractError, load_recipes, load_rulebook  # noqa: E402
from core.polyglot.planner import STAGES, build_plan  # noqa: E402
from core.polyglot.runner import PRODUCTION_NOTICE, RunRefused, run_steps, select  # noqa: E402
from scripts import qa_gate, qa_plan  # noqa: E402


def build_run_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="qa.py run", description="Run an app's tests.")
    parser.add_argument("app", type=Path, help="Path to the app or monorepo.")
    # No default: aiming at an environment must be a decision.
    parser.add_argument("--env", required=True, help="local, dev, stage or prod.")
    parser.add_argument("--stage", choices=STAGES, help="Run this stage and the earlier ones.")
    parser.add_argument(
        "--only", nargs="+", metavar="CATEGORY", help="Run only these, e.g. --only unit e2e."
    )
    return parser


def run(argv: list[str]) -> int:
    args = build_run_parser().parse_args(argv)
    say = partial(print, flush=True)  # keep our lines in order with the output of the commands
    try:
        environment = get_environment(args.env)
        rulebook = load_rulebook()
        if unknown := sorted(set(args.only or []) - rulebook.categories.keys()):
            raise RunRefused(f"unknown category {unknown}; known: {sorted(rulebook.categories)}")
        plan = build_plan(args.app, rulebook, load_recipes(rulebook), ROOT / "manual_qa")
        selection = select(plan, environment, args.stage, args.only)
    except (ContractError, RunRefused, ValueError, OSError) as exc:
        print(f"REFUSED: {exc}", file=sys.stderr)
        return 2

    say(f"Testing {plan.app} in {environment.name}: {environment.title}")
    if not environment.writes:
        say(PRODUCTION_NOTICE)
    for note in plan.notes:
        say(f"Note: {note}")
    failed = run_steps(args.app, selection, environment, say)

    say("\nNot run:" if selection.skipped else "")
    for reason in selection.skipped:
        say(f"  {reason}")
    say(f"\n{len(selection.steps) - len(failed)} of {len(selection.steps)} commands passed")
    for step in failed:
        say(f"  FAILED: {step.command} in {step.folder}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["plan"]:
        return qa_plan.main(args[1:], prog="qa.py plan")
    if args[:1] == ["run"]:
        return run(args[1:])
    if args[:1] == ["gate"]:
        return qa_gate.main(args[1:], prog="qa.py gate")
    print(__doc__)
    return 0 if args[:1] in (["-h"], ["--help"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
