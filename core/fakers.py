"""Seeded deterministic test data generation, Decimal money helpers, and run namespacing."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal

from faker import Faker


def round_money(value: Decimal | str | int | float, places: str = "0.01") -> Decimal:
    """Round monetary values deterministically using ROUND_HALF_UP (never binary float)."""
    return Decimal(str(value)).quantize(Decimal(places), rounding=ROUND_HALF_UP)


def unique_run_tag(prefix: str = "test") -> str:
    """Generate a collision-free identifier for parallel CI workers."""
    ts = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
    short_id = uuid.uuid4().hex[:8]
    return f"{prefix}_{short_id}_{ts}"


class TestDataFactory:
    """Reproducible Faker wrapper — pin `seed` so any CI failure replays identically."""

    __test__ = False

    def __init__(self, seed: int = 20261224, locale: str = "en_US"):
        self.seed = seed
        self.faker = Faker(locale)
        self.faker.seed_instance(seed)

    def reseed(self, seed: int) -> None:
        self.seed = seed
        self.faker.seed_instance(seed)

    def email(self, domain: str = "example.com") -> str:
        """Always use synthetic non-PII domains (TDM Golden Rule #1)."""
        return f"{unique_run_tag('qa')}_{self.faker.user_name()}@{domain}"

    def username(self) -> str:
        return f"{self.faker.first_name().lower()}_{self.faker.random_int(100, 9999)}"

    def strong_password(self, length: int = 16) -> str:
        return self.faker.password(
            length=max(length, 12),
            special_chars=True,
            digits=True,
            upper_case=True,
            lower_case=True,
        )

    def money(self, min_value: str = "1.00", max_value: str = "1000.00") -> Decimal:
        cents_min = int(Decimal(min_value) * 100)
        cents_max = int(Decimal(max_value) * 100)
        cents = self.faker.random_int(min=cents_min, max=cents_max)
        return round_money(Decimal(cents) / Decimal(100))

    def date_between(
        self, start: timedelta = timedelta(days=-30), end: timedelta = timedelta()
    ) -> date:
        return self.faker.date_between(start_date=start, end_date=end)

    def sentence(self, nb_words: int = 6) -> str:
        return self.faker.sentence(nb_words=nb_words)
