# ADR-002: Unified Python Test Stack

- **Status:** Partly superseded by [ADR-007](ADR-007-rulebook-and-recipes.md) (one language for all tests)
- **Date:** 2026-12-24
- **Decision Makers:** `@company/sdet-core`, `@company/qa-leads`

## Context

Enterprise QA organizations frequently split tooling across languages — for example, TypeScript/Playwright for UI, Java/RestAssured for API, Python/pandas for data validation, and custom scripts for Excel reporting. While each tool is strong in isolation, polyglot QA stacks create steep onboarding costs, duplicate configuration/auth layers, prevent API-first UI setup, and fracture CI pipelines.

## Decision

We standardize on a **single unified Python 3.11+ test stack** for API, contract, DDT, audit reporting, and browser E2E automation:

- **Runner & Parallelism:** `pytest` + `pytest-xdist`
- **HTTP Client:** `httpx` (typed sync/async client, native `MockTransport` for offline tests, event hooks)
- **Validation & Config:** `pydantic` v2, `pydantic-settings`, `jsonschema` (Draft 2020-12)
- **Synthetic Data:** `Faker` (deterministic seeding via `QA_SEED`) + `Decimal` for monetary math
- **Audit Reporting:** `openpyxl` (color-coded XLSX workbooks) + `allure-pytest`
- **Browser E2E (optional):** `playwright` + `pytest-playwright` in `requirements-e2e.txt`
- **Code Quality:** `ruff` (lint + format)

Non-Python tools are permitted **only** where specialized open-source engines clearly dominate (e.g., `k6` for high-throughput JS load scripts, `Semgrep` / `Trivy` / `Gitleaks` / `OWASP ZAP` for security, `Bruno` for manual API exploration).

## Consequences

### Positive
- **True API-first E2E:** Playwright UI tests reuse the exact same `apps/<app>/client.py` and Pydantic schemas as API tests with zero serialization mismatch.
- **One language, one lint/CI toolchain:** Every SDET can review and contribute across `core/`, `api/`, `ddt/`, and `e2e/`.
- **Offline fast feedback:** `httpx.MockTransport` enables millisecond unit testing of HTTP clients inside `tests_self/`.
- **Lightweight core install:** Keeping Playwright in `requirements-e2e.txt` keeps API/DDT CI containers small and fast.

### Negative / Trade-offs
- Frontend developers accustomed strictly to TypeScript must learn Python Playwright syntax (mitigated by strict Page Object patterns mirroring Playwright's universal `get_by_role`/`expect` API).
- High-concurrency load generation above a few thousand RPS still benefits from `k6` (explicitly supported under `non_functional/load/`).

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **TypeScript (`@playwright/test`) for both API & UI** | Weaker native ecosystem for Pydantic-grade schema/Decimal financial math, Excel audit workbook styling, and enterprise data/ML validation workflows. |
| **Java / TestNG / RestAssured + Selenium** | Verbose boilerplate, heavier CI memory footprint, slower onboarding compared to pytest fixtures and httpx. |
| **Polyglot stack (TS UI + Python API)** | Forces duplicate auth helpers, duplicate route/schema definitions, and prevents direct reuse of API clients inside E2E fixtures. |
