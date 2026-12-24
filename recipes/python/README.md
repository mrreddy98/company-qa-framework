# Test a Python app

For any Python service or library; the example is a small FastAPI app. **Developers own these tests**; an SDET helps. Tests of the running API, load and security come from [api-any](../api-any/README.md); read that page next.

## Set up

In the app's folder:

```bash
python -m venv .venv && source .venv/bin/activate
pip install pytest pytest-cov hypothesis ruff mypy
```

Copy from `example/`: `tests/conftest.py` and the `[tool...]` parts of `pyproject.toml`. Change `orders` to your package name. Add `reports/` to `.gitignore`.

| Test | Where | What it may use |
| :--- | :--- | :--- |
| Unit: one function, many inputs | `tests/unit/` | No network, database or files |
| Property: a rule that is always true | `tests/unit/` | The same; Hypothesis makes up the inputs |
| Integration: parts working together | `tests/integration/` | The whole app in memory, a real test database |

## Write the first test

```python
@pytest.mark.p0
def test_ten_percent_off_at_the_limit() -> None:
    assert order_total([Line(unit_price_cents=10_000, quantity=1)]) == 9_000
```

Run it with `python -m pytest tests/unit`. Then ask four questions about each function:

1. **Normal:** does the usual input give the right answer?
2. **Edges:** what happens just below, at, and just above each limit? (`9_999`, `10_000`)
3. **Bad input:** is it refused with a clear error? (`pytest.raises(OrderError, match="quantity")`)
4. **Broken world:** what if another service is slow or down? See `tests/integration/test_stock.py`.

`tests/unit/test_pricing.py` puts such cases in one table with `@pytest.mark.parametrize`. Copy that style.

| Good | Bad |
| :--- | :--- |
| Money as whole cents (`int`) or `Decimal` | `float`: `0.1 + 0.2` is not `0.3` |
| `@pytest.mark.p0` on what must never break | Marking every test P0 |
| Calls the function and checks the result | Copies the calculation into the test |
| `client.post(...)` through `TestClient` | Calling the route function yourself |
| Replaces the *other* service (`MockTransport`) | Replacing your own functions with `mock.patch` |
| `timeout=2.0` on every outgoing call | No timeout: one slow service freezes yours |

`p0`, `p1` and `flaky` markers become `[P0]`, `[P1]` and `[flaky]` in the report, where the gate reads them. `python -m pytest -m p0` runs only the most important tests. Without this `conftest.py`, write the label yourself: `pytest.param(..., id="[P0] at the limit")`.

## Run everything

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
```

`QA_HOME` is the folder of this framework. For CI, copy `ci.yml`; for GitLab, Azure DevOps, Bitbucket or Jenkins, see [ci/](../../ci/README.md).

## Good to know

- **A test fails?** `python -m pytest --lf -x` repeats only the failed tests and stops at the first.
- **Real database:** use the same product as production, for example with Testcontainers, not SQLite instead of PostgreSQL.
- **Django or Flask:** keep everything; use `pytest-django` or `app.test_client()` instead of `TestClient`.
- **Data or ML project:** set `app_type: data` in `qa.yaml` and add your own `data_quality` command.
- **Other tools:** name them in `qa.yaml`. They must write JUnit XML and lcov, Cobertura or JaCoCo coverage.
- **Tested here:** Python 3.11, 3.12 and 3.13 on Linux. Versions in `requirements-dev.txt` were checked on PyPI.
