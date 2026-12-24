#!/usr/bin/env python3
"""Print the test plan for any app: what to test, with which tool, when, and what is missing.

Example:
    python scripts/qa_plan.py /path/to/app
    python scripts/qa_plan.py /path/to/app --type pwa --format json --out plan.json

Only reads the app's files; never runs anything from it. Exit codes: 0 plan written, 2 error.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.polyglot.contracts import (  # noqa: E402
    DEFAULT_RECIPES_DIR,
    DEFAULT_RULEBOOK,
    ContractError,
    load_recipes,
    load_rulebook,
)
from core.polyglot.planner import build_plan, to_markdown  # noqa: E402


def build_parser(prog: str | None = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog, description="Build a test plan for an app in any language."
    )
    parser.add_argument("app", type=Path, help="Path to the app or monorepo.")
    parser.add_argument("--type", help="App type from the rulebook, e.g. web, pwa, api, mobile.")
    parser.add_argument("--format", choices=("md", "json"), default="md")
    parser.add_argument("--out", type=Path, metavar="FILE", help="Write here instead of stdout.")
    parser.add_argument("--rulebook", type=Path, default=DEFAULT_RULEBOOK)
    parser.add_argument("--recipes", type=Path, default=DEFAULT_RECIPES_DIR)
    parser.add_argument("--manual", type=Path, default=ROOT / "manual_qa")
    return parser


def main(argv: list[str] | None = None, prog: str | None = None) -> int:
    args = build_parser(prog).parse_args(argv)
    try:
        rulebook = load_rulebook(args.rulebook)
        recipes = load_recipes(rulebook, args.recipes)
        plan = build_plan(args.app, rulebook, recipes, args.manual, app_type=args.type)
    except (ContractError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    text = json.dumps(asdict(plan), indent=2) + "\n" if args.format == "json" else to_markdown(plan)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Plan written to {args.out}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
