"""Offline tests for builds with several modules and for native folders inside mobile apps.

They use the shipped recipes, because the detect rules of those decide what is found.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from core.environments import get_environment
from core.polyglot.contracts import load_recipes, load_rulebook
from core.polyglot.planner import Plan, build_plan, to_markdown
from core.polyglot.runner import select
from core.polyglot.workspaces import find_builds

pytestmark = pytest.mark.core

RULEBOOK = load_rulebook()
RECIPES = load_recipes(RULEBOOK)
REACT = '"dependencies": {"react-dom": "19"}'


def plan(root: Path, files: dict[str, str]) -> Plan:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    return build_plan(root, RULEBOOK, RECIPES, root / "none")


def stacks(found: Plan) -> list[tuple[str, str, list[str]]]:
    """(folder, main recipe, modules covered by that run) of each component."""
    return [(c.path, c.recipes[0]["id"], c.modules) for c in found.components]


def unit_folders(found: Plan) -> list[str]:
    """Where `qa.py run --only unit` would really start a command."""
    return [s.folder for s in select(found, get_environment("local"), only=["unit"]).steps]


def pom(*modules: str) -> str:
    listed = "".join(f"<module>{m}</module>" for m in modules)
    namespace = 'xmlns="http://maven.apache.org/POM/4.0.0"'
    return f"<project {namespace}><modules>{listed}</modules></project>"


def test_maven_modules_run_once_at_the_top_and_other_projects_on_their_own(tmp_path: Path) -> None:
    found = plan(
        tmp_path,
        {
            "pom.xml": pom("core", "web/pom.xml"),
            "core/pom.xml": pom("deep"),
            "core/deep/pom.xml": pom(),
            "web/pom.xml": pom(),
            "tools/pom.xml": pom(),
        },
    )
    assert stacks(found) == [(".", "java", ["core", "core/deep", "web"])]
    assert found.components[0].also_in == ["tools"]
    assert unit_folders(found) == [".", "tools"]
    [component] = found.components
    # Surefire and JaCoCo write into each module.
    assert "**/target/*-reports/TEST-*.xml" in component.junit
    assert component.coverage[0] == "jacoco:**/target/site/jacoco/jacoco.xml"
    assert component.coverage[1].startswith("jacoco:tools/")
    assert "must also test `core/`, `core/deep/`, `web/`" in to_markdown(found)


def test_a_single_module_keeps_its_exact_report_path(tmp_path: Path) -> None:
    [component] = plan(tmp_path, {"pom.xml": pom()}).components
    assert component.coverage == ["jacoco:target/site/jacoco/jacoco.xml"]


@pytest.mark.parametrize("text", ["<project><modules>", '<!DOCTYPE p [<!ENTITY a "b">]><project/>'])
def test_a_broken_parent_pom_does_not_stop_the_plan(tmp_path: Path, text: str) -> None:
    found = plan(tmp_path, {"pom.xml": text, "a/pom.xml": pom()})
    assert unit_folders(found) == [".", "a"]


@pytest.mark.parametrize(
    ("settings", "text"),
    [
        ("settings.gradle.kts", 'include(\n  ":api", // the service\n  ":libs:money",\n)'),
        ("settings.gradle", "include 'api',\n        'libs:money'"),
        ("settings.gradle", "include ':api'\ninclude ':libs:money'"),
    ],
)
def test_gradle_modules_run_once_at_the_settings_folder(
    tmp_path: Path, settings: str, text: str
) -> None:
    module = 'plugins { kotlin("jvm") }'
    found = plan(
        tmp_path,
        {
            settings: text + '\n// include(":old")\nincludeBuild("plugins")',
            "api/build.gradle.kts": module,
            "libs/money/build.gradle.kts": module,
            "old/build.gradle.kts": module,
            "plugins/build.gradle.kts": module,
        },
    )
    assert stacks(found) == [(".", "kotlin", ["api", "libs/money"])]
    assert unit_folders(found) == [".", "old", "plugins"]


def test_a_library_module_inside_an_android_app_is_tested_from_the_top(tmp_path: Path) -> None:
    found = plan(
        tmp_path,
        {
            "settings.gradle.kts": 'include(":app", ":money")',
            "app/build.gradle.kts": 'id("com.android.application")',
            "money/build.gradle.kts": 'kotlin("jvm")',
        },
    )
    assert stacks(found) == [(".", "android", []), (".", "kotlin", ["money"])]
    assert found.components[1].app_types == ["library"]
    assert found.components[1].junit[0].startswith("**/build/")
    assert found.uncovered == []


@pytest.mark.parametrize(
    "files",
    [
        {"package.json": '{"workspaces": ["packages/*", "!packages/old"], ' + REACT + "}"},
        {"package.json": '{"workspaces": {"packages": ["./packages/ui"]}, ' + REACT + "}"},
        {
            "package.json": "{" + REACT + "}",
            "pnpm-workspace.yaml": "packages: ['packages/**', '!packages/old']",
        },
    ],
)
def test_npm_workspaces_of_the_same_stack_run_once(tmp_path: Path, files: dict[str, str]) -> None:
    member = "{" + REACT + "}"
    files |= {"packages/ui/package.json": member, "packages/old/package.json": member}
    found = plan(tmp_path, files)
    assert stacks(found) == [(".", "react-ts", ["packages/ui"])]
    assert unit_folders(found) == [".", "packages/old"]


def test_npm_workspaces_with_other_stacks_keep_their_own_run(tmp_path: Path) -> None:
    api = '{"dependencies": {"express": "5"}}'
    files = {"apps/web/package.json": "{" + REACT + "}", "apps/api/package.json": api}
    found = plan(tmp_path, {"package.json": '{"workspaces": ["apps/*"]}', **files})
    assert sorted(unit_folders(found)) == ["apps/api", "apps/web"]
    assert found.uncovered == []


@pytest.mark.parametrize("text", ["{", "[]", '{"workspaces": 3}', '{"workspaces": [1]}'])
def test_an_odd_package_json_has_no_workspaces(tmp_path: Path, text: str) -> None:
    (tmp_path / "a").mkdir()
    for name in ("package.json", "a/package.json"):
        (tmp_path / name).write_text(text, encoding="utf-8")
    assert find_builds(tmp_path, ["package.json", "a/package.json"])["npm"] == {}


def test_independent_apps_of_one_stack_each_run(tmp_path: Path) -> None:
    found = plan(
        tmp_path, {"a/package.json": "{" + REACT + "}", "b/package.json": "{" + REACT + "}"}
    )
    assert unit_folders(found) == ["a", "b"]


def test_go_modules_run_one_by_one_because_go_test_does_not_cross_them(tmp_path: Path) -> None:
    files = {"go.work": "use (\n./a\n./b\n)", "a/go.mod": "module a", "b/go.mod": "module b"}
    assert unit_folders(plan(tmp_path, files)) == ["a", "b"]


def test_a_cargo_workspace_runs_once(tmp_path: Path) -> None:
    files = {"Cargo.toml": "[workspace]\nmembers = ['a']", "Cargo.lock": "", "a/Cargo.toml": ""}
    found = plan(tmp_path, files)
    assert unit_folders(found) == ["."]
    assert found.uncovered == []


@pytest.mark.parametrize(
    ("solution", "text"),
    [
        ("Shop.sln", 'Project("{F}") = "Shop", "src\\Shop\\Shop.csproj", "{A}"'),
        ("Shop.slnx", '<Solution><Project Path="src/Shop/Shop.csproj" /></Solution>'),
    ],
)
def test_projects_of_a_dotnet_solution_are_covered(
    tmp_path: Path, solution: str, text: str
) -> None:
    files = {solution: text, "src/Shop/Shop.csproj": "", "other/Other.csproj": ""}
    found = plan(tmp_path, files)
    assert unit_folders(found) == ["."]
    assert found.uncovered == ["other/Other.csproj"]


def test_a_module_with_its_own_qa_yaml_stays_on_its_own(tmp_path: Path) -> None:
    own = "commands: {unit: {tool: own, run: own}}"
    files = {"pom.xml": pom("a", "b"), "a/pom.xml": pom(), "b/pom.xml": pom(), "a/qa.yaml": own}
    found = plan(tmp_path, files)
    assert stacks(found) == [(".", "java", ["b"]), ("a", "java", [])]


def test_a_qa_yaml_at_the_top_must_cover_other_stacks_of_the_build(tmp_path: Path) -> None:
    files = {
        "settings.gradle.kts": 'include(":app", ":money")',
        "app/build.gradle.kts": 'id("com.android.application")',
        "money/build.gradle.kts": 'kotlin("jvm")',
        "qa.yaml": "commands: {unit: {tool: Gradle, run: ./gradlew test}}",
    }
    found = plan(tmp_path, files)
    assert [name for _, name, _ in stacks(found)] == ["android"]
    assert "modules also use kotlin" in found.notes[0]


def test_modules_that_list_each_other_or_live_outside_do_not_loop(tmp_path: Path) -> None:
    files = {"a/pom.xml": pom("b", "../c", "."), "a/b/pom.xml": pom("..", "."), "c/pom.xml": pom()}
    found = plan(tmp_path, files)
    assert stacks(found) == [("a", "java", ["a/b"]), ("c", "java", [])]


# --- native folders inside cross-platform apps ----------------------------------

NATIVE = {
    "android/settings.gradle.kts": 'include(":app")',
    "android/app/build.gradle.kts": 'id("com.android.application")',
    "android/build.gradle.kts": "",
    "ios/Runner.xcodeproj/project.pbxproj": "",
}
FLUTTER = {
    "pubspec.yaml": "dependencies:\n  flutter:\n    sdk: flutter\n",
    "macos/Runner.xcodeproj/project.pbxproj": "",
    "linux/CMakeLists.txt": "project(runner)",
    "windows/CMakeLists.txt": "project(runner)",
    "web/index.html": "",
    **NATIVE,
}
REACT_NATIVE = {"package.json": '{"dependencies": {"react-native": "1"}}', **NATIVE}


@pytest.mark.parametrize("base", ["", "apps/phone/"])
@pytest.mark.parametrize(("name", "files"), [("flutter", FLUTTER), ("react-native", REACT_NATIVE)])
def test_native_folders_belong_to_the_mobile_app(
    tmp_path: Path, base: str, name: str, files: dict[str, str]
) -> None:
    found = plan(tmp_path, {f"{base}{path}": text for path, text in files.items()})
    assert stacks(found) == [(base.rstrip("/") or ".", name, [])]
    assert found.uncovered == []


def test_an_android_app_beside_a_flutter_app_is_still_found(tmp_path: Path) -> None:
    files = {f"phone/{path}": text for path, text in FLUTTER.items()}
    files["android/app/build.gradle.kts"] = 'id("com.android.application")'
    assert [name for _, name, _ in stacks(plan(tmp_path, files))] == ["android", "flutter"]


def test_a_native_folder_with_its_own_qa_yaml_is_kept(tmp_path: Path) -> None:
    files = {**REACT_NATIVE, "android/qa.yaml": "app_type: mobile"}
    assert [name for _, name, _ in stacks(plan(tmp_path, files))] == ["react-native", "android"]
