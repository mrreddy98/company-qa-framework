"""Offline tests for scripts/qa.py: choosing and running commands in each environment."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from core.polyglot.contracts import Recipe, Rulebook, load_recipe, load_rulebook
from core.polyglot.planner import STAGES
from scripts import qa, qa_gate

pytestmark = pytest.mark.core

ROOT = Path(__file__).resolve().parents[1]
# Each command notes its name and environment, so the tests see what really ran.
CODE = "import os; open('ran.txt', 'a').write('{}:' + os.environ['QA_ENV'] + ' ')"
NOTE = f'"{sys.executable}" -c "{CODE}"'


@pytest.fixture(autouse=True)
def only_the_shipped_web_recipe(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep these tests independent of the recipes of other stacks."""

    def load(rulebook: Rulebook) -> dict[str, Recipe]:
        return {"web-any": load_recipe(ROOT / "recipes" / "web-any", rulebook)}

    monkeypatch.setattr(qa, "load_recipes", load)
    monkeypatch.setattr(qa_gate, "load_recipes", load)


def make_app(tmp_path: Path, commands: dict[str, str], extra: str = "") -> Path:
    """An invented app in its own folder, outside the framework."""
    app = tmp_path / "another-repo"
    app.mkdir()
    lines = ["app_type: api", "commands:"]
    lines += [f"  {k}: {{tool: own, run: {json.dumps(run)}}}" for k, run in commands.items()]
    (app / "qa.yaml").write_text("\n".join(lines) + "\n" + extra, encoding="utf-8")
    return app


def only_in(environment: str, category: str, run: str) -> str:
    override = {environment: {"commands": {category: {"tool": "own", "run": run}}}}
    return f"environments: {json.dumps(override)}\n"


def ran(app: Path) -> list[str]:
    path = app / "ran.txt"
    return path.read_text(encoding="utf-8").split() if path.exists() else []


