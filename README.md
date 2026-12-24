# Company QA & SDET Automation Framework (Enterprise Edition)

Self-contained, company-owned, **MNC-grade Quality Engineering platform** built to scale across **every company application** with **zero runtime dependency on external reference repositories**.

It brings together the discipline of three core functions in one repository:
- **QA Strategy & Governance** — Test pyramid, shift-left SDLC, defect lifecycle & P0–P3 SLA, flaky quarantine SLA, TDM/Zero-PII policy, release readiness Go/No-Go gates, manual QA playbooks, and WCAG 2.2 AA checklists.
- **Enterprise QA Architecture & DevSecOps** — Layered monorepo design, ADRs (`ADR-001` to `ADR-006`), Zero-Trust secrets & RBAC isolation, 4 multi-stage GitHub Actions workflows, pinned actions, `CODEOWNERS`, `dependabot`, pre-commit hooks, Semgrep/Trivy/Gitleaks/CycloneDX SBOM, and k6/Locust load suites.
- **Core SDET Automation Engine** — `pytest` + `httpx` (retries + auth providers) + `Pydantic v2` + OpenAPI/JSON Schema contracts + security assertions + read-only DB assertions + Playwright POM/components/axe-core/visual snapshots + CSV/XLSX/JSON DDT + PII/schema validator + metrics/gate evaluator + flaky quarantine registry + CLI app scaffolding.

> **App-agnostic by design:** This repository does not hardcode or wire any single product. Every company application is onboarded cleanly under `apps/<app_name>/` via `python scripts/new_app.py --name <app_name>`.

---

## Documentation Index

### Architecture & Decisions
- [System Architecture & Layered Design](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Environments & Zero-Trust Secrets](docs/architecture/ENVIRONMENTS_AND_SECRETS.md)
- [CI/CD Quality Gates Pipeline](docs/architecture/CICD_QUALITY_GATES.md)
- [Observability, Logging & Metrics](docs/architecture/OBSERVABILITY_AND_METRICS.md)
- [Ownership, Licensing & SBOM Policy](docs/architecture/OWNERSHIP_AND_LICENSING.md)
- **ADRs:** [ADR-001 Monorepo](docs/adr/ADR-001-standalone-qa-monorepo.md) · [ADR-002 Unified Python Stack](docs/adr/ADR-002-unified-python-test-stack.md) · [ADR-003 API-First E2E Setup](docs/adr/ADR-003-api-first-e2e-data-setup.md) · [ADR-004 CSV SoT + XLSX Audit](docs/adr/ADR-004-csv-source-of-truth-xlsx-audit.md) · [ADR-005 Zero-Trust Secrets](docs/adr/ADR-005-zero-trust-secrets-and-logging.md) · [ADR-006 Flaky Quarantine SLA](docs/adr/ADR-006-flaky-test-quarantine-sla.md)

### QA Strategy & Governance
- [Master Test Strategy](docs/qa_strategy/MASTER_TEST_STRATEGY.md)
- [Defect Lifecycle & SLA](docs/qa_strategy/DEFECT_LIFECYCLE_AND_SLA.md)
- [Flakiness Governance](docs/qa_strategy/FLAKINESS_GOVERNANCE.md)
- [Test Data Management & Zero-PII Policy](docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md)
- [Release Readiness Gates & KPIs](docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md)

### Onboarding & Engineering Standards
- [Day-1 Developer Setup](docs/onboarding/DAY_1_DEVELOPER_SETUP.md)
- [New App Onboarding (10 Minutes)](docs/onboarding/NEW_APP_ONBOARDING.md)
- [Code Review Standards](docs/onboarding/CODE_REVIEW_STANDARDS.md)

### Manual QA Templates (`manual_qa/`)
- [Master Test Plan](manual_qa/master_test_plan_template.md) · [Entry/Exit Checklist](manual_qa/entry_exit_checklist.md) · [Test Case](manual_qa/test_case_template.md) · [RTM CSV](manual_qa/rtm_template.csv) · [Exploratory Charter](manual_qa/exploratory_charter.md) · [Defect Triage Matrix](manual_qa/defect_triage_matrix.md) · [WCAG 2.2 AA Checklist](manual_qa/accessibility_manual_checklist.md) · [UAT Sign-Off](manual_qa/uat_signoff_template.md)

