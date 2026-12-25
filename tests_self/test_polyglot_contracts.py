"""Offline tests for the rulebook, recipe and qa.yaml loaders."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

import pytest
import yaml

from core.polyglot.contracts import (
    ContractError,
    Waiver,
    load_app_config,
    load_recipe,
    load_recipes,
    load_rulebook,
    resolve_extends,
)

pytestmark = pytest.mark.core

RULEBOOK = load_rulebook()


def recipe_data(recipe_id: str, **changes: Any) -> dict[str, Any]:
    data: dict[str, Any] = {
        "id": recipe_id,
        "name": "Demo",
        "languages": ["demo"],
        "versions": {"supported": ["1"], "tested": ["1.2"]},
        "app_types": ["api"],
        "detect": {"files": ["demo.txt"]},
        "priority": 10,
        "commands": {"unit": {"tool": "demo", "run": "demo test"}},
        "reports": {
            "junit": ["reports/*.xml"],
            "coverage": {"format": "lcov", "path": "lcov.info"},
        },
        "verified": True,
    }
    data.update(changes)
    return {key: value for key, value in data.items() if value is not None}


def write_recipe(root: Path, recipe_id: str, **changes: Any) -> Path:
    folder = root / recipe_id
    folder.mkdir(parents=True)
    text = yaml.safe_dump(recipe_data(recipe_id, **changes))
    (folder / "recipe.yaml").write_text(text, encoding="utf-8")
    return folder


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "qa.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_shipped_rulebook_and_these_recipes_are_valid() -> None:
    assert RULEBOOK.categories["unit"].level_for(("api",)) == "required"
    assert RULEBOOK.categories["visual"].level_for(("web",)) == "recommended"
    assert RULEBOOK.categories["visual"].level_for(("api",)) == "n/a"
    root = Path(__file__).resolve().parents[1] / "recipes"
    for name in ("web-any", "react-ts", "node-api", "pwa"):
        assert load_recipe(root / name, RULEBOOK).id == name


def test_levels_use_the_strictest_of_several_app_types() -> None:
    assert RULEBOOK.categories["resilience"].level_for(("pwa", "api")) == "required"


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"commands": {"smoke": {"tool": "x", "run": "x"}}}, "unknown category"),
        ({"alternatives": {"smoke": ["x"]}}, "unknown category"),
        ({"app_types": ["website"]}, "unknown app type"),
        ({"id": "other"}, "must equal the folder name"),
        ({"reports": {"junit": ["a.xml"], "coverage": {"format": "clover", "path": "c"}}}, "lcov"),
        ({"reports": {"junit": ["a.xml"]}}, "must declare reports.coverage"),
        ({"reports": {"junit": []}}, "at least 1 item"),
        ({"reports": {"junit": ["../a.xml"]}}, "inside the app"),
        ({"reports": {"junit": ["/tmp/a.xml"]}}, "inside the app"),
        ({"detect": {}}, "detect needs at least one"),
        ({"detect": {"contains": {"package.json": []}}}, "at least 1 item"),
        ({"extend": ["base"]}, "extend"),
        ({"verified": "yes"}, "valid boolean"),
        ({"versions": None}, "Field required"),
        ({"versions": {"supported": ["1"], "tested": []}}, "verified: true needs"),
        ({"versions": {"supported": ["1"], "tested": ["11"]}}, "not in supported"),
        ({"versions": {"supported": [3.1], "tested": []}, "verified": False}, "valid string"),
        ({"commands": {"unit": {"tool": "x", "run": " "}}}, "at least 1 character"),
    ],
)
def test_a_recipe_that_breaks_the_contract_is_rejected(
    tmp_path: Path, change: dict[str, Any], message: str
) -> None:
    folder = write_recipe(tmp_path, "demo", **change)
    with pytest.raises(ContractError, match=message):
        load_recipe(folder, RULEBOOK)


def test_a_black_box_recipe_needs_no_coverage(tmp_path: Path) -> None:
    commands = {"e2e": {"tool": "x", "run": "x"}}
    folder = write_recipe(tmp_path, "demo", commands=commands, reports={"junit": ["a.xml"]})
    assert load_recipe(folder, RULEBOOK).reports.coverage is None


def test_extends_resolves_nearest_first_without_repeats(tmp_path: Path) -> None:
    write_recipe(tmp_path, "base")
    write_recipe(tmp_path, "left", extends=["base"])
    write_recipe(tmp_path, "right", extends=["base"])
    write_recipe(tmp_path, "top", extends=["left", "right"])
    recipes = load_recipes(RULEBOOK, tmp_path)
    assert [r.id for r in resolve_extends("top", recipes)] == ["top", "left", "base", "right"]


@pytest.mark.parametrize(
    ("extends", "message"),
    [
        ({"a": ["b"], "b": ["a"]}, "cycle: a -> b -> a"),
        ({"a": ["a"]}, "cycle"),
        ({"a": ["x"]}, "x"),
    ],
)
def test_broken_extends_is_rejected(
    tmp_path: Path, extends: dict[str, list[str]], message: str
) -> None:
    for name, parents in extends.items():
        write_recipe(tmp_path, name, extends=parents)
    with pytest.raises(ContractError, match=message):
        load_recipes(RULEBOOK, tmp_path)


def test_missing_files_and_folders_are_named(tmp_path: Path) -> None:
    (tmp_path / "empty").mkdir()
    with pytest.raises(ContractError, match=r"recipe\.yaml: file not found"):
        load_recipes(RULEBOOK, tmp_path)
    with pytest.raises(ContractError, match="directory not found"):
        load_recipes(RULEBOOK, tmp_path / "nowhere")


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("department: security", "department: magic", "unknown department"),
        ("required: [pwa]", "required: [toaster]", "unknown app type"),
        (
            "required: [pwa], recommended: [mobile]",
            "required: [pwa], recommended: [pwa]",
            "and rec",
        ),
        ("min_tests: 1 ", "min_tests: 0 ", "greater than or equal to 1"),
        ("min_line_coverage: 80.0", "min_line_coverage: 800", "less than or equal to 100"),
        ("version: 1", "version: 1\nversion: 1", "duplicate key 'version' on line"),
        ("version: 1", "version: [", "while parsing"),
        ("version: 1", "version: 2", "Input should be 1"),
    ],
)
def test_a_broken_rulebook_is_rejected(tmp_path: Path, old: str, new: str, message: str) -> None:
    text = (Path(__file__).resolve().parents[1] / "rulebook" / "rulebook.yaml").read_text("utf-8")
    assert old in text
    path = tmp_path / "rulebook.yaml"
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    with pytest.raises(ContractError, match=message):
        load_rulebook(path)


def test_yaml_cannot_create_python_objects(tmp_path: Path) -> None:
    path = write_config(tmp_path, "app_type: !!python/object/apply:os.getcwd []")
    with pytest.raises(ContractError, match="could not determine a constructor"):
        load_app_config(path, RULEBOOK, {})


def test_a_full_app_config_loads_and_environment_aliases_are_resolved(tmp_path: Path) -> None:
    write_recipe(tmp_path / "recipes", "demo")
    recipes = load_recipes(RULEBOOK, tmp_path / "recipes")
    path = write_config(
        tmp_path,
        """
