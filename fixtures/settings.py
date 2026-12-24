"""Session-scoped settings and deterministic seeded test data factory fixtures."""

from __future__ import annotations

import pytest

from core.config import FrameworkSettings
from core.fakers import TestDataFactory
from core.logger import get_logger

logger = get_logger("FIXTURES")


@pytest.fixture(scope="session")
def settings() -> FrameworkSettings:
    cfg = FrameworkSettings()
    logger.info("Loaded QA config: env=%s seed=%s", cfg.qa_env, cfg.qa_seed)
    return cfg


@pytest.fixture(scope="session")
def data_factory(settings: FrameworkSettings) -> TestDataFactory:
    return TestDataFactory(seed=settings.qa_seed)
