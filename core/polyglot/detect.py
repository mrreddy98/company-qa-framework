"""Find which recipes match which folders of an app.

Only file names and text are read. Nothing from the scanned app is executed.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterable
from pathlib import Path

from core.polyglot.contracts import Recipe

MAX_TEXT_BYTES = 1024 * 1024
IGNORED_DIRS = frozenset(
    [
        "node_modules",
        "bower_components",
        "vendor",
        "venv",
        "env",
        "virtualenv",
        "__pycache__",
        "site-packages",
        "dist",
        "build",
        "out",
        "target",
        "bin",
        "obj",
        "coverage",
        "htmlcov",
        "reports",
        "test-results",
        "playwright-report",
        "allure-results",
        "Pods",
        "DerivedData",
    ]
)
# Hidden folders (.git, .venv, .next, .gradle, ...) are skipped by their leading dot.
MANIFESTS = [
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "go.mod",
    "Cargo.toml",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "composer.json",
    "Gemfile",
    "pubspec.yaml",
    "Package.swift",
    "mix.exs",
    "CMakeLists.txt",
    "*.csproj",
    "*.fsproj",
]


def list_files(root: Path) -> list[str]:
    """Every file below `root` as a relative POSIX path, without generated folders."""
    files: list[str] = []
    for current, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_DIRS and not d.startswith("."))
        base = Path(current)
        files += [
            (base / name).relative_to(root).as_posix()
            for name in sorted(names)
            if not (base / name).is_symlink()
        ]
    return files


def _glob_to_regex(pattern: str) -> str:
    tokens = {"**/": "(?:[^/]+/)*", "**": ".*", "*": "[^/]*", "?": "[^/]"}
    parts = re.split(r"(\*\*/|\*\*|\*|\?)", pattern)
    return "".join(tokens.get(part) or re.escape(part) for part in parts)


def roots_for(pattern: str, files: Iterable[str]) -> dict[str, list[str]]:
    """Map each folder where `pattern` matches to the matching files.

    "package.json" finds every folder holding one, which is how monorepos work. A pattern
    starting with "**" says nothing about where the app starts, so it means the scan root.
    """
    prefix = "" if pattern.startswith("**") else r"(?:(?P<root>.+?)/)?"
    regex = re.compile(prefix + _glob_to_regex(pattern))
    found: dict[str, list[str]] = {}
    for file in files:
        if match := regex.fullmatch(file):
            found.setdefault(match.groupdict().get("root") or ".", []).append(file)
    return found


def _read_text(path: Path) -> str:
    with path.open("rb") as handle:
        return handle.read(MAX_TEXT_BYTES).decode("utf-8", errors="replace")


def detect(root: Path, files: list[str], recipes: dict[str, Recipe]) -> dict[str, list[Recipe]]:
    """Map each app folder to the recipes that match it, highest priority first."""
    matches: dict[str, set[str]] = {}
    for recipe in recipes.values():
        for pattern in recipe.detect.files:
            for folder in roots_for(pattern, files):
                matches.setdefault(folder, set()).add(recipe.id)
        for pattern, needles in recipe.detect.contains.items():
            for folder, hits in roots_for(pattern, files).items():
                if any(needle in _read_text(root / hit) for hit in hits for needle in needles):
                    matches.setdefault(folder, set()).add(recipe.id)
    return {
        folder: sorted((recipes[i] for i in ids), key=lambda r: (-r.priority, r.id))
        for folder, ids in sorted(matches.items())
    }
