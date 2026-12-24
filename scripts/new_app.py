#!/usr/bin/env python3
"""Scaffold a brand-new company application suite from `apps/_template/`.

Example:
    python scripts/new_app.py --name orders --dest /path/to/your-app/qa --dry-run
    python scripts/new_app.py --name orders --dest /path/to/your-app/qa
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE_DIR = ROOT / "apps" / "_template"
DEFAULT_DEST_ROOT = ROOT / "apps"

_SNAKE_CASE_RE = re.compile(r"^[a-z][a-z0-9]*(?:_[a-z0-9]+)*$")
_TEXT_EXTENSIONS = frozenset({".py", ".md", ".csv", ".json", ".toml", ".yml", ".yaml", ".txt"})


def _to_pascal_case(name: str) -> str:
    return "".join(part.capitalize() for part in name.split("_"))


def validate_app_name(name: str) -> str:
    cleaned = name.strip()
    if not _SNAKE_CASE_RE.match(cleaned):
        raise ValueError(
            f"Invalid app name {name!r}. Use lowercase snake_case (e.g. 'billing_service')."
        )
    if cleaned.startswith("_") or cleaned == "template":
        raise ValueError(f"Reserved app name: {cleaned!r}")
    return cleaned


def _transform_content(text: str, app_name: str, pascal_name: str, package: str = "apps") -> str:
    upper_name = app_name.upper()
    replacements = [
        ("apps._template", f"{package}.{app_name}"),
        ("TemplateAppClient", f"{pascal_name}Client"),
        ("build_template_client", f"build_{app_name}_client"),
        ("template_client", f"{app_name}_client"),
        ("APP_API__URL", f"{upper_name}_API__URL"),
        ("APP_WEB__URL", f"{upper_name}_WEB__URL"),
        ("REQ-TPL-", f"REQ-{upper_name}-"),
        ("TPL-JSON-", f"{upper_name}-JSON-"),
        ("TPL_CSV", f"{upper_name}_CSV"),
        ("TPL_JSON", f"{upper_name}_JSON"),
        ("TPL-", f"{upper_name}-"),
    ]
    out = text
    for old, new in replacements:
        out = out.replace(old, new)
    return out


def scaffold_app(
    name: str,
    *,
    template_dir: Path = DEFAULT_TEMPLATE_DIR,
    dest_root: Path = DEFAULT_DEST_ROOT,
    dry_run: bool = False,
    force: bool = False,
) -> list[Path]:
    """Copy `template_dir` into `dest_root/<name>` and rewrite template identifiers."""
    app_name = validate_app_name(name)
    if not template_dir.exists():
        raise FileNotFoundError(f"Template directory not found: {template_dir}")

    target_dir = dest_root / app_name
    if target_dir.exists() and not force and not dry_run:
        raise FileExistsError(
            f"Destination already exists: {target_dir}. Pass --force to overwrite."
        )

    pascal_name = _to_pascal_case(app_name)
    # Tests import their own helpers as <folder>.<app>, so the folder must be a Python name.
    package = dest_root.resolve().name
    if not package.isidentifier() or package in {"core", "fixtures", "scripts"}:
        raise ValueError(f"--dest folder {package!r} can't be used as a Python package name")
    written: list[Path] = []
    for src in sorted(template_dir.rglob("*")):
        if "__pycache__" in src.parts or src.suffix == ".pyc":
            continue
        rel = src.relative_to(template_dir)
        # Rename blueprint DDT test file to match new app name.
        if rel.name == "test_template_ddt.py":
            rel = rel.with_name(f"test_{app_name}_ddt.py")
        dst = target_dir / rel
        if src.is_dir():
            if not dry_run:
                dst.mkdir(parents=True, exist_ok=True)
            continue

        written.append(dst)
        if dry_run:
            continue

        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() in _TEXT_EXTENSIONS:
            raw = src.read_text(encoding="utf-8")
            dst.write_text(
                _transform_content(raw, app_name, pascal_name, package), encoding="utf-8"
            )
        else:
            dst.write_bytes(src.read_bytes())

    if dest_root.resolve() != DEFAULT_DEST_ROOT.resolve():
        written += _write_pytest_setup(dest_root, dry_run=dry_run)
    return written


def _write_pytest_setup(dest_root: Path, *, dry_run: bool) -> list[Path]:
    """Outside this repository a suite needs its own pytest setup. Never overwrites one."""
    ini = (ROOT / "pytest.ini").read_text(encoding="utf-8")
    ini = ini.replace("pythonpath = .\n", "pythonpath = ..\n")
    ini = ini.replace("testpaths = tests_self examples\n", "testpaths = .\n")
    files = {
        dest_root / "pytest.ini": ini,
        dest_root / "conftest.py": (ROOT / "conftest.py").read_text(encoding="utf-8"),
    }
    new = [path for path in files if not path.exists()]
    if not dry_run:
        for path in new:
            path.write_text(files[path], encoding="utf-8")
    return new


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scaffold a new company application QA suite from apps/_template/."
    )
    parser.add_argument("--name", required=True, help="New app name in lowercase snake_case.")
    parser.add_argument(
        "--dest",
        type=Path,
        required=True,
        help="Folder in your app's own repository, e.g. ../your-app/qa.",
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=DEFAULT_TEMPLATE_DIR,
        help="Template directory to copy (default: apps/_template/).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print files that would be generated without writing to disk.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files if destination directory already exists.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.dest.resolve().is_relative_to(ROOT):
        print("ERROR: create the suite in your app's repository, not in this one", file=sys.stderr)
        return 1
    try:
        files = scaffold_app(
            args.name,
            template_dir=args.template,
            dest_root=args.dest,
            dry_run=args.dry_run,
            force=args.force,
        )
    except (ValueError, FileNotFoundError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    action = "Would create" if args.dry_run else "Created"
    print(f"{action} {len(files)} file(s) for app '{args.name}':")
    for path in files:
        print(f"  - {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
