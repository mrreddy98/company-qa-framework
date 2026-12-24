"""Offline self-tests for `core.db` read-only verification helpers."""

from __future__ import annotations

import pytest

from core.db import (
    DBAssertionClient,
    ReadOnlySQLGuardError,
    SQLAlchemyAssertionClient,
    SQLiteAssertionClient,
    assert_row_count,
    assert_row_exists,
    ensure_read_only_sql,
)


@pytest.mark.core
def test_ensure_read_only_sql_blocks_mutations_and_multi_statements() -> None:
    assert ensure_read_only_sql("SELECT * FROM users WHERE status = 'DELETE'")
    assert ensure_read_only_sql("WITH cte AS (SELECT 1 AS n) SELECT n FROM cte;")

    for bad_sql in (
        "",
        "DELETE FROM users",
        "DROP TABLE users",
        "INSERT INTO users VALUES (1)",
        "UPDATE users SET active = 0",
        "SELECT 1; DROP TABLE users",
    ):
        with pytest.raises(ReadOnlySQLGuardError):
            ensure_read_only_sql(bad_sql)


@pytest.mark.core
def test_sqlite_assertion_client_and_assertions() -> None:
    with SQLiteAssertionClient(":memory:") as db:
        assert isinstance(db, DBAssertionClient)
        db.connection.execute(
            "CREATE TABLE orders (id INTEGER PRIMARY KEY, email TEXT, total INTEGER)"
        )
        db.connection.execute(
            "INSERT INTO orders (id, email, total) VALUES (1, 'qa@example.com', 250)"
        )
        db.connection.execute(
            "INSERT INTO orders (id, email, total) VALUES (2, 'dev@example.com', 500)"
        )

        row = assert_row_exists(
            db,
            "SELECT id, email, total FROM orders WHERE id = ?",
            (1,),
            expected_fields={"email": "qa@example.com", "total": 250},
        )
        assert row["id"] == 1
        assert_row_count(db, "SELECT COUNT(*) FROM orders", 2)

        with pytest.raises(AssertionError, match="DB field mismatch"):
            assert_row_exists(
                db,
                "SELECT id, email FROM orders WHERE id = ?",
                (1,),
                expected_fields={"email": "wrong@example.com"},
            )

        with pytest.raises(ReadOnlySQLGuardError):
            db.fetch_all("DELETE FROM orders")


@pytest.mark.core
def test_sqlalchemy_adapter_enforces_read_only_guard() -> None:
    adapter = SQLAlchemyAssertionClient(object())
    with pytest.raises(ReadOnlySQLGuardError):
        adapter.fetch_all("DROP TABLE orders")
