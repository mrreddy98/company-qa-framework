"""Typed loaders for `rulebook.yaml`, `recipes/<id>/recipe.yaml` and an app's `qa.yaml`.

Every rule in `rulebook/CONTRACT.md` that a machine can check is checked here, so a broken
file stops with one readable message instead of producing a wrong test plan.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path, PurePosixPath
from typing import Annotated, Any, Literal, TypeVar

import yaml
from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StringConstraints,
    ValidationError,
    model_validator,
)

from core.environments import get_environment

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RULEBOOK = ROOT / "rulebook" / "rulebook.yaml"
DEFAULT_RECIPES_DIR = ROOT / "recipes"
APP_CONFIG_NAME = "qa.yaml"

CoverageFormat = Literal["lcov", "cobertura", "jacoco"]
Level = Literal["required", "recommended", "n/a"]


class ContractError(ValueError):
    """The rulebook, a recipe or a qa.yaml breaks the contract."""


def _relative_path(value: str) -> str:
    if value.startswith("/") or "\\" in value or ".." in PurePosixPath(value).parts:
        raise ValueError(f"{value!r} must be a forward-slash path inside the app")
    return value


Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
AppPath = Annotated[Text, AfterValidator(_relative_path)]
Percent = Annotated[float, Field(ge=0, le=100)]
Count = Annotated[StrictInt, Field(ge=0)]


class _Model(BaseModel):
    # extra="forbid" turns a typo such as `extend:` into an error instead of a silent no-op.
    model_config = ConfigDict(extra="forbid", frozen=True)


class Category(_Model):
    title: Text
    department: Text
    stage: Literal["pr", "merge", "nightly", "release"]
    method: Literal["auto", "manual", "both"]
    required: list[Text]
    recommended: list[Text]

    def level_for(self, app_types: tuple[str, ...]) -> Level:
        """Strictest level across the given app types."""
        if any(t in self.required for t in app_types):
            return "required"
        if any(t in self.recommended for t in app_types):
            return "recommended"
        return "n/a"


class Gates(_Model):
    min_pass_rate: Percent
    max_flake_rate: Percent
    max_p0_failures: Count
    max_p1_failures: Count
    min_line_coverage: Percent
    min_tests: Annotated[StrictInt, Field(ge=1)]


class Rulebook(_Model):
    version: Literal[1]
    departments: dict[Text, Text]
    app_types: dict[Text, Text]
    categories: dict[Text, Category]
    gates: Gates

    @model_validator(mode="after")
    def _check_references(self) -> Rulebook:
        for key, category in self.categories.items():
            if category.department not in self.departments:
                raise ValueError(f"category {key!r}: unknown department {category.department!r}")
            if unknown := {*category.required, *category.recommended} - self.app_types.keys():
                raise ValueError(f"category {key!r}: unknown app type {sorted(unknown)}")
            if both := set(category.required) & set(category.recommended):
                raise ValueError(f"category {key!r}: {sorted(both)} is required and recommended")
        return self


class Detect(_Model):
    files: list[AppPath] = []
    contains: dict[AppPath, Annotated[list[Text], Field(min_length=1)]] = {}

    @model_validator(mode="after")
    def _not_empty(self) -> Detect:
        if not self.files and not self.contains:
            raise ValueError("detect needs at least one entry in files or contains")
        return self


class Command(_Model):
    tool: Text
    run: Text


class CoverageReport(_Model):
    format: CoverageFormat
    path: AppPath


class Reports(_Model):
    junit: Annotated[list[AppPath], Field(min_length=1)]
    coverage: CoverageReport | None = None


class Versions(_Model):
    """Quote versions in YAML: an unquoted 3.10 is the number 3.1 and is rejected."""

    supported: Annotated[list[Text], Field(min_length=1)]
    tested: list[Text]

    @model_validator(mode="after")
    def _tested_is_supported(self) -> Versions:
        for version in self.tested:
            if not any(version == s or version.startswith(f"{s}.") for s in self.supported):
                raise ValueError(f"tested version {version!r} is not in supported")
        return self


class Recipe(_Model):
    id: Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")]
    name: Text
    languages: Annotated[list[Text], Field(min_length=1)]
    versions: Versions
    app_types: Annotated[list[Text], Field(min_length=1)]
    detect: Detect
    priority: StrictInt
    extends: list[Text] = []
    commands: Annotated[dict[Text, Command], Field(min_length=1)]
    alternatives: dict[Text, Annotated[list[Text], Field(min_length=1)]] = {}
    reports: Reports
    verified: StrictBool

    @model_validator(mode="after")
    def _check_claims(self) -> Recipe:
        # Black-box recipes drive a deployed app and cannot see its source lines.
        if "unit" in self.commands and self.reports.coverage is None:
            raise ValueError("a recipe with a unit command must declare reports.coverage")
        if self.verified and not self.versions.tested:
            raise ValueError("verified: true needs at least one entry in versions.tested")
        return self


class Waiver(_Model):
    """Fields are optional so that an incomplete waiver is reported as a gap, not a crash."""

    reason: str = ""
    approved_by: str = ""
    expires: date | None = None

    def problem(self, today: date) -> str | None:
        """Why this waiver does not count, or None when it is valid."""
        missing = [
            name
            for name, value in (
                ("reason", self.reason.strip()),
                ("approved_by", self.approved_by.strip()),
                ("expires", self.expires),
            )
            if not value
        ]
        if missing:
            return f"waiver is missing {', '.join(missing)}"
        if self.expires is not None and self.expires < today:
            return f"waiver expired on {self.expires}"
        return None


class AppReports(_Model):
    junit: Annotated[list[AppPath], Field(min_length=1)] | None = None
    coverage: CoverageReport | None = None


class EnvironmentOverride(_Model):
    commands: Annotated[dict[Text, Command], Field(min_length=1)]


def _as_list(value: Any) -> Any:
    return [value] if isinstance(value, str) else value


class AppConfig(_Model):
    """An app's optional `qa.yaml`: it changes tools, never the gates."""

    app_type: Annotated[list[Text], BeforeValidator(_as_list)] = []
    recipes: list[Text] = []
    commands: dict[Text, Command] = {}
    reports: AppReports = AppReports()
    waivers: dict[Text, Waiver] = {}
    environments: dict[Text, EnvironmentOverride] = {}

    @model_validator(mode="before")
    @classmethod
    def _no_gates(cls, data: Any) -> Any:
        if isinstance(data, dict) and "gates" in data:
            raise ValueError("gates cannot be set by an app; they live in the rulebook")
        return data


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate keys, which YAML would silently overwrite."""


def _unique_mapping(loader: _UniqueKeyLoader, node: yaml.MappingNode) -> dict[Any, Any]:
    seen: set[Any] = set()
    for key_node, _ in node.value:
        if isinstance(key_node, yaml.ScalarNode):
            if key_node.value in seen:
                line = key_node.start_mark.line + 1
                raise ContractError(f"duplicate key {key_node.value!r} on line {line}")
            seen.add(key_node.value)
    return loader.construct_mapping(node, deep=True)


_UniqueKeyLoader.add_constructor(yaml.resolver.Resolver.DEFAULT_MAPPING_TAG, _unique_mapping)

_M = TypeVar("_M", bound=BaseModel)


def _load(path: Path, model: type[_M]) -> _M:
    try:
        # _UniqueKeyLoader is a SafeLoader: it cannot construct arbitrary objects.
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)
        return model.model_validate(data)
    except FileNotFoundError as exc:
        raise ContractError(f"{path}: file not found") from exc
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(map(str, e['loc'])) or 'file'}: {e['msg']}" for e in exc.errors()
        )
        raise ContractError(f"{path}: {details}") from exc
    except (ContractError, yaml.YAMLError, OSError, UnicodeDecodeError) as exc:
        raise ContractError(f"{path}: {exc}") from exc


def _check_known(path: Path, kind: str, used: list[str], known: dict[str, Any]) -> None:
    if unknown := sorted(set(used) - known.keys()):
        raise ContractError(f"{path}: unknown {kind} {unknown}; known: {sorted(known)}")


def load_rulebook(path: Path = DEFAULT_RULEBOOK) -> Rulebook:
    return _load(path, Rulebook)


def load_recipe(folder: Path, rulebook: Rulebook) -> Recipe:
    path = folder / "recipe.yaml"
    recipe = _load(path, Recipe)
    if recipe.id != folder.name:
        raise ContractError(f"{path}: id {recipe.id!r} must equal the folder name {folder.name!r}")
    _check_known(path, "app type", recipe.app_types, rulebook.app_types)
    _check_known(path, "category", [*recipe.commands, *recipe.alternatives], rulebook.categories)
    return recipe


def load_recipes(rulebook: Rulebook, directory: Path = DEFAULT_RECIPES_DIR) -> dict[str, Recipe]:
    """Load every recipe folder and check that all `extends` references resolve."""
    if not directory.is_dir():
        raise ContractError(f"{directory}: recipes directory not found")
    folders = sorted(p for p in directory.iterdir() if p.is_dir() and not p.name.startswith("."))
    recipes = {folder.name: load_recipe(folder, rulebook) for folder in folders}
    for recipe_id in recipes:
        resolve_extends(recipe_id, recipes)
    return recipes


def _resolve_environments(path: Path, config: AppConfig) -> dict[str, EnvironmentOverride]:
    """Replace aliases by real names, so `stage` and `production` cannot be missed later."""
    resolved: dict[str, EnvironmentOverride] = {}
    for name, override in config.environments.items():
        try:
            environment = get_environment(name)
        except ValueError as exc:
            raise ContractError(f"{path}: {exc}") from exc
        if environment.name in resolved:
            raise ContractError(f"{path}: environment {environment.name!r} is defined twice")
        if banned := sorted(override.commands.keys() - environment.allowed):
            raise ContractError(f"{path}: {banned} may not run in {environment.name}")
        resolved[environment.name] = override
    return resolved


def load_app_config(path: Path, rulebook: Rulebook, recipes: dict[str, Recipe]) -> AppConfig:
    config = _load(path, AppConfig)
    _check_known(path, "app type", config.app_type, rulebook.app_types)
    _check_known(path, "recipe", config.recipes, recipes)
    used = [*config.commands, *config.waivers]
    used += [key for e in config.environments.values() for key in e.commands]
    _check_known(path, "category", used, rulebook.categories)
    return config.model_copy(update={"environments": _resolve_environments(path, config)})


def resolve_extends(recipe_id: str, recipes: dict[str, Recipe]) -> list[Recipe]:
    """Return the recipe followed by everything it extends, nearest first, without repeats."""
    resolved: list[Recipe] = []

    def visit(current: str, trail: tuple[str, ...]) -> None:
        if current in trail:
            raise ContractError(f"extends cycle: {' -> '.join((*trail, current))}")
        if current not in recipes:
            raise ContractError(f"{' -> '.join(trail) or 'request'}: unknown recipe {current!r}")
        recipe = recipes[current]
        if recipe not in resolved:
            resolved.append(recipe)
        for parent in recipe.extends:
            visit(parent, (*trail, current))

    visit(recipe_id, ())
    return resolved
