"""Turn the rulebook and the detected stacks into a concrete test plan."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any

from core.polyglot.contracts import (
    APP_CONFIG_NAME,
    AppConfig,
    Category,
    ContractError,
    Recipe,
    Rulebook,
    load_app_config,
    resolve_extends,
)
from core.polyglot.detect import (
    MANIFESTS,
    detect,
    is_below,
    list_files,
    platform_folders,
    roots_for,
)
from core.polyglot.workspaces import PROJECT_FILES, Builds, find_builds

STAGES = ("pr", "merge", "nightly", "release")
STAGE_TITLES = {
    "pr": "Every pull request",
    "merge": "Merge to main",
    "nightly": "Nightly",
    "release": "Before a release",
}


@dataclass
class Component:
    """One stack in one folder. A monorepo has several."""

    path: str
    recipes: list[Recipe]  # resolved: matches by priority, then what they extend
    app_types: tuple[str, ...]
    config: AppConfig | None = None
    also_in: list[str] = field(default_factory=list)  # separate projects: run there as well
    modules: list[str] = field(default_factory=list)  # parts of this build: covered by its run


def _resolve_all(matched: list[Recipe], recipes: dict[str, Recipe]) -> list[Recipe]:
    chains = [resolve_extends(r.id, recipes) for r in matched]
    # Directly matched recipes win over inherited ones.
    ordered = [chain[0] for chain in chains] + [r for chain in chains for r in chain[1:]]
    return list({r.id: r for r in ordered}.values())


def _default_types(matched: list[Recipe]) -> tuple[str, ...]:
    """Each matched recipe contributes the first app type it lists."""
    types = dict.fromkeys(r.app_types[0] for r in matched)
    if "pwa" in types:
        types.pop("web", None)  # a PWA is a web app with extra requirements
    return tuple(types)


def _split_by_language(matched: list[Recipe]) -> list[list[Recipe]]:
    """Keep stacks with no common language apart, so one `unit` command cannot hide another."""
    groups: list[list[Recipe]] = []
    for recipe in matched:
        languages = set(recipe.languages)
        linked = [g for g in groups if any(languages & set(r.languages) for r in g)]
        merged = [r for g in linked for r in g] + [recipe]
        groups = [g for g in groups if g not in linked] + [merged]
    return groups


def _fallback(app_types: tuple[str, ...], recipes: dict[str, Recipe]) -> list[Recipe]:
    """Black-box recipes (`web-any`, `api-any`, ...) for an unknown stack, one per app type."""
    chosen: dict[str, Recipe] = {}
    for app_type in app_types:
        fitting = [r for r in recipes.values() if r.id.endswith("-any") and app_type in r.app_types]
        # The recipe made for this type lists it early: web-any before others that also allow web.
        if fitting:
            best = min(fitting, key=lambda r: (r.app_types.index(app_type), -r.priority, r.id))
            chosen[best.id] = best
    return list(chosen.values())


def _build_of(folder: str, recipe: Recipe, builds: Builds) -> tuple[str, str] | None:
    """Return the build tool and folder of the build that `recipe` belongs to in `folder`."""
    names = {PurePosixPath(p).name for p in (*recipe.detect.files, *recipe.detect.contains)}
    for tool, modules in builds.items():
        if folder in modules and names & set(PROJECT_FILES[tool]):
            return tool, modules[folder]
    return None


def _merge_modules(
    detected: dict[str, list[Recipe]],
    builds: Builds,
    configured: Iterable[str],
    recipes: dict[str, Recipe],
) -> tuple[dict[str, list[Recipe]], dict[str, list[Recipe]], dict[tuple[str, str], set[str]]]:
    """Move modules to their build, because one command at the top tests all of them.

    Returns the stacks per folder, extra stacks that exist only inside a build whose own folder
    has another stack, and the modules per build folder and recipe. A module with its own
    qa.yaml stays on its own.
    """
    stacks = {folder: list(matched) for folder, matched in detected.items()}
    extra: dict[str, list[Recipe]] = {}
    modules: dict[tuple[str, str], set[str]] = {}
    for folder, matched in detected.items():
        if folder in configured:
            continue
        for recipe in matched:
            build = _build_of(folder, recipe, builds)
            if build is None:
                continue
            tool, top = build
            at_top = {r.id for r in _resolve_all(detected.get(top, []), recipes)}
            if tool == "npm":
                # npm runs only the scripts of the top package.json, so the top must have
                # the same stacks. Otherwise the package keeps its own run.
                if not {r.id for r in _resolve_all(matched, recipes)} <= at_top:
                    continue
                stacks.pop(folder, None)
                for other in matched:
                    modules.setdefault((top, other.id), set()).add(folder)
                break
            stacks[folder].remove(recipe)
            if not stacks[folder]:
                del stacks[folder]
            if recipe.id not in at_top:
                target = extra if top in detected else stacks
                if recipe not in target.setdefault(top, []):
                    target[top].append(recipe)
                    target[top].sort(key=lambda r: (-r.priority, r.id))
            modules.setdefault((top, recipe.id), set()).add(folder)
    return stacks, extra, modules


def find_components(
    root: Path,
    files: list[str],
    rulebook: Rulebook,
    recipes: dict[str, Recipe],
    notes: list[str],
    builds: Builds,
    app_type: str | None = None,
) -> list[Component]:
    configs = {
        PurePosixPath(f).parent.as_posix(): load_app_config(root / f, rulebook, recipes)
        for f in files
        if PurePosixPath(f).name == APP_CONFIG_NAME
    }
    detected = detect(root, files, recipes)
    native = platform_folders(detected)
    detected = {
        folder: matched
        for folder, matched in detected.items()
        if folder in configs or not any(folder == n or is_below(folder, n) for n in native)
    }
    detected, extra, modules = _merge_modules(detected, builds, configs, recipes)
    pinned = [folder for folder, config in configs.items() if config.recipes]
    components: list[Component] = []

    for folder in sorted({*detected, *configs}, key=lambda f: PurePosixPath(f).parts):
        config = configs.get(folder)
        matched = detected.get(folder, [])
        if config is None and any(is_below(folder, p) for p in pinned):
            continue
        if config and config.recipes:
            groups = [[recipes[i] for i in config.recipes]]
            notes.append(f"{folder}: recipes set by qa.yaml, so stacks were not detected below it.")
        else:
            groups = _split_by_language(matched)
        beside = _split_by_language(extra.get(folder, []))
        if config and beside:
            names = ", ".join(r.id for g in beside for r in g)
            notes.append(
                f"{folder}: modules also use {names}; the commands in qa.yaml must test them."
            )
            beside = []
        if config and not groups:
            if any(is_below(other, folder) for other in detected):
                raise ContractError(
                    f"{root / folder / APP_CONFIG_NAME}: no stack found in this folder. "
                    "Put a qa.yaml next to each stack, or list `recipes`"
                )
            groups = [[]]
        if config and len(groups) > 1:
            names = ", ".join(r.id for g in groups for r in g)
            raise ContractError(
                f"{root / folder / APP_CONFIG_NAME}: this folder holds separate stacks ({names}). "
                "List the `recipes` this file applies to"
            )
        for group in groups + beside:
            types = (tuple(config.app_type) if config else ()) or _default_types(group)
            if group in beside and all("library" in r.app_types for r in group):
                types = ("library",)  # a shared module inside an app, not an app of its own
            if not group:
                types = types or (app_type or "web",)
                notes.append(f"{folder}: stack not recognised, using black-box testing.")
                group = _fallback(types, recipes)
            resolved = _resolve_all(group, recipes)
            ids = {r.id for r in resolved}
            parent = next(
                (
                    c
                    for c in components
                    if config is None
                    and is_below(folder, c.path)
                    and ids <= {r.id for r in c.recipes}
                ),
                None,
            )
            if parent:
                # Without a manifest it is only a part of the parent, such as its public/ folder.
                if any(folder in roots_for(m, files) for m in MANIFESTS):
                    parent.also_in.append(folder)
            else:
                own_modules = sorted({m for i in ids for m in modules.get((folder, i), ())})
                components.append(Component(folder, resolved, types, config, modules=own_modules))

    if not components:
        types = (app_type or "web",)
        assumed = "" if app_type else " Assumed a web app; use --type to change that."
        notes.append(f"Stack not recognised: no recipe matches, using black-box testing.{assumed}")
        components.append(Component(".", _fallback(types, recipes), types))
    elif app_type:
        # In a monorepo --type applies to the stacks that can be that type.
        fitting = [c for c in components if any(app_type in r.app_types for r in c.recipes)]
        for component in fitting or components:
            component.app_types = (app_type,)
    return components


def _uncovered_manifests(
    files: list[str], components: list[Component], builds: Builds
) -> list[str]:
    """Projects no recipe recognised. Listed, because silence would look like coverage."""
    covered = {folder for c in components for folder in (c.path, *c.also_in)}
    pinned = [c.path for c in components if c.config and c.config.recipes]
    native = platform_folders({c.path: c.recipes for c in components})
    native += platform_folders({f: c.recipes for c in components for f in c.also_in})
    in_covered_build = {
        module for modules in builds.values() for module, top in modules.items() if top in covered
    }
    missed = []
    for pattern in MANIFESTS:
        for folder, hits in roots_for(pattern, files).items():
            is_module = any(
                is_below(folder, parent) and parent in covered
                for parent in roots_for(pattern, files)
            )
            is_workspace_root = any(is_below(c, folder) for c in covered)
            is_pinned = any(is_below(folder, p) for p in pinned)
            is_native = any(folder == n or is_below(folder, n) for n in native)
            is_module = is_module or folder in in_covered_build
            if not (folder in covered or is_module or is_workspace_root or is_pinned or is_native):
                missed += hits
    return sorted(missed)


@dataclass
class PlanItem:
    category: str
    title: str
    department: str
    stage: str
    level: str
    status: str  # ready | partial | gap | waived
    tool: str | None = None
    command: str | None = None
    source: str | None = None  # recipe id or qa.yaml
    alternatives: list[str] = field(default_factory=list)
    checklist: str | None = None
    note: str | None = None
    waiver_rejected: bool = False  # waiver is expired or incomplete


@dataclass
class ComponentPlan:
    path: str
    also_in: list[str]
    modules: list[str]
    app_types: list[str]
    recipes: list[dict[str, Any]]
    items: list[PlanItem]
    junit: list[str]
    coverage: list[str]
    # environment -> category -> command, where the app's qa.yaml differs from the default
    environments: dict[str, dict[str, dict[str, str]]]

    def with_status(self, *statuses: str) -> list[PlanItem]:
        return [i for i in self.items if i.status in statuses]


@dataclass
class Plan:
    app: str
    components: list[ComponentPlan]
    gates: dict[str, float]
    notes: list[str]
    uncovered: list[str]


def release_blockers(plan: Plan, stage: str) -> list[str]:
    """Required categories up to `stage` that nothing covers, and waivers that do not count."""
    due = STAGES[: STAGES.index(stage) + 1]
    return [
        f"{c.path}: {item.category} is not covered ({item.note})"
        for c in plan.components
        for item in c.with_status("gap")
        if item.waiver_rejected or (item.level == "required" and item.stage in due)
    ]


def half_covered(plan: Plan, stage: str) -> list[str]:
    """Required categories up to `stage` that have a command or a checklist, but not both."""
    due = STAGES[: STAGES.index(stage) + 1]
    return [
        f"{c.path}: {item.category} is half covered ({item.note})"
        for c in plan.components
        for item in c.with_status("partial")
        if item.level == "required" and item.stage in due
    ]


def active_waivers(plan: Plan) -> list[str]:
    return [
        f"{c.path}: {item.category} ({item.note})"
        for c in plan.components
        for item in c.with_status("waived")
    ]


def find_checklist(category: str, manual_dir: Path) -> str | None:
    """Find the manual_qa Markdown file whose name contains the category name."""
    words = category.split("_")
    names = sorted(p.name for p in manual_dir.glob("*.md")) if manual_dir.is_dir() else []
    hits = []
    for name in names:
        tokens = re.split(r"[-_.]", name.lower())
        for i in range(len(tokens)):
            if tokens[i : i + len(words)] == words:
                hits.append((i, name))  # an earlier position is a closer match
                break
    return f"{manual_dir.name}/{min(hits)[1]}" if hits else None


def _suggestion(key: str, component: Component, recipes: dict[str, Recipe]) -> str:
    """Name recipes that would fill a gap, so the developer knows where to look."""
    languages = {language for r in component.recipes for language in r.languages}
    ids = [
        r.id
        for r in recipes.values()
        if key in r.commands and languages & set(r.languages) and r not in component.recipes
    ]
    return f" (recipe {', '.join(ids)} shows how)" if ids else ""


def _plan_item(
    key: str,
    category: Category,
    component: Component,
    recipes: dict[str, Recipe],
    manual_dir: Path,
    today: date,
) -> PlanItem | None:
    level = category.level_for(component.app_types)
    config = component.config or AppConfig()
    named = {*config.commands, *(k for e in config.environments.values() for k in e.commands)}
    if level == "n/a" and key not in named:
        return None
    item = PlanItem(
        category=key,
        title=category.title,
        department=category.department,
        stage=category.stage,
        level=level if level != "n/a" else "added by qa.yaml",
        status="ready",
    )

    if key in config.commands:
        command, item.source = config.commands[key], "qa.yaml"
        item.tool, item.command = command.tool, command.run
    elif recipe := next((r for r in component.recipes if key in r.commands), None):
        command, item.source = recipe.commands[key], recipe.id
        item.tool, item.command = command.tool, command.run
        item.alternatives = recipe.alternatives.get(key, [])
    if category.method != "auto" or item.command is None:
        item.checklist = find_checklist(key, manual_dir)

    missing = []
    if category.method != "manual" and item.command is None:
        hint = _suggestion(key, component, recipes)
        missing.append(f"no command; add one to qa.yaml{hint}")
    if category.method != "auto" and item.checklist is None:
        missing.append(f"no checklist for {key} in {manual_dir.name}/")
    if missing:
        # A checklist can stand in for part of a mixed category, never for an automated one.
        half = item.command or (item.checklist and category.method != "auto")
        item.status = "partial" if half else "gap"
        item.note = "; ".join(missing)

    if waiver := config.waivers.get(key):
        if problem := waiver.problem(today):
            item.status, item.note, item.waiver_rejected = "gap", problem, True
        else:
            item.status = "waived"
            item.note = (
                f"{waiver.reason}; approved by {waiver.approved_by}, expires {waiver.expires}"
            )
    return item


def _in_modules(path: str, modules: list[str]) -> str:
    """Maven and Gradle write reports into each module, so look for them in all of them."""
    for module in modules:
        path = path.removeprefix(f"{module}/")
    return f"**/{path}" if modules and path.startswith(("target/", "build/")) else path


def _plan_component(
    component: Component,
    rulebook: Rulebook,
    recipes: dict[str, Recipe],
    manual_dir: Path,
    today: date,
) -> ComponentPlan:
    items = [
        item
        for key, category in rulebook.categories.items()
        if (item := _plan_item(key, category, component, recipes, manual_dir, today))
    ]
    reports = [r.reports for r in component.recipes]
    own = component.config.reports if component.config else None
    junit = own.junit if own and own.junit else None
    if junit is None:
        junit = [_in_modules(p, component.modules) for report in reports for p in report.junit]
    found = next((r.coverage for r in reports if r.coverage), None)
    coverage = f"{found.format}:{{}}{_in_modules(found.path, component.modules)}" if found else None
    if own and own.coverage:
        coverage = f"{own.coverage.format}:{{}}{own.coverage.path}"
    prefixes = ["" if f == "." else f"{f}/" for f in (component.path, *component.also_in)]
    return ComponentPlan(
        path=component.path,
        also_in=component.also_in,
        modules=component.modules,
        app_types=list(component.app_types),
        recipes=[
            {
                "id": r.id,
                "name": r.name,
                "guide": f"recipes/{r.id}/README.md",
                "verified": r.verified,
                "supported": r.versions.supported,
                "tested": r.versions.tested,
            }
            for r in component.recipes
        ],
        items=items,
        junit=[f"{prefix}{path}" for prefix in prefixes for path in dict.fromkeys(junit)],
        coverage=[coverage.replace("{}", prefix, 1) for prefix in prefixes] if coverage else [],
        environments={
            name: {key: command.model_dump() for key, command in override.commands.items()}
            for name, override in (component.config or AppConfig()).environments.items()
        },
    )


def build_plan(
    root: Path,
    rulebook: Rulebook,
    recipes: dict[str, Recipe],
    manual_dir: Path,
    *,
    app_type: str | None = None,
    today: date | None = None,
) -> Plan:
    if not root.is_dir():
        raise ContractError(f"{root}: not a directory")
    if app_type and app_type not in rulebook.app_types:
        raise ContractError(f"unknown app type {app_type!r}; known: {sorted(rulebook.app_types)}")
    files = list_files(root)
    notes: list[str] = []
    builds = find_builds(root, files)
    components = find_components(root, files, rulebook, recipes, notes, builds, app_type)
    day = today or date.today()
    return Plan(
        app=root.resolve().name,
        components=[_plan_component(c, rulebook, recipes, manual_dir, day) for c in components],
        gates=rulebook.gates.model_dump(),
        notes=notes,
        uncovered=_uncovered_manifests(files, components, builds),
    )


def _cell(text: str) -> str:
    return " ".join(text.replace("|", "\\|").replace("<", "&lt;").split())


def _how(item: PlanItem) -> str:
    parts = []
    if item.command:
        parts.append(f"{_cell(item.tool or '')}: `{_cell(item.command)}`")
    if item.checklist:
        parts.append(f"Checklist: `{item.checklist}`")
    if item.alternatives:
        parts.append(f"Also accepted: {_cell(', '.join(item.alternatives))}")
    return "<br>".join(parts)


def _component_markdown(component: ComponentPlan) -> list[str]:
    title = "app root" if component.path == "." else f"`{component.path}/`"
    lines = [f"## {title} ({', '.join(component.app_types)})", ""]
    for r in component.recipes:
        tested = f"tested {', '.join(r['tested'])}" if r["tested"] else "no version tested"
        state = "" if r["verified"] else " **Its example has not been run yet.**"
        lines.append(
            f"- {_cell(r['name'])}: read `{r['guide']}`. "
            f"Supports versions {', '.join(r['supported'])}; {tested}.{state}"
        )
    if component.also_in:
        folders = ", ".join(f"`{f}/`" for f in component.also_in)
        lines.append(f"- The same plan applies to: {folders}. Its commands run in each of them.")
    if component.modules:
        folders = ", ".join(f"`{f}/`" for f in component.modules)
        lines.append(f"- One build: its commands run once here and must also test {folders}.")

    gaps = component.with_status("gap", "partial")
    lines += ["", "### GAPS", ""]
    if gaps:
        for item in sorted(gaps, key=lambda i: i.level != "required"):
            kind = "missing" if item.status == "gap" else "half covered"
            lines.append(
                f"- **{item.title}** (`{item.category}`, {item.level}): {kind}, "
                f"{_cell(item.note or '')}"
            )
    else:
        lines.append("None. Every category has a command or a checklist.")
    if waived := component.with_status("waived"):
        lines += ["", "### Waived", ""]
        lines += [f"- **{i.title}** (`{i.category}`): {_cell(i.note or '')}" for i in waived]

    for stage in STAGES:
        items = [
            i
            for i in component.items
            if i.stage == stage and i.status != "waived" and (i.command or i.checklist)
        ]
        if items:
            lines += ["", f"### {STAGE_TITLES[stage]}", ""]
            lines += ["| What | Level | How |", "| :--- | :--- | :--- |"]
            lines += [f"| {i.title} (`{i.category}`) | {i.level} | {_how(i)} |" for i in items]
    for name, commands in component.environments.items():
        lines += ["", f"### Different in {name}", ""]
        lines += [f"- `{k}`: {_cell(c['tool'])}: `{_cell(c['run'])}`" for k, c in commands.items()]
    return lines


def _gate_command(plan: Plan) -> str:
    junit = " ".join(f"'{p}'" for c in plan.components for p in c.junit)
    coverage = [spec for c in plan.components for spec in c.coverage]
    tail = (
        " ".join(f"--coverage '{c}'" for c in dict.fromkeys(coverage))
        if coverage
        else "--no-coverage 'black-box tests only'"
    )
    return f'python "$QA_HOME/scripts/qa.py" gate --app . --stage pr --junit {junit} {tail}'


def to_markdown(plan: Plan) -> str:
    lines = [f"# Test plan: {_cell(plan.app)}", ""]
    if plan.notes:
        lines += [*(f"> {_cell(note)}" for note in plan.notes), ""]
    if plan.uncovered:
        lines += [
            "**Not covered by any recipe.** Add a `qa.yaml` next to each of these:",
            "",
            *(f"- `{path}`" for path in plan.uncovered),
            "",
        ]
    for component in plan.components:
        lines += [*_component_markdown(component), ""]
    if any(c.junit for c in plan.components):
        g = plan.gates
        lines += [
            "## Quality gate",
            "",
            f"At least {g['min_pass_rate']:g}% passing and {g['min_line_coverage']:g}% line "
            f"coverage, at most {g['max_flake_rate']:g}% quarantined, "
            f"P0 failures {g['max_p0_failures']}, P1 failures {g['max_p1_failures']}. "
            "Put `[P0]` or `[P1]` in the test name.",
            "Run this in the app's folder. `QA_HOME` is the folder of this framework.",
            "",
            "```bash",
            _gate_command(plan),
            "```",
            "",
        ]
    return "\n".join(lines).rstrip("\n") + "\n"