app_type: web
recipes: [demo]
commands: {unit: {tool: Jest, run: npx jest --ci}}
reports: {junit: [out/junit.xml], coverage: {format: cobertura, path: out/c.xml}}
waivers: {visual: {reason: none, approved_by: qa-lead, expires: 2027-03-31}}
environments: {stage: {commands: {e2e: {tool: Playwright, run: npm run e2e}}}}
""",
    )
    config = load_app_config(path, RULEBOOK, recipes)
    assert config.app_type == ["web"]
    assert config.waivers["visual"].expires == date(2027, 3, 31)
    assert list(config.environments) == ["staging"]


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("gates: {min_pass_rate: 1}", "gates cannot be set by an app"),
        ("colour: blue", "colour"),
        ("app_type: website", "unknown app type"),
        ("recipes: [ghost]", "unknown recipe"),
        ("waivers: {smoke: {}}", "unknown category"),
        ("waivers: {visual: {approver: me}}", "approver"),
        ("waivers: {visual: {expires: soon}}", "valid date"),
        ("reports: {coverage: {format: xml, path: a}}", "lcov"),
        ("environments: {prd: {commands: {e2e: {tool: x, run: x}}}}", "Unknown QA_ENV"),
        ("environments: {prod: {commands: {performance: {tool: x, run: x}}}}", "may not run in"),
        (
            "environments:\n"
            "  stage: {commands: {e2e: {tool: x, run: x}}}\n"
            "  staging: {commands: {e2e: {tool: x, run: x}}}",
            "defined twice",
        ),
        ("- a list", "valid dictionary"),
    ],
)
def test_a_wrong_app_config_is_rejected(tmp_path: Path, text: str, message: str) -> None:
    with pytest.raises(ContractError, match=message):
        load_app_config(write_config(tmp_path, text), RULEBOOK, {})


@pytest.mark.parametrize(
    ("waiver", "problem"),
    [
        ({"reason": "r", "approved_by": "a", "expires": date(2026, 6, 2)}, None),
        ({"reason": "r", "approved_by": "a", "expires": date(2026, 6, 1)}, None),
        ({"reason": "r", "approved_by": "a", "expires": date(2026, 5, 31)}, "expired on"),
        ({"approved_by": "a", "expires": date(2026, 6, 2)}, "missing reason"),
        ({"reason": " "}, "missing reason, approved_by, expires"),
    ],
)
def test_waivers_count_only_when_complete_and_in_date(
    waiver: dict[str, Any], problem: str | None
) -> None:
    found = Waiver(**waiver).problem(date(2026, 6, 1))
    assert found is None if problem is None else problem in (found or "")
