"""Choose and run an app's test commands in one environment.

The commands come only from the matched recipes or the app's own qa.yaml, the same trust as
running `npm test` or `make test` in that repository.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from core.environments import Environment
from core.polyglot.contracts import ROOT
from core.polyglot.planner import STAGES, ComponentPlan, Plan, PlanItem

PRODUCTION_NOTICE = (
    "PRODUCTION: read-only. This tool cannot see what a test sends. Runners other than pytest "
    "rely on the [prod-safe] tag in the test name and on a read-only test account."
)


class RunRefused(ValueError):
    """The request is not allowed or leaves nothing to run."""


@dataclass
class Step:
    folder: str
    command: str
    categories: list[str]


@dataclass
class Selection:
    steps: list[Step] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def _command_for(
    item: PlanItem, component: ComponentPlan, environment: Environment
) -> tuple[str | None, str]:
    """Return the command to run, or None and the reason."""
    if item.category not in environment.allowed:
        return None, f"not allowed in {environment.name}"
    if item.status == "waived":
        return None, f"waived: {item.note}"
    override = component.environments.get(environment.name, {}).get(item.category)
    if override:
        return override["run"], ""
    if not environment.writes:
        # A default command may create data, so it is never pointed at production by accident.
        return None, f"no {environment.name} command in qa.yaml"
    if item.command is None:
        return None, f"by hand: {item.checklist}" if item.checklist else "no command"
    return item.command, ""


def select(
    plan: Plan, environment: Environment, stage: str | None = None, only: list[str] | None = None
) -> Selection:
    """Pick commands up to `stage`. A category asked for by name must run, or it is refused."""
    due = STAGES[: STAGES.index(stage) + 1] if stage else STAGES
    selection = Selection()
    steps: dict[tuple[str, str], Step] = {}
    found: set[str] = set()
    for component in plan.components:
        for item in sorted(component.items, key=lambda i: STAGES.index(i.stage)):
            if (only and item.category not in only) or (not only and item.stage not in due):
                continue
            command, reason = _command_for(item, component, environment)
            if command is None:
                selection.skipped.append(f"{component.path}: {item.category} ({reason})")
                continue
            found.add(item.category)
            for folder in (component.path, *component.also_in):
                # One command can cover several categories; run it once.
                step = steps.setdefault((folder, command), Step(folder, command, []))
                step.categories.append(item.category)
    selection.steps = list(steps.values())
    if refused := sorted(set(only or []) - found):
        reasons = "; ".join(selection.skipped) or "not in this app's plan"
        raise RunRefused(f"cannot run {', '.join(refused)} in {environment.name}: {reasons}")
    if not selection.steps:
        raise RunRefused(f"nothing to run in {environment.name}: {'; '.join(selection.skipped)}")
    return selection


def run_steps(
    root: Path,
    selection: Selection,
    environment: Environment,
    say: Callable[[str], None],
) -> list[Step]:
    """Run every step even after a failure, so all reports exist. Return the failed steps."""
    # QA_HOME lets recipe commands use files of this framework from another repository.
    env = {**os.environ, "QA_ENV": environment.name, "QA_HOME": str(ROOT)}
    failed = []
    for number, step in enumerate(selection.steps, start=1):
        say(
            f"\n[{number}/{len(selection.steps)}] {', '.join(step.categories)} in {step.folder}\n"
            f"$ {step.command}"
        )
        # A shell is needed: commands are written as in a terminal, such as "a && b".
        code = subprocess.run(step.command, shell=True, cwd=root / step.folder, env=env).returncode
        say(f"{'passed' if code == 0 else f'FAILED with exit code {code}'}")
        if code != 0:
            failed.append(step)
    return failed
