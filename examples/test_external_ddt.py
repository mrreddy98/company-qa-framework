"""Pattern B example: drive pytest directly from external CSV using `core.ddt`."""

from pathlib import Path

import pytest

from core.assertions.base import assert_fields_match
from core.ddt.loader import as_pytest_params, load_csv_cases
from core.fakers import round_money
from examples.sample_checkout import process_checkout

CSV_PATH = Path(__file__).parent / "data" / "test_cases.csv"
CSV_ROWS = load_csv_cases(CSV_PATH)


@pytest.mark.ddt
@pytest.mark.example
@pytest.mark.regression
@pytest.mark.parametrize("row", as_pytest_params(CSV_ROWS, source_tag="CSV"))
def test_checkout_from_external_csv(row: dict[str, str]) -> None:
    actual = process_checkout(
        row["username"],
        row["email"],
        row["age"],
        row["order_amount"],
        row["promo_code"],
    )
    exp_total = f"{round_money(row['expected_total']):.2f}" if row["expected_total"].strip() else ""
    act_total = f"{actual.total:.2f}" if actual.total is not None else ""
    assert_fields_match(
        expected={
            "status": row["expected_status"].strip(),
            "total": exp_total,
            "error": row["expected_error"].strip(),
        },
        actual={
            "status": actual.status,
            "total": act_total,
            "error": actual.error,
        },
        label=f"{row['test_id']} ({row['technique']})",
    )
