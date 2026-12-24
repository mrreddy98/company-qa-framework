# Day 1 Developer & SDET Setup Guide

Get productive inside `company-qa-framework` in under **10 minutes** on Linux, macOS, or Windows (WSL2).

---

## 1. Prerequisites

| Tool | Required Version | Purpose |
| :--- | :--- | :--- |
| **Python** | `3.11+` (3.12 recommended) | Runtime for `pytest`, `httpx`, `pydantic`, `openpyxl` |
| **Git** | `2.40+` | Version control & hooks |
| **Make** | Optional (GNU Make) | Shorthand targets (`make test-core`, `make ddt-audit`) |
| **pre-commit** | Optional (recommended) | Local lint, format, and secret scanning before commit |
| **Allure CLI** | Optional | Render local HTML reports from `allure-results/` |
| **Playwright Browsers** | Optional | Only required when writing/running UI E2E tests |

---

## 2. Clone & Create Virtual Environment

### Linux / macOS / Windows WSL2

```bash
git clone <YOUR_COMPANY_REPO_URL>/company-qa-framework.git
cd company-qa-framework

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows WSL2 Tip
- Store the repository inside the Linux filesystem (e.g., `~/src/company-qa-framework`), **not** `/mnt/c/...`, for 5–10× faster `pytest` and `ruff` filesystem performance.
- Install Ubuntu 22.04+ WSL2 and verify `python3 --version` reports `3.11` or `3.12`.

### Optional: E2E & Load Testing Dependencies

Install only if you need Playwright browser specs or Locust:

```bash
pip install -r requirements-e2e.txt
playwright install chromium
```

---

## 3. Configure Local Environment

Copy the committed template — **never** commit your `.env` file:

```bash
cp .env.example .env
```

Review the key defaults in `.env`:
- `QA_ENV=local` — Enables local HTTPS flexibility for dev containers only.
- `QA_SEED=20261224` — Deterministic seed for `core/fakers.py`.
- `QA_LOG_LEVEL=INFO` — Set to `DEBUG` only during local troubleshooting.
- `APP_API__URL` / `APP_WEB__URL` — Target endpoints when running live app tests.

---

## 4. Install Pre-Commit Hooks

Run quality and secret-leak checks automatically on every `git commit`:

```bash
pip install pre-commit
pre-commit install
pre-commit run --all-files
```

This enforces `ruff check`, `ruff format`, trailing whitespace/YAML/JSON checks, large-file blocks, private-key blocks, and Gitleaks secret detection (when available).

---

## 5. Verify Your Setup (100% Offline)

Run the core self-tests, reference DDT examples, lint checks, and styled Excel DDT audit without needing any live servers:

```bash
# 1. Lint & format check
ruff check .
ruff format --check .

# 2. Offline framework self-tests & reference examples
pytest -m "core or example"

# 3. Generate styled 2-tab Excel DDT Audit Workbook
python scripts/run_ddt_audit.py
```

If you have GNU `make` installed, you can use:

```bash
make lint
make test-core
make ddt-audit
```

### Expected Outputs After `run_ddt_audit.py`

Open `reports/ddt/` to verify the audit artifacts:
- `reports/ddt/test_cases_styled.xlsx` — Styled input test matrix + `Legend_&_Rules` tab
- `reports/ddt/test_results.csv` — Flat execution results with UTC timestamp & `duration_ms`
- `reports/ddt/test_results.xlsx` — Color-coded 2-tab Audit Workbook (`Summary_Dashboard` + `Execution_Results`)

---

## 6. Optional: View Local Allure Report

```bash
pytest -m "core or example" --alluredir=allure-results
allure serve allure-results
```

*(Or generate a static folder via `make allure-report`.)*

---

## 7. Quick Troubleshooting

| Symptom | Fix |
| :--- | :--- |
| `Unknown pytest.mark.<name>` | `pytest.ini` uses `--strict-markers`. Check spelling or register the new marker in `pytest.ini`. |
| `ModuleNotFoundError: No module named 'core'` | Run `pytest` from the repo root with `.venv` activated (ensure `conftest.py` is visible). |
| `ruff` formatting mismatch on PR | Run `ruff format .` and `ruff check --fix .` locally, then re-commit. |
| Playwright browser missing | Run `pip install -r requirements-e2e.txt && playwright install chromium`. |
| Live API test fails TLS check | Verify `QA_ENV=local` only for self-signed localhost certs; never add `verify=False`. |

---

## 8. Next Steps

- Read [`SYSTEM_ARCHITECTURE.md`](../architecture/SYSTEM_ARCHITECTURE.md) for the layered monorepo contract.
- Read [`CODE_REVIEW_STANDARDS.md`](./CODE_REVIEW_STANDARDS.md) before opening your first PR.
- Follow [`NEW_APP_ONBOARDING.md`](./NEW_APP_ONBOARDING.md) to add a new company application.
