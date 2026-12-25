"""Check a response body against a JSON Schema and report every problem at once."""

from __future__ import annotations

from typing import Any

import allure
from jsonschema import Draft202012Validator, ValidationError


def validate_json_schema(instance: Any, schema: dict[str, Any]) -> None:
    """Raise `ValidationError` listing each field that breaks the schema, with its path."""
    Draft202012Validator.check_schema(schema)
    checker = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
    with allure.step("Check response against JSON Schema"):
        problems = sorted(checker.iter_errors(instance), key=lambda e: e.json_path)
        if problems:
            lines = [f"{p.json_path}: {p.message}" for p in problems]
            raise ValidationError(f"{len(lines)} schema problem(s)\n" + "\n".join(lines))
