"""Reusable HTTP security assertions (headers, data leaks, auth enforcement)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping

import allure

DEFAULT_REQUIRED_SECURITY_HEADERS: tuple[str, ...] = (
    "strict-transport-security",
    "content-security-policy",
    "x-content-type-options",
    "x-frame-options",
    "referrer-policy",
)

_SENSITIVE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("python_traceback", re.compile(r"Traceback \(most recent call last\):")),
    (
        "java_stack_trace",
        re.compile(r"\bat\s+[a-zA-Z0-9_.$]+\([A-Za-z0-9_]+\.java:\d+\)"),
    ),
    (
        "sql_error",
        re.compile(
            r"(SQLSTATE\[\w+\]|syntax error at or near|ORA-\d{5}|"
            r"sqlite3\.OperationalError|psycopg2?\.\w*Error|You have an error in your SQL syntax)",
            re.IGNORECASE,
        ),
    ),
    (
        "private_key",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ),
    (
        "aws_access_key",
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ),
    (
        "raw_password_field",
        re.compile(r'"password(?:_hash)?"\s*:\s*"(?!\*{3}REDACTED\*{3})[^"]+"', re.IGNORECASE),
    ),
    (
        "bearer_token_leak",
        re.compile(r"\bBearer\s+eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"),
    ),
)


@allure.step("Assert security headers present")
def assert_security_headers(
    headers: Mapping[str, str],
    required: Iterable[str] = DEFAULT_REQUIRED_SECURITY_HEADERS,
    check_values: bool = True,
) -> None:
    """Assert that baseline HTTP security headers exist (case-insensitive) and are valid."""
    normalized = {k.lower(): v for k, v in headers.items()}
    issues: list[str] = []

    for header in required:
        key = header.lower()
        value = normalized.get(key)
        if value is None or not str(value).strip():
            issues.append(f"missing header '{header}'")

    if check_values:
        nosniff = normalized.get("x-content-type-options")
        if nosniff is not None and nosniff.strip().lower() != "nosniff":
            issues.append(f"x-content-type-options should be 'nosniff', got {nosniff!r}")

        frame_opt = normalized.get("x-frame-options")
        if frame_opt is not None and frame_opt.strip().upper() not in ("DENY", "SAMEORIGIN"):
            issues.append(f"x-frame-options should be 'DENY' or 'SAMEORIGIN', got {frame_opt!r}")

    assert not issues, "Security header check failed: " + " | ".join(issues)


@allure.step("Assert no sensitive data leak in response body")
def assert_no_sensitive_data_leak(
    text: str,
    extra_patterns: Iterable[tuple[str, re.Pattern[str]]] | None = None,
) -> None:
    """Fail if response text exposes stack traces, SQL errors, keys, passwords, or tokens."""
    patterns = list(_SENSITIVE_PATTERNS)
    if extra_patterns:
        patterns.extend(extra_patterns)

    hits = [name for name, pattern in patterns if pattern.search(text)]
    assert not hits, f"Sensitive data leak detected in output: {', '.join(hits)}"


@allure.step("Assert authentication/authorization enforced")
def assert_auth_enforced(
    status_code: int,
    allowed_codes: tuple[int, ...] = (401, 403),
    context: str = "",
) -> None:
    """Assert that an unauthenticated or unauthorized call was rejected."""
    suffix = f" | context={context}" if context else ""
    assert status_code in allowed_codes, (
        f"Auth enforcement failure. Expected status in {allowed_codes}, got {status_code}{suffix}"
    )