### Non-Functional Suites (`non_functional/`)
- [Load Testing (k6 smoke/load/stress/soak & Locust)](non_functional/load/README.md)
- [Security (Semgrep, Trivy, Gitleaks, OWASP ZAP, Nuclei, SBOM)](non_functional/security/README.md)
- [Accessibility (axe-core, Lighthouse CI, WCAG 2.2 AA)](non_functional/accessibility/README.md)

---

## Repository Structure

```text
company-qa-framework/
├── core/                         # App-agnostic enterprise automation engine
│   ├── config.py                 # Typed multi-app pydantic-settings config
│   ├── logger.py                 # Text/JSON logger with dedup + secret redaction
│   ├── fakers.py                 # Seeded Faker + Decimal ROUND_HALF_UP + unique run tags
│   ├── metrics.py                # MetricsCollector + QualityGateThresholds JSON summary
│   ├── quarantine.py             # Pure-JSON flaky quarantine registry (5-business-day SLA)
│   ├── http/                     # BaseClient, retry/backoff (idempotent-only), auth providers, hooks
│   ├── assertions/               # Status, Decimal, diffs, JSON Schema, OpenAPI contract, security
│   ├── db/                       # Read-only SQL assertion client (SQLite / SQLAlchemy)
│   ├── ui/                       # Playwright BasePage, semantic components, axe a11y, visual diff
│   └── ddt/                      # CSV/XLSX/JSON/JSONL loaders, schema+PII validator, Excel reporter
├── apps/_template/               # Complete copy-paste blueprint (API, Contract, DDT, Sec, Concurrency, E2E, A11y)
├── examples/                     # Self-contained runnable DDT reference suite (no server required)
├── fixtures/                     # Shared pytest plugins (settings, data factory, Playwright trace/shots)
├── scripts/                      # new_app.py, run_ddt_audit.py, validate_rtm.py, check_ddt_schema.py, check_quarantine.py
├── tests_self/                   # Comprehensive offline unit tests for core/ and CLIs
├── api_collections/_template/    # Bruno plain-text Git-versioned API collection template
├── manual_qa/                    # IEEE 829 / ISO 29119-inspired manual QA & sign-off templates
├── non_functional/               # k6, Locust, Semgrep, Trivy, Gitleaks, and Accessibility suites
├── docs/                         # architecture/, adr/, qa_strategy/, onboarding/
└── .github/                      # CODEOWNERS, dependabot, PR/issue templates, 4 CI/CD workflows
```

---

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Lint & format check
make lint

# Offline self-tests + Pattern A & B DDT examples
make test-core

# Generate styled 2-tab Excel DDT Audit Workbook (reports/ddt/test_results.xlsx)
make ddt-audit

# Governance checks
make check-ddt
make check-rtm
make check-quarantine

# Scaffold a new company app (dry-run preview first)
python scripts/new_app.py --name billing_portal --dry-run
```

For browser E2E and load tests:

```bash
pip install -r requirements-e2e.txt
playwright install chromium
```

---

## CI/CD Workflows (`.github/workflows/`)

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `qa-pipeline.yml` | Every PR & `main` push | Lint, format, core/DDT tests, Excel audit, Trivy secrets, Semgrep SAST, CycloneDX SBOM |
| `nightly-regression.yml` | Daily cron + manual | Python 3.11/3.12 matrix, quarantined `@flaky` lane, optional Playwright E2E lane |
| `security-and-sbom.yml` | Weekly cron + manual | Full CycloneDX SBOM, Trivy SCA/secret/misconfig audit, Semgrep SAST (90-day retention) |
| `release-gate.yml` | Manual dispatch | Semver check, full gate bundle, optional app smoke gate, Go/No-Go step summary |

---

## Attributions & Ownership

See [LICENSE](LICENSE). Patterns adapted from Apache-2.0 references (`python-api-tests`) are attributed explicitly; all core modules, POM helpers, DDT validators, governance docs, ADRs, workflows, and templates are maintained inside this repository with zero dependency on external third-party repos remaining online.
