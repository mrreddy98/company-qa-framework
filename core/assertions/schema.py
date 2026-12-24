"""JSON Schema contract validation (Draft 2020-12)."""

from __future__ import annotations

from typing import Any

import allure
from jsonschema import validate
from jsonschema.validators import Draft202012Validator

from core.logger import get_logger

logger = get_logger("SCHEMA_ASSERTIONS")


@allure.step("Validate JSON schema contract")
def validate_json_schema(instance: Any, schema: dict[str, Any]) -> None:
    logger.info("Validating response payload against JSON schema")
    validate(
        schema=schema,
        instance=instance,
        format_checker=Draft202012Validator.FORMAT_CHECKER,
    )