def test_run_shows_each_command_and_sets_the_environment(
    tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    app = make_app(tmp_path, {"unit": NOTE.format("unit"), "api": NOTE.format("api")})
    assert qa.main(["run", str(app), "--env", "local"]) == 0
    assert ran(app) == ["unit:local", "api:local"]
    out = capfd.readouterr().out
    assert "[1/2] unit in .\n$ " in out
    assert "2 of 2 commands passed" in out
    assert "static (no command)" in out


def test_commands_can_find_the_framework(tmp_path: Path, capfd: pytest.CaptureFixture[str]) -> None:
    show = f'"{sys.executable}" -c "import os; print(os.environ[\'QA_HOME\'])"'
    app = make_app(tmp_path, {"unit": show})
    assert qa.main(["run", str(app), "--env", "local"]) == 0
    assert f"\n{ROOT}\n" in capfd.readouterr().out


def test_run_continues_after_a_failure_and_reports_it(
    tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    app = make_app(tmp_path, {"static": "exit 3", "unit": NOTE.format("unit")})
    assert qa.main(["run", str(app), "--env", "local"]) == 1
    assert ran(app) == ["unit:local"]
    out = capfd.readouterr().out
    assert "FAILED with exit code 3" in out
    assert "1 of 2 commands passed" in out


def test_stage_includes_earlier_stages_and_only_ignores_the_stage(tmp_path: Path) -> None:
    commands = {k: NOTE.format(k) for k in ("unit", "api", "performance")}
    app = make_app(tmp_path, commands)
    assert qa.main(["run", str(app), "--env", "local", "--stage", "merge"]) == 0
    assert ran(app) == ["unit:local", "api:local"]
    (app / "ran.txt").unlink()
    assert qa.main(["run", str(app), "--env", "local", "--only", "performance"]) == 0
    assert ran(app) == ["performance:local"]


def test_a_command_shared_by_categories_runs_once(tmp_path: Path) -> None:
    app = make_app(tmp_path, {"unit": NOTE.format("all"), "integration": NOTE.format("all")})
    assert qa.main(["run", str(app), "--env", "local"]) == 0
    assert ran(app) == ["all:local"]


def test_an_environment_runs_only_what_it_allows_with_its_own_command(tmp_path: Path) -> None:
    extra = only_in("stage", "api", NOTE.format("stage-api"))
    app = make_app(tmp_path, {"unit": NOTE.format("unit"), "api": NOTE.format("api")}, extra)
    assert qa.main(["run", str(app), "--env", "stage"]) == 0
    assert ran(app) == ["stage-api:staging"]


def test_a_waived_category_is_not_run(tmp_path: Path) -> None:
    extra = "waivers: {unit: {reason: x, approved_by: y, expires: 2999-01-01}}\n"
    app = make_app(tmp_path, {"unit": NOTE.format("unit"), "api": NOTE.format("api")}, extra)
    assert qa.main(["run", str(app), "--env", "local"]) == 0
    assert ran(app) == ["api:local"]


@pytest.mark.parametrize("name", ["prod", "production", "PROD"])
def test_production_never_uses_a_default_command(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    app = make_app(tmp_path, {"api": NOTE.format("api"), "e2e": NOTE.format("e2e")})
    assert qa.main(["run", str(app), "--env", name]) == 2
    assert ran(app) == []
    assert "no prod command in qa.yaml" in capsys.readouterr().err


def test_production_runs_its_own_command_and_warns(
    tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    extra = only_in("prod", "api", NOTE.format("smoke"))
    app = make_app(tmp_path, {"api": NOTE.format("api"), "e2e": NOTE.format("e2e")}, extra)
    assert qa.main(["run", str(app), "--env", "prod"]) == 0
    assert ran(app) == ["smoke:prod"]
    out = capfd.readouterr().out
    assert "[prod-safe]" in out
    assert "read-only test account" in out
    assert "e2e (no prod command in qa.yaml)" in out
    # Asking for one that may not run refuses everything, also when another one could run.
    assert qa.main(["run", str(app), "--env", "prod", "--only", "api", "performance"]) == 2
    assert qa.main(["run", str(app), "--env", "prod", "--only", "e2e"]) == 2
    assert ran(app) == ["smoke:prod"]


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--env", "prd"], "Unknown QA_ENV"),
        (["--env", "local", "--only", "smoke"], "unknown category"),
        (["--env", "local", "--only", "device"], "not in this app's plan"),
        (["--env", "local", "--only", "exploratory"], "by hand"),
        (["--env", "dev", "--only", "unit"], "not allowed in dev"),
    ],
)
def test_run_refuses_what_it_cannot_do(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], args: list[str], message: str
) -> None:
    app = make_app(tmp_path, {"unit": NOTE.format("unit")})
    assert qa.main(["run", str(app), *args]) == 2
    assert message in capsys.readouterr().err
    assert ran(app) == []


def test_the_environment_must_be_named(tmp_path: Path) -> None:
    with pytest.raises(SystemExit) as stopped:
        qa.main(["run", str(tmp_path)])
    assert stopped.value.code == 2


def test_gate_with_app_fails_on_uncovered_categories_and_lists_waivers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    keys = [k for k in planner_required("api", "pr") if k != "static"]
    waiver = "{reason: legacy, approved_by: qa-lead, expires: 2999-01-01}"
    app = make_app(tmp_path, {k: "true" for k in keys}, f"waivers: {{static: {waiver}}}\n")
    (app / "junit.xml").write_text('<testsuite><testcase name="ok"/></testsuite>', encoding="utf-8")
    monkeypatch.chdir(app)
    args = ["gate", "--app", ".", "--junit", "junit.xml", "--no-coverage", "test"]
    args += ["--json", "gate.json", "--stage"]
    assert qa.main([*args, "pr"]) == 0
    record = json.loads(Path("gate.json").read_text(encoding="utf-8"))
    assert record["app"] == "another-repo"
    assert record["waivers"] == [".: static (legacy; approved by qa-lead, expires 2999-01-01)"]
    capsys.readouterr()

    assert qa.main([*args, "merge"]) == 1
    assert "api is not covered" in capsys.readouterr().out
    (app / "engine").mkdir()
    (app / "engine" / "Cargo.toml").touch()
    assert qa.main([*args, "pr"]) == 1
    assert "engine/Cargo.toml: no recipe covers this project" in capsys.readouterr().out


def planner_required(app_type: str, stage: str) -> list[str]:
    due = STAGES[: STAGES.index(stage) + 1]
    return [
        key
        for key, category in load_rulebook().categories.items()
        if category.level_for((app_type,)) == "required" and category.stage in due
    ]


def test_qa_passes_plan_on_and_explains_itself(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert qa.main([]) == 2
    assert qa.main(["--help"]) == 0
    assert "qa.py run APP --env local" in capsys.readouterr().out
    assert qa.main(["plan", str(tmp_path / "gone"), "--recipes", str(tmp_path)]) == 2


def test_the_gate_script_works_from_another_repository(tmp_path: Path) -> None:
    """Runs the real script with the app's folder as working directory."""
    app = tmp_path / "another-repo"
    (app / "reports").mkdir(parents=True)
    (app / "reports" / "a.xml").write_text(
        '<testsuite><testcase name="[P0] ok"/></testsuite>', encoding="utf-8"
    )
    (app / "lcov.info").write_text("SF:a\nDA:1,1\nend_of_record\n", encoding="utf-8")
    command = [sys.executable, str(ROOT / "scripts" / "qa.py"), "gate", "--junit", "reports/*.xml"]
    done = subprocess.run(
        [*command, "--coverage", "lcov:lcov.info"], cwd=app, capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    assert "Quality gate: PASSED" in done.stdout
