"""Offline tests for stack detection, test plans and the qa_plan.py command."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
import yaml

from core.polyglot.contracts import ContractError, load_recipes, load_rulebook
from core.polyglot.planner import (
    ComponentPlan,
    Plan,
    active_waivers,
    build_plan,
    find_checklist,
    half_covered,
    release_blockers,
    to_markdown,
)
from scripts import qa_plan

pytestmark = pytest.mark.core

RULEBOOK = load_rulebook()
TODAY = date(2026, 6, 1)


def _recipe(**changes: Any) -> dict[str, Any]:
    commands = changes.pop("commands")
    data: dict[str, Any] = {
        "versions": {"supported": ["1"], "tested": []},
        "priority": 10,
        "commands": {key: {"tool": f"{key}-tool", "run": run} for key, run in commands.items()},
        "reports": {
            "junit": ["reports/*.xml"],
            "coverage": {"format": "lcov", "path": "lcov.info"},
        },
        "verified": False,
    }
    return data | changes


# Small invented recipes, so these tests do not depend on the shipped ones.
RECIPES = {
    "web-any": _recipe(
        languages=["html", "javascript"],
        app_types=["web", "pwa"],
        detect={"files": ["index.html"]},
        commands={"static": "lint html", "e2e": "run e2e"},
        reports={"junit": ["e2e/*.xml"]},
    ),
    "front": _recipe(
        languages=["javascript"],
        app_types=["web", "pwa"],
        detect={"contains": {"package.json": ['"front"']}},
        priority=50,
        extends=["web-any"],
        commands={"static": "lint js", "unit": "test js"},
        alternatives={"unit": ["Jest"]},
    ),
    "offline": _recipe(
        languages=["javascript"],
        app_types=["pwa"],
        detect={"files": ["public/sw.js"]},
        priority=30,
        extends=["web-any"],
        commands={"offline": "test offline"},
        reports={"junit": ["e2e/*.xml"]},
    ),
    "back": _recipe(
        languages=["python"],
        app_types=["api"],
        detect={"contains": {"requirements*.txt": ["webby"]}, "files": ["**/*.back"]},
        priority=50,
        commands={"unit": "test py"},
    ),
}


@pytest.fixture
def recipes_dir(tmp_path: Path) -> Path:
    root = tmp_path / "recipes"
    for name, data in RECIPES.items():
        (root / name).mkdir(parents=True)
        text = yaml.safe_dump({"id": name, "name": name.title(), **data})
        (root / name / "recipe.yaml").write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def plan_for(tmp_path: Path, recipes_dir: Path) -> Any:
    manual = tmp_path / "manual_qa"
    manual.mkdir()
    for name in ("security_checklist.md", "exploratory_charter.md", "pwa_offline_checklist.md"):
        (manual / name).write_text("x", encoding="utf-8")

    def build(files: dict[str, str], app_type: str | None = None) -> Plan:
        app = tmp_path / "app"
        app.mkdir(exist_ok=True)
        for name, text in files.items():
            (app / name).parent.mkdir(parents=True, exist_ok=True)
            (app / name).write_text(text, encoding="utf-8")
        recipes = load_recipes(RULEBOOK, recipes_dir)
        return build_plan(app, RULEBOOK, recipes, manual, app_type=app_type, today=TODAY)

    return build


FRONT = '{"dependencies": {"front": "1"}}'


def item(component: ComponentPlan, category: str) -> Any:
    return next(i for i in component.items if i.category == category)


def ids(component: ComponentPlan) -> list[str]:
    return [r["id"] for r in component.recipes]


def test_a_recipe_wins_over_what_it_extends(plan_for: Any) -> None:
    [component] = plan_for({"package.json": FRONT, "index.html": ""}).components
    assert (component.path, component.app_types) == (".", ["web"])
    assert ids(component) == ["front", "web-any"]
    assert item(component, "static").command == "lint js"
    assert item(component, "e2e").source == "web-any"
    assert item(component, "unit").alternatives == ["Jest"]
    assert component.junit == ["reports/*.xml", "e2e/*.xml"]
    assert component.coverage == ["lcov:lcov.info"]


def test_a_pwa_front_end_gets_both_recipes(plan_for: Any) -> None:
    [component] = plan_for({"package.json": FRONT, "public/sw.js": ""}).components
    assert component.app_types == ["pwa"]
    assert item(component, "unit").command == "test js"
    assert item(component, "offline").status == "ready"


def test_a_monorepo_lists_every_stack_and_prefixes_report_paths(plan_for: Any) -> None:
    plan = plan_for({"web/package.json": FRONT, "services/shop/requirements-dev.txt": "webby==1"})
    assert [(c.path, c.app_types) for c in plan.components] == [
        ("services/shop", ["api"]),
        ("web", ["web"]),
    ]
    assert plan.components[0].coverage == ["lcov:services/shop/lcov.info"]
    assert "'web/reports/*.xml'" in to_markdown(plan)


def test_stacks_in_one_folder_without_a_common_language_stay_apart(plan_for: Any) -> None:
    plan = plan_for({"package.json": FRONT, "requirements.txt": "webby"})
    assert sorted(item(c, "unit").command for c in plan.components) == ["test js", "test py"]


def test_nested_packages_are_folded_but_public_folders_are_not_listed(plan_for: Any) -> None:
    plan = plan_for(
        {"package.json": FRONT, "packages/ui/package.json": FRONT, "public/index.html": ""}
    )
    [component] = plan.components
    assert component.also_in == ["packages/ui"]
    assert "The same plan applies to: `packages/ui/`" in to_markdown(plan)


@pytest.mark.parametrize("folder", ["node_modules/x", "dist", ".venv/lib", "venv", "target"])
def test_generated_folders_are_ignored(plan_for: Any, folder: str) -> None:
    plan = plan_for({f"{folder}/package.json": FRONT, "readme.txt": ""})
    assert "Stack not recognised" in plan.notes[0]


def test_links_are_not_followed(plan_for: Any, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "package.json").write_text(FRONT, encoding="utf-8")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "linked").symlink_to(outside)
    (tmp_path / "app" / "package.json").symlink_to(outside / "package.json")
    assert ids(plan_for({}).components[0]) == ["web-any"]


def test_a_double_star_pattern_means_the_scan_root(plan_for: Any) -> None:
    [component] = plan_for({"a/b/x.back": "", "c/y.back": ""}).components
    assert component.path == "."


def test_an_unknown_stack_falls_back_to_black_box_and_shows_gaps(plan_for: Any) -> None:
    plan = plan_for({"main.zig": ""})
    [component] = plan.components
    assert "Assumed a web app" in plan.notes[0]
    assert ids(component) == ["web-any"]
    assert item(component, "unit").status == "gap"
    text = to_markdown(plan)
    assert "**Unit tests** (`unit`, required): missing" in text
    assert "recipe front shows how" in text
    assert "--no-coverage 'black-box tests only'" in text


def test_an_unknown_api_does_not_get_the_browser_recipe(plan_for: Any) -> None:
    plan = plan_for({"main.zig": ""}, app_type="api")
    [component] = plan.components
    assert component.recipes == []
    assert item(component, "unit").status == "gap"
    assert "## Quality gate" not in to_markdown(plan)


def test_the_black_box_recipe_made_for_the_app_type_is_chosen(
    plan_for: Any, recipes_dir: Path
) -> None:
    for name, types in {"a-any": ["mobile", "api"], "z-any": ["api"]}.items():
        data = RECIPES["back"] | {"id": name, "name": name, "app_types": types}
        (recipes_dir / name).mkdir()
        (recipes_dir / name / "recipe.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
    assert ids(plan_for({"main.zig": ""}, app_type="api").components[0]) == ["z-any"]


def test_projects_no_recipe_knows_are_listed(plan_for: Any) -> None:
    plan = plan_for(
        {
            "package.json": FRONT,
            "engine/Cargo.toml": "",
            "engine/part/Cargo.toml": "",
            "tools/package.json": "{}",
        }
    )
    assert plan.uncovered == ["engine/Cargo.toml", "engine/part/Cargo.toml"]
    assert "Not covered by any recipe" in to_markdown(plan)


def test_type_applies_only_to_stacks_that_can_be_that_type(plan_for: Any) -> None:
    plan = plan_for({"web/package.json": FRONT, "api/requirements.txt": "webby"}, "pwa")
    assert {c.path: c.app_types for c in plan.components} == {"web": ["pwa"], "api": ["api"]}
    assert item(plan.components[1], "offline").status == "partial"  # checklist, no command


def test_manual_and_mixed_categories_need_their_checklist(plan_for: Any) -> None:
    [component] = plan_for({"package.json": FRONT}).components
    assert item(component, "exploratory").checklist == "manual_qa/exploratory_charter.md"
    assert item(component, "uat").status == "gap"
    assert item(component, "security").status == "partial"
    plan = plan_for({})
    assert "half covered" in to_markdown(plan)
    [half] = half_covered(plan, "pr")
    assert half.startswith(".: security is half covered (no command")


def test_a_checklist_cannot_replace_an_automated_category(plan_for: Any, tmp_path: Path) -> None:
    (tmp_path / "manual_qa" / "unit_checklist.md").write_text("", encoding="utf-8")
    [component] = plan_for({"index.html": ""}).components
    assert (item(component, "unit").status, item(component, "unit").checklist) == (
        "gap",
        "manual_qa/unit_checklist.md",
    )


def test_a_checklist_is_found_by_whole_words(tmp_path: Path) -> None:
    for name in ("a_data_quality_list.md", "data_quality_check.md", "uatx.md"):
        (tmp_path / name).write_text("", encoding="utf-8")
    assert (find_checklist("data_quality", tmp_path) or "").endswith("/data_quality_check.md")
    assert find_checklist("uat", tmp_path) is None
    assert find_checklist("uat", tmp_path / "none") is None


# --- qa.yaml ------------------------------------------------------------------

CONFIG = """
app_type: api
commands:
  unit: {tool: Jest, run: "npx jest | cat"}
  e2e: {tool: Own, run: own e2e}
