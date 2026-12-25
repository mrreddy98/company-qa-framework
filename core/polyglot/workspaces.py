"""Find projects that belong to one build, so their tests are not run once per module.

Reads Maven `<modules>`, Gradle settings, npm/pnpm workspaces and .NET solutions. Two others
need nothing here: the Rust recipe matches only the workspace root, and in a Go workspace
`go test ./...` does not reach other modules, so each Go module has to run on its own.
"""

from __future__ import annotations

import json
import posixpath
import re
from collections.abc import Callable, Iterable
from fnmatch import fnmatch
from pathlib import Path, PurePosixPath

import yaml

from core.polyglot.detect import glob_to_regex, is_below, read_text
from core.polyglot.xml_safe import ReportError, parse_xml

# Build tool -> names of the file every project of that tool has.
PROJECT_FILES = {
    "maven": ("pom.xml",),
    "gradle": ("build.gradle", "build.gradle.kts"),
    "npm": ("package.json",),
    "dotnet": ("*.csproj", "*.fsproj"),
}
Builds = dict[str, dict[str, str]]  # build tool -> module folder -> folder of the build


def _maven(path: Path, _folders: Iterable[str]) -> list[str]:
    try:
        modules = [m.text or "" for m in parse_xml(path).iterfind(".//modules/module")]
    except ReportError:
        return []  # Maven will report the broken file better than we can
    return [str(PurePosixPath(m).parent) if m.endswith(".xml") else m for m in modules]


def _gradle(path: Path, _folders: Iterable[str]) -> list[str]:
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", read_text(path), flags=re.DOTALL)
    # include(":app", ":lib:core") or include 'app', 'lib'. Not includeBuild: a separate build.
    calls = re.findall(r"""\binclude\b\s*\(?((?:\s*["'][^"'\n]+["']\s*,?)+)""", text)
    names = [name for call in calls for name in re.findall(r"""["']([^"']+)["']""", call)]
    return [name.strip(":").replace(":", "/") for name in names]


def _npm_patterns(path: Path) -> list[str]:
    text = read_text(path)
    try:
        if path.name == "package.json":
            found = json.loads(text).get("workspaces", [])
        else:
            found = yaml.safe_load(text)
        if isinstance(found, dict):
            found = found.get("packages", [])
    except (ValueError, AttributeError, yaml.YAMLError):
        return []
    return [p for p in found if isinstance(p, str)] if isinstance(found, list) else []


def _npm(path: Path, folders: Iterable[str]) -> list[str]:
    wanted, unwanted = [], []
    for pattern in _npm_patterns(path):
        target = unwanted if pattern.startswith("!") else wanted
        target.append(re.compile(glob_to_regex(posixpath.normpath(pattern.lstrip("!")))))
    chosen = [f for f in folders if any(p.fullmatch(f) for p in wanted)]
    return [f for f in chosen if not any(p.fullmatch(f) for p in unwanted)]


def _dotnet(path: Path, _folders: Iterable[str]) -> list[str]:
    projects = re.findall(r'"([^"]+\.(?:cs|fs)proj)"', read_text(path))
    return [str(PurePosixPath(p.replace("\\", "/")).parent) for p in projects]


_READERS: dict[str, tuple[str, Callable[[Path, Iterable[str]], list[str]]]] = {
    "pom.xml": ("maven", _maven),
    "settings.gradle": ("gradle", _gradle),
    "settings.gradle.kts": ("gradle", _gradle),
    "package.json": ("npm", _npm),
    "pnpm-workspace.yaml": ("npm", _npm),
    "*.sln": ("dotnet", _dotnet),
    "*.slnx": ("dotnet", _dotnet),
}


def find_builds(root: Path, files: list[str]) -> Builds:
    """Map every module to the folder of its outermost build."""
    projects: dict[str, set[str]] = {
        tool: {
            PurePosixPath(f).parent.as_posix()
            for f in files
            if any(fnmatch(PurePosixPath(f).name, name) for name in names)
        }
        for tool, names in PROJECT_FILES.items()
    }
    builds: Builds = {tool: {} for tool in PROJECT_FILES}
    for file in files:
        path = PurePosixPath(file)
        for name, (tool, read) in _READERS.items():
            if not fnmatch(path.name, name):
                continue
            base = path.parent.as_posix()
            inside = [posixpath.relpath(p, base) for p in sorted(projects[tool])]
            for module in read(root / file, [p for p in inside if not p.startswith(".")]):
                folder = posixpath.normpath(posixpath.join(base, module))
                # A module outside ("../x") writes its reports outside too, so it runs alone.
                if folder in projects[tool] and is_below(folder, base):
                    builds[tool].setdefault(folder, base)
    return {
        tool: {module: _outermost(module, owners) for module in owners}
        for tool, owners in builds.items()
    }


def _outermost(module: str, owners: dict[str, str]) -> str:
    # Ends always: an owner is above its module.
    while module in owners:
        module = owners[module]
    return module
