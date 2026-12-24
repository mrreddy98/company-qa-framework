"""Generic read-only SQL verification client and assertion helpers.

Supports:
- Native `sqlite3` (in-memory or file-backed) for offline tests and lightweight services.
- SQLAlchemy `Engine` / `Connection` via duck-typed `SQLAlchemyAssertionClient`.
- Strict read-only SQL guard preventing accidental writes or multi-statement SQL injection.
"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Protocol, Self, runtime_checkable

import allure

_ALLOWED_START_RE = re.compile(r"^\s*(SELECT|WITH|EXPLAIN|PRAGMA)\b", re.IGNORECASE)
_FORBIDDEN_KEYWORDS_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|ATTACH|DETACH|VACUUM|GRANT|REVOKE)\b",
    re.IGNORECASE,
)
_STRING_LITERAL_RE = re.compile(r"'(?:''|[^'])*'")


class ReadOnlySQLGuardError(ValueError):
    """Raised when a query violates the read-only SQL verification policy."""


def ensure_read_only_sql(query: str) -> str:
    """Validate that `query` is a single read-only SQL statement."""
    cleaned = query.strip()
    if not cleaned:
        raise ReadOnlySQLGuardError("SQL query must not be empty")

    # Strip single-quoted string literals before checking semicolons or keywords.
    scrubbed = _STRING_LITERAL_RE.sub("''", cleaned)
    # Strip trailing single semicolon if present.
    if scrubbed.endswith(";"):
        scrubbed = scrubbed[:-1].rstrip()

    if ";" in scrubbed:
        raise ReadOnlySQLGuardError("Multiple SQL statements are not permitted")
    if not _ALLOWED_START_RE.match(scrubbed):
        raise ReadOnlySQLGuardError(
            "Only read-only SELECT/WITH/EXPLAIN/PRAGMA queries are permitted"
        )
    forbidden = _FORBIDDEN_KEYWORDS_RE.search(scrubbed)
    if forbidden:
        raise ReadOnlySQLGuardError(
            f"Forbidden mutating SQL keyword detected: {forbidden.group(1).upper()}"
        )
    return cleaned


@runtime_checkable
class DBAssertionClient(Protocol):
    """Protocol implemented by all DB verification clients."""

    def fetch_all(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> list[dict[str, Any]]: ...

    def fetch_one(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> dict[str, Any] | None: ...

    def scalar(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> Any: ...


class SQLiteAssertionClient:
    """Native `sqlite3` implementation of `DBAssertionClient`."""

    def __init__(self, database: str | Path = ":memory:") -> None:
        self._conn = sqlite3.connect(str(database))
        self._conn.row_factory = sqlite3.Row

    @property
    def connection(self) -> sqlite3.Connection:
        return self._conn

    def fetch_all(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> list[dict[str, Any]]:
        safe_sql = ensure_read_only_sql(query)
        cursor = self._conn.execute(safe_sql, params or ())
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> dict[str, Any] | None:
        rows = self.fetch_all(query, params=params)
        return rows[0] if rows else None

    def scalar(self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None) -> Any:
        safe_sql = ensure_read_only_sql(query)
        cursor = self._conn.execute(safe_sql, params or ())
        row = cursor.fetchone()
        return row[0] if row is not None else None

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        self.close()


class SQLAlchemyAssertionClient:
    """Adapter wrapping a SQLAlchemy `Engine` or `Connection` safely."""

    def __init__(self, engine_or_connection: Any) -> None:
        self._target = engine_or_connection

    def _execute(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> list[dict[str, Any]]:
        safe_sql = ensure_read_only_sql(query)
        from sqlalchemy import text  # type: ignore[import-not-found]

        stmt = text(safe_sql)
        if hasattr(self._target, "connect"):
            with self._target.connect() as conn:
                result = conn.execute(stmt, dict(params) if isinstance(params, Mapping) else params)
                return [dict(row) for row in result.mappings().all()]
        result = self._target.execute(stmt, dict(params) if isinstance(params, Mapping) else params)
        return [dict(row) for row in result.mappings().all()]

    def fetch_all(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> list[dict[str, Any]]:
        return self._execute(query, params=params)

    def fetch_one(
        self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None
    ) -> dict[str, Any] | None:
        rows = self._execute(query, params=params)
        return rows[0] if rows else None

    def scalar(self, query: str, params: Mapping[str, Any] | Sequence[Any] | None = None) -> Any:
        row = self.fetch_one(query, params=params)
        if row is None:
            return None
        return next(iter(row.values()))


@allure.step("Assert DB row exists")
def assert_row_exists(
    db: DBAssertionClient,
    query: str,
    params: Mapping[str, Any] | Sequence[Any] | None = None,
    *,
    expected_fields: Mapping[str, Any] | None = None,
    context: str = "",
) -> dict[str, Any]:
    """Verify a row exists and optionally matches expected column values."""
    row = db.fetch_one(query, params=params)
    suffix = f" | context={context}" if context else ""
    assert row is not None, f"Expected DB row not found for query: {query!r}{suffix}"

    if expected_fields:
        mismatches = [
            f"{key}: exp={exp!r} vs act={row.get(key)!r}"
            for key, exp in expected_fields.items()
            if row.get(key) != exp
        ]
        assert not mismatches, "DB field mismatch: " + " | ".join(mismatches) + suffix
    return row


@allure.step("Assert DB row count == {expected}")
def assert_row_count(
    db: DBAssertionClient,
    query: str,
    expected: int,
    params: Mapping[str, Any] | Sequence[Any] | None = None,
    *,
    context: str = "",
) -> None:
    """Verify that a COUNT(*) query returns `expected`."""
    actual = db.scalar(query, params=params)
    suffix = f" | context={context}" if context else ""
    assert actual == expected, (
        f"DB row count mismatch. Expected: {expected}. Actual: {actual}{suffix}"
    )
