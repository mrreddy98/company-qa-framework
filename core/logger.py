"""Structured logging with duplicate-handler protection and secret masking."""

from __future__ import annotations

import logging
import os
import re

_SECRET_PATTERNS = [
    (re.compile(r"(Bearer\s+)[A-Za-z0-9\-._~+/]+=*", re.IGNORECASE), r"\1***REDACTED***"),
    (
        re.compile(
            r'("(?:password|token|secret|api_key|authorization)"\s*:\s*")[^"]*(")', re.IGNORECASE
        ),
        r"\1***REDACTED***\2",
    ),
]

_LOG_FORMAT = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"


def redact_secrets(text: str) -> str:
    """Mask bearer tokens, passwords, and API keys before emitting logs."""
    result = text
    for pattern, replacement in _SECRET_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


class SecretRedactingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return redact_secrets(super().format(record))


def get_logger(name: str, level: str | None = None) -> logging.Logger:
    """Return a logger without attaching duplicate StreamHandlers."""
    logger = logging.getLogger(name)
    resolved_level = (level or os.getenv("QA_LOG_LEVEL", "INFO")).upper()
    logger.setLevel(getattr(logging, resolved_level, logging.INFO))

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setLevel(getattr(logging, resolved_level, logging.INFO))
        handler.setFormatter(SecretRedactingFormatter(_LOG_FORMAT))
        logger.addHandler(handler)
        logger.propagate = False

    return logger
