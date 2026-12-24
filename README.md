# Company QA & SDET Automation Framework

Self-contained, company-owned testing framework designed to scale across **every company application** with **zero runtime dependency on external reference repositories**.

It unifies:
- **API & Contract Testing** — `pytest` + `httpx` + `Pydantic v2` + `JSON Schema (Draft 2020-12)` + secret-safe logging hooks
- **Web UI E2E (POM)** — `Playwright (Python)` Page Object Model with semantic locators, zero blind sleeps, failure screenshots & trace zips
- **Data-Driven Testing (DDT)** — Pattern A (`pytest.mark.parametrize` inline raw inputs) and Pattern B (UTF-8-BOM-safe CSV/XLSX loaders + color-coded 2-tab Excel Audit Workbook)
- **Manual QA & Governance** — Test Case, RTM, Exploratory Charter, and GitHub Bug Report / Feature Test Plan templates
- **API Collections & Non-Functional** — Git-versioned Bruno `.bru` template, Locust & k6 load test templates, Semgrep/Trivy/Nuclei/ZAP security guide
- **CI/CD & Reporting** — GitHub Actions workflow (`ruff` + `pytest` + DDT Audit Excel + Semgrep + Trivy + Allure results)

> **Why this repo exists:** Patterns were adapted cleanly into our own codebase so nothing is lost if third-party GitHub repos are deleted, renamed, or changed — while fixing issues found in those references (no committed `.env`, no `__pycache__`/`.idea`, no duplicate log handlers, redacted auth headers, seeded `Faker`, `Decimal` money rounding, multi-app config, and unified DDT reporting).

---

## Repository Structure

```text
company-qa-framework/
├── core/                         # App-agnostic reusable framework engine
│   ├── config.py                 # Typed multi-app pydantic-settings config
│   ├── logger.py                 # Duplicate-safe logger with secret redaction
│   ├── fakers.py                 # Seeded Faker + Decimal ROUND_HALF_UP + unique run tags
│   ├── http/                     # httpx BaseClient + JWT helpers + event hooks
│   ├── assertions/               # Status, Decimal, multi-field diff & JSON Schema checks
│   ├── ui/                       # Playwright-Python BasePage (auto-wait, overflow, traces)
│   └── ddt/                      # CSV/XLSX loaders (__NULL__/__EMPTY__) & styled Excel reporter
├── apps/
│   └── _template/                # Copy this folder to onboard any new company app
├── examples/                     # Self-contained runnable DDT reference suite (no server needed)
├── fixtures/                     # Shared pytest plugins (settings, data factory, Playwright tracing)
├── tests_self/                   # Unit tests verifying `core/` offline
├── scripts/
│   └── run_ddt_audit.py          # Generates styled input XLSX + 2-tab color-coded results XLSX/CSV
├── api_collections/_template/    # Bruno plain-text Git-versioned API collection template
├── manual_qa/                    # Manual Test Case, RTM CSV, and Exploratory Charter templates
├── non_functional/               # Locust, k6, and security/accessibility gate guides
└── .github/                      # Issue templates + GitHub Actions QA pipeline
```

---

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# 1. Lint
ruff check .

# 2. Run offline core self-tests + Pattern A & B DDT examples
pytest -m "core or example"

# 3. Generate styled Excel Audit Workbook (reports/ddt/test_results.xlsx)
python scripts/run_ddt_audit.py

# 4. Optional: install Playwright for Web UI E2E tests
pip install -r requirements-e2e.txt
playwright install chromium
```

Or use `Makefile` shortcuts: `make lint`, `make test-core`, `make test-ddt`, `make ddt-audit`, `make test-api`, `make test-e2e`, `make allure-report`.

---

## Onboarding a New Company Application

1. Copy `apps/_template/` → `apps/<app_name>/`.
2. Add `<APP>_API__URL`, `<APP>_WEB__URL`, and test credentials to `.env.example` (never commit real `.env`).
3. Define endpoints in `routes.py` (`APIRoutes(str, Enum)`), contracts in `schemas.py` (`Decimal` for currency), client methods in `client.py`, and Playwright Page Objects in `pages/`.
4. Copy `api_collections/_template/` → `api_collections/<app_name>/` for exploratory Bruno collections.
5. Register the `<app_name>` marker and add `apps/<app_name>` to `testpaths` in `pytest.ini`.
6. Follow the PR/Merge/Nightly/RC quality gates:
   - **Every PR:** `ruff` + unit/inline DDT + Semgrep + Trivy (`< 5 min`).
   - **Merge to Main:** API/integration + external CSV/XLSX DDT + Playwright smoke E2E.
   - **Nightly / Staging:** Full E2E + k6/Locust + OWASP ZAP + axe-core + flake budget `< 1%`.
   - **Release Candidate:** Exploratory charter + RTM review + 0 open P0 bugs.

---

## Attributions & Ownership

See [LICENSE](LICENSE). Core HTTP client, JSON Schema contract validation, and Allure CI structure were adapted from Apache-2.0 patterns (`python-api-tests`); Page Object Model and DDT modules are clean original implementations. All future extensions belong entirely inside this repository.