reports: {junit: [out/j.xml], coverage: {format: jacoco, path: out/c.xml}}
waivers:
  static: {reason: legacy code, approved_by: qa-lead, expires: 2026-06-01}
  api: {reason: later, approved_by: qa-lead, expires: 2026-05-31}
  contract: {reason: later}
environments: {prod: {commands: {api: {tool: Own, run: own smoke}}}}
"""


def test_an_app_can_replace_tools_reports_and_waive_visibly(plan_for: Any) -> None:
    plan = plan_for({"package.json": FRONT, "qa.yaml": CONFIG})
    [component] = plan.components
    assert component.app_types == ["api"]
    assert (item(component, "unit").tool, item(component, "unit").source) == ("Jest", "qa.yaml")
    assert item(component, "e2e").level == "added by qa.yaml"
    assert component.junit == ["out/j.xml"]
    assert component.coverage == ["jacoco:out/c.xml"]
    assert item(component, "static").status == "waived"
    assert item(component, "api").note == "waiver expired on 2026-05-31"
    assert item(component, "contract").note == "waiver is missing approved_by, expires"

    text = to_markdown(plan)
    assert "legacy code; approved by qa-lead, expires 2026-06-01" in text
    assert "### Different in prod" in text
    assert "`npx jest \\| cat`" in text


def test_blockers_cover_this_stage_and_earlier_and_every_bad_waiver(plan_for: Any) -> None:
    plan = plan_for({"package.json": FRONT, "qa.yaml": CONFIG})
    at_pr = " ".join(release_blockers(plan, "pr"))
    assert "integration is not covered" in at_pr
    assert "api is not covered (waiver expired" in at_pr  # a merge category, but a bad waiver
    assert "contract is not covered (waiver is missing" in at_pr
    assert "resilience" not in at_pr
    assert "resilience is not covered" in " ".join(release_blockers(plan, "nightly"))
    assert active_waivers(plan) == [
        ".: static (legacy code; approved by qa-lead, expires 2026-06-01)"
    ]


def test_listed_recipes_replace_detection(plan_for: Any) -> None:
    plan = plan_for(
        {"package.json": FRONT, "sub/requirements.txt": "webby", "qa.yaml": "recipes: [back]"}
    )
    [component] = plan.components
    assert ids(component) == ["back"]
    assert "recipes set by qa.yaml" in plan.notes[0]
    assert plan.uncovered == []


def test_an_unknown_stack_with_its_own_commands_is_covered(plan_for: Any) -> None:
    plan = plan_for({"qa.yaml": "app_type: api\ncommands: {unit: {tool: zig, run: zig test}}"})
    [component] = plan.components
    assert item(component, "unit").status == "ready"
    assert "using black-box testing" in plan.notes[0]


@pytest.mark.parametrize(
    ("files", "message"),
    [
        ({"web/package.json": FRONT, "qa.yaml": "app_type: web"}, "next to each stack"),
        (
            {"package.json": FRONT, "requirements.txt": "webby", "qa.yaml": "app_type: web"},
            "separate stacks",
        ),
    ],
)
def test_an_ambiguous_app_config_is_an_error(
    plan_for: Any, files: dict[str, str], message: str
) -> None:
    with pytest.raises(ContractError, match=message):
        plan_for(files)


# --- command line -------------------------------------------------------------


def test_cli_prints_markdown_or_writes_json(
    tmp_path: Path, recipes_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    app = tmp_path / "shop"
    app.mkdir()
    (app / "package.json").write_text(FRONT, encoding="utf-8")
    base = [str(app), "--recipes", str(recipes_dir)]
    assert qa_plan.main(base) == 0
    assert capsys.readouterr().out.startswith("# Test plan: shop\n")

    out = tmp_path / "new" / "plan.json"
    assert qa_plan.main([*base, "--format", "json", "--out", str(out), "--type", "pwa"]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["components"][0]["app_types"] == ["pwa"]


@pytest.mark.parametrize("extra", [["--type", "toaster"], ["--rulebook", "none.yaml"]])
def test_cli_explains_wrong_input(
    tmp_path: Path, recipes_dir: Path, capsys: pytest.CaptureFixture[str], extra: list[str]
) -> None:
    assert qa_plan.main([str(tmp_path), "--recipes", str(recipes_dir), *extra]) == 2
    assert capsys.readouterr().err.startswith("ERROR: ")
    assert qa_plan.main([str(tmp_path / "gone"), "--recipes", str(recipes_dir)]) == 2
