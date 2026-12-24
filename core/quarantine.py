"""Flaky-test quarantine registry loader and 5-business-day SLA checker.

Pure JSON schema (`quarantine.json`):
```json
{
  "entries": [
    {
      "test_id": "apps/billing/tests/e2e/test_checkout.py::test_retry_toast",
      "owner": "@platform-qa",
      "reason": "Race condition in toast dismissal animation",
      "quarantined_on": "2026-12-20",
      "expires_on": "2026-12-27"
    }
  ]
}
```
Also accepts a top-level JSON array `[...]` for convenience.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

REQUIRED_ENTRY_FIELDS: tuple[str, ...] = (
    "test_id",
    "owner",
    "reason",
    "quarantined_on",
    "expires_on",
)
DEFAULT_MAX_BUSINESS_DAYS = 5


@dataclass(frozen=True)
class QuarantineEntry:
    test_id: str
    owner: str
    reason: str
    quarantined_on: date
    expires_on: date
    ticket: str = ""
    app: str = ""


@dataclass(frozen=True)
class QuarantineSLAViolation:
    entry: QuarantineEntry
    reasons: tuple[str, ...]


def business_days_between(start: date, end: date) -> int:
    """Count weekdays strictly after `start` up to and including `end`."""
    if end <= start:
        return 0
    days = 0
    cursor = start + timedelta(days=1)
    while cursor <= end:
        if cursor.weekday() < 5:
            days += 1
        cursor += timedelta(days=1)
    return days


def _parse_entry(raw: dict[str, object], idx: int) -> QuarantineEntry:
    missing = [f for f in REQUIRED_ENTRY_FIELDS if not str(raw.get(f, "")).strip()]
    if missing:
        raise ValueError(f"Quarantine entry #{idx} missing required field(s): {', '.join(missing)}")

    quarantined_on = date.fromisoformat(str(raw["quarantined_on"]).strip())
    expires_on = date.fromisoformat(str(raw["expires_on"]).strip())
    if expires_on < quarantined_on:
        raise ValueError(
            f"Quarantine entry '{raw['test_id']}' has expires_on ({expires_on}) "
            f"before quarantined_on ({quarantined_on})"
        )

    return QuarantineEntry(
        test_id=str(raw["test_id"]).strip(),
        owner=str(raw["owner"]).strip(),
        reason=str(raw["reason"]).strip(),
        quarantined_on=quarantined_on,
        expires_on=expires_on,
        ticket=str(raw.get("ticket", "")).strip(),
        app=str(raw.get("app", "")).strip(),
    )


def load_quarantine_registry(
    path: str | Path,
    *,
    missing_ok: bool = True,
) -> list[QuarantineEntry]:
    """Load and validate entries from a `quarantine.json` registry file."""
    file_path = Path(path)
    if not file_path.exists():
        if missing_ok:
            return []
        raise FileNotFoundError(f"Quarantine registry not found: {file_path}")

    raw_text = file_path.read_text(encoding="utf-8-sig").strip()
    if not raw_text:
        return []

    data = json.loads(raw_text)
    if isinstance(data, dict):
        raw_entries = data.get("entries", [])
    elif isinstance(data, list):
        raw_entries = data
    else:
        raise ValueError("Quarantine registry must be a JSON object with 'entries' or a JSON list")

    if not isinstance(raw_entries, list):
        raise ValueError("Quarantine registry 'entries' field must be a list")

    entries: list[QuarantineEntry] = []
    seen_ids: set[str] = set()
    for idx, item in enumerate(raw_entries, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Quarantine entry #{idx} must be a JSON object")
        entry = _parse_entry(item, idx)
        if entry.test_id in seen_ids:
            raise ValueError(f"Duplicate quarantined test_id: {entry.test_id!r}")
        seen_ids.add(entry.test_id)
        entries.append(entry)
    return entries


def find_expired_entries(
    entries: Iterable[QuarantineEntry],
    *,
    as_of: date | None = None,
    max_business_days: int = DEFAULT_MAX_BUSINESS_DAYS,
) -> list[QuarantineSLAViolation]:
    """Identify entries past `expires_on` or exceeding `max_business_days` SLA."""
    today = as_of or date.today()
    violations: list[QuarantineSLAViolation] = []

    for entry in entries:
        reasons: list[str] = []
        if today > entry.expires_on:
            reasons.append(f"expired on {entry.expires_on.isoformat()} (as of {today.isoformat()})")
        elapsed_bd = business_days_between(entry.quarantined_on, today)
        if elapsed_bd > max_business_days:
            reasons.append(
                f"exceeded {max_business_days}-business-day SLA "
                f"({elapsed_bd} business days since {entry.quarantined_on.isoformat()})"
            )
        if reasons:
            violations.append(QuarantineSLAViolation(entry=entry, reasons=tuple(reasons)))
    return violations


def is_quarantined(test_id: str, entries: Iterable[QuarantineEntry]) -> bool:
    """Return True if `test_id` is currently listed in `entries`."""
    return any(entry.test_id == test_id for entry in entries)
