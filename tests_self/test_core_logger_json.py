"""Offline self-tests for optional JSON log formatting in `core.logger`."""

from __future__ import annotations

import json
import logging

import pytest

from core.logger import SecretRedactingJsonFormatter, get_logger


@pytest.mark.core
def test_json_logger_formatter_redacts_secrets(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("QA_LOG_FORMAT", "json")
    logger_name = "TEST_JSON_LOGGER_MODE"
    logger = logging.getLogger(logger_name)
    logger.handlers.clear()

    created = get_logger(logger_name)
    assert len(created.handlers) == 1
    formatter = created.handlers[0].formatter
    assert isinstance(formatter, SecretRedactingJsonFormatter)

    record = logging.LogRecord(
        name=logger_name,
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg='Authorization: Bearer supersecret.jwt.token {"password":"pw123"}',
        args=(),
        exc_info=None,
    )
    rendered = formatter.format(record)
    parsed = json.loads(rendered)
    assert parsed["level"] == "INFO"
    assert parsed["logger"] == logger_name
    assert "supersecret.jwt.token" not in parsed["message"]
    assert "pw123" not in parsed["message"]
    assert "***REDACTED***" in parsed["message"]

    # Clean up test handler so it doesn't linger in global logging registry.
    created.handlers.clear()
