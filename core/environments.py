"""Where tests run (local, dev, staging, prod) and the lock that keeps production read-only."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

if TYPE_CHECKING:
    import httpx

ENVIRONMENTS_FILE = Path(__file__).resolve().parents[1] / "rulebook" / "environments.yaml"
READ_ONLY_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


class ProductionWriteBlocked(RuntimeError):
    """A test tried to change data in an environment that is read-only."""


@dataclass(frozen=True)
class Environment:
    name: str
    title: str
    writes: bool
    allowed: frozenset[str]
    only_tests_marked: str | None = None


@cache
def _load() -> tuple[dict[str, Environment], dict[str, str]]:
    raw = yaml.safe_load(ENVIRONMENTS_FILE.read_text(encoding="utf-8"))
    found = {
        name: Environment(
            name=name,
            title=spec["title"],
            writes=spec["writes"],
            allowed=frozenset(spec["allowed"]),
            only_tests_marked=spec.get("only_tests_marked"),
        )
        for name, spec in raw["environments"].items()
    }
    return found, {**raw["aliases"], **raw["optional"]}


def get_environment(name: str) -> Environment:
    """Resolve a name or alias. An unknown name is an error, so a typo can't unlock production."""
    known, aliases = _load()
    key = name.strip().lower()
    key = aliases.get(key, key)
    if key not in known:
        choices = ", ".join([*known, *aliases])
        raise ValueError(f"Unknown QA_ENV {name!r}. Use one of: {choices}")
    return known[key]


def write_lock(
    environment: Environment, allowed_post_paths: Iterable[str] = ()
) -> Callable[[httpx.Request], None]:
    """Build an httpx request hook that stops writes before they leave the machine.

    `allowed_post_paths` is for exact paths that must be POSTed without changing data,
    such as the login endpoint.
    """
    exceptions = frozenset(allowed_post_paths)

    def check(request: httpx.Request) -> None:
        if environment.writes or request.method in READ_ONLY_METHODS:
            return
        if request.method == "POST" and request.url.path in exceptions:
            return
        raise ProductionWriteBlocked(
            f"{request.method} {request.url.path} blocked: {environment.name} is read-only"
        )

    return check
