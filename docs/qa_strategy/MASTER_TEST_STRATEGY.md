# Master Test Strategy

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-001` |
| **Version** | `1.0.0` |
| **Status** | `Approved Baseline` |
| **Scope** | All company web, API, batch, and platform applications |
| **Review Cadence** | Quarterly (or upon major architecture / compliance change) |
| **Owner** | QA Engineering & Quality Governance Lead |

---

## 1. Purpose & Quality Principles

This strategy establishes the single, company-wide engineering standard for quality assurance across every application onboarded to `company-qa-framework`. It is **app-agnostic** and designed to prevent defects early, deliver fast PR feedback, eliminate flaky gates, and generate auditable release evidence.

**Core Principles**
1. **Quality is a shared team responsibility** — developers, QA, SDETs, architects, DevOps, and product owners all own quality gates.
2. **Shift-left by default** — testability, edge cases, and non-functional requirements (NFRs) are reviewed during refinement, before code is written.
3. **Fast, deterministic, isolated feedback** — every PR receives signal in under 5–10 minutes without shared mutable state or blind sleeps.
4. **Risk-based automation** — automate repeatable, high-risk, and data-intensive checks; focus manual QA on exploratory, usability, accessibility, and UAT verification.
5. **Evidence-backed releases** — Go/No-Go decisions rely on live metrics, Requirements Traceability Matrix (RTM) coverage, and archived artifacts rather than verbal sign-offs.

---

## 2. Enterprise Test Pyramid

All applications must target the **65 / 25 / 10** investment ratio below. Inversions (ice-cream cones dominated by slow UI E2E tests) require an Architecture/QA Lead waiver and a remediation plan.

```mermaid
flowchart TB
    E2E["10% — Thin E2E UI (Playwright POM) + Exploratory Manual + UAT<br/>Critical user journeys, visual/a11y checks, risk probing"]
    API["25% — API, Contract (JSON Schema / Pydantic), Integration & DDT<br/>Business rules, RBAC, negative/boundary matrices, service boundaries"]
    UNIT["65% — Unit & Component Tests (Isolated, In-Memory)<br/>Domain logic, rounding, validation, edge cases, error paths"]

    E2E --> API --> UNIT
```

| Layer | Target Share | Primary Scope | Framework / Tooling | Typical Execution Time | CI Gate | Repo Location |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **Unit / Component** | **65%** | Pure business logic, validators, state machines, decimal math, helpers | `pytest` (app repos + `tests_self/`) | Seconds (`< 1 min` total) | Every PR (blocking) | App repo + `tests_self/` |
| **API / Contract / Integration / DDT** | **25%** | REST/JSON contracts, schema drift, auth/RBAC, DB/service integration, inline & CSV/XLSX DDT matrices | `pytest` + `httpx` + `Pydantic v2` + `jsonschema` + `core/ddt/` + Bruno | `1–5 min` parallel (`-n auto`) | PR (inline DDT/unit) & Merge to Main (live API/DDT) | `apps/<app>/tests/`, `examples/`, `api_collections/<app>/` |
| **E2E UI + Manual Exploratory** | **10%** | Thin P0/P1 critical journeys via API-first setup, cross-browser smoke, exploratory charters, WCAG 2.2 AA manual checks, UAT | `Playwright (Python)` POM (`core/ui/base_page.py`), `manual_qa/` | `3–10 min` smoke; `15–30 min` nightly | Merge (smoke), Nightly (full), RC (exploratory + UAT) | `apps/<app>/tests/`, `manual_qa/` |

> **Anti-pattern rule:** Never use browser UI flows to set up preconditions or exhaustively test field validation permutations. Seed state via API/fixtures (`core/http/`) and push matrix combinations down to Unit or DDT (`pytest.mark.parametrize` / CSV/XLSX).

---

## 3. Shift-Left Workflow

Defects cost significantly less to prevent in design than to fix in staging or production. QA engages at every phase of the SDLC:

```mermaid
flowchart LR
    A["1. Discovery & Refinement<br/>Acceptance criteria, NFRs, risk tier"] --> B["2. Design & Test Planning<br/>Feature Test Plan issue, RTM draft, API contract"]
    B --> C["3. Build & Local Hygiene<br/>Unit + inline DDT + ruff + self-review"]
    C --> D["4. PR Gates (< 5–10 min)<br/>Lint, unit/core, Semgrep, Trivy, peer review"]
    D --> E["5. Merge to Main<br/>API/contract, external DDT, E2E smoke"]
    E --> F["6. Nightly / Staging<br/>Full regression, load, ZAP, a11y, flake lane"]
    F --> G["7. RC & Release<br/>Exploratory charter, UAT, Go/No-Go scorecard"]
    G --> H["8. Production Telemetry<br/>Synthetics, alerts, escaped-bug RCA loop"]
```

**Shift-Left Mandatory Practices**
- **Three Amigos Refinement:** PM/PO, Dev, and QA agree on testable Acceptance Criteria (AC), boundary conditions, error states, and security/privacy constraints *before* sprint commitment.
- **Feature Test Plan Ticket:** Medium/High-risk features open a `.github/ISSUE_TEMPLATE/feature_test_plan.md` issue linked to the epic/ticket prior to coding.
- **Contract-First APIs:** Publish OpenAPI / Pydantic / JSON Schema Draft 2020-12 definitions early so API automation and frontend development run in parallel.
- **Exploratory Before Release:** Every release candidate receives at least one time-boxed (45–60 min) session using `manual_qa/exploratory_charter.md`. Repeatable bugs found are promoted into automated regression suites.

---

## 4. Test Types & Design Techniques Matrix

| Test Type | Objective | Required Techniques / Checks | Automation Status | Execution Stage | Target Marker / Artifact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Functional** | Verify features match AC and business rules | Positive, negative, error messages, data persistence | Automated (Unit/API/E2E) + Manual verification | PR / Merge / RC | `regression`, `api`, `e2e` |
| **Smoke** | Confirm build stability & critical paths work | Login, health check, core create/read happy path | Fully automated | Every PR / Merge / Post-deploy | `smoke` (`make test-smoke`) |
| **Sanity** | Narrow check after a targeted bug fix or hotfix | Affected flow + immediate upstream/downstream links | Automated + quick manual spot-check | Hotfix / PR re-test | Targeted `pytest -k` + PR evidence |
| **Regression** | Ensure changes do not break existing functionality | Risk-prioritized P0/P1/P2 suites, historical bug guards | Automated | Merge / Nightly / RC | `regression`, `ddt` |
| **Test Design: EP & BVA** | Maximize defect yield with minimal redundant inputs | Valid/invalid partitions; `min-1, min, min+1, max-1, max, max+1`, null/empty/whitespace | Inline DDT (`<25` rows) / External CSV+XLSX (`>=25` rows) | PR / Merge | `ddt` (`scripts/run_ddt_audit.py`) |
| **Test Design: Decision Table** | Verify multi-condition business rule matrices | Rules × conditions matrix (e.g., tier + promo + tax eligibility) | DDT CSV/XLSX with Audit Workbook | PR / Merge | `ddt` |
| **Test Design: State Transition** | Guard illegal lifecycle jumps & terminal states | Allowed/disallowed transitions, replay after cancel/close | Unit + API integration | Merge / Nightly | `api`, `regression` |
| **Test Design: Pairwise / Combinatorial** | Cover multi-factor configs (OS × browser × role × locale) | All-pairs reduction matrix avoiding Cartesian explosion | Automated matrix + manual spot-check | Nightly / RC | CI matrix |
| **Concurrency & Idempotency** | Prevent race conditions, double-charges, lost updates | Parallel requests, duplicate submit, retry with idempotency key | Automated (`ThreadPoolExecutor` / async) | Nightly / RC | `concurrency` |
| **Security (OWASP Web & API Top 10)** | Detect auth/authz, injection, exposure, supply-chain risk | Auth `401/403`, IDOR/BOLA, SQLi/XSS, CSRF, SSRF, rate limits, SAST (Semgrep), CVE (Trivy), DAST (ZAP/Nuclei) | Automated SAST/SCA in PR; DAST + negative API tests nightly | PR (SAST/SCA) + Nightly (DAST) + RC | `security`, `.github/workflows/qa-pipeline.yml` |
| **Performance / Load** | Validate latency SLOs, throughput, saturation, leaks | Baseline, load, stress, spike, soak using k6 / Locust; p95/p99 & error rate thresholds | Automated | Nightly / Pre-RC | `non_functional/load/` |
| **Accessibility (WCAG 2.2 AA)** | Ensure inclusive usability for assistive tech & keyboard users | Automated `axe-core` scan + manual checklist (keyboard, focus, screen reader, contrast, 200% zoom, touch targets) | Hybrid (Automated + Manual) | Nightly (`axe-core`) + RC (manual) | `manual_qa/accessibility_manual_checklist.md` |
| **Compatibility** | Verify consistent UX across supported platforms | Chrome, Firefox, Safari/WebKit (latest 2 versions), Windows/macOS, mobile viewports (390×844), tablet (768×1024) | Automated Playwright matrix + manual device spot-check | Nightly / RC | `e2e` |
| **Localization / i18n** | Validate non-ASCII, RTL, date/currency/timezone formats | Unicode/emoji, `Decimal` `ROUND_HALF_UP`, UTC storage, locale formatting, string expansion/truncation | DDT Unicode probes + manual UI check | Merge (data) / RC (UI) | `ddt`, `manual_qa/` |
| **DR / Resilience** | Prove graceful degradation and recoverability | Dependency timeout, circuit breaker, DB failover, backup restore drill, chaos fault injection | Automated integration tests + scheduled game days | Pre-RC / Quarterly | Ops runbook + resilience tests |
| **UAT (User Acceptance)** | Confirm business readiness and fitness for purpose | End-to-end stakeholder scenarios on staging with realistic synthetic data | Manual (business/PO driven) | Release Candidate | `manual_qa/uat_signoff_template.md` |

---

## 5. Roles & RACI Matrix

**Legend:** **R** = Responsible (executes), **A** = Accountable (single owner/approver), **C** = Consulted (provides input), **I** = Informed (receives updates).

| QA Activity / Deliverable | Dev | QA Engineer | SDET | Architect | DevOps / SRE | PM / PO |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Acceptance criteria & risk tiering | C | C | I | C | I | **A / R** |
| Feature Test Plan & RTM authoring | C | **R** | C | I | I | **A** |
| Unit tests & local lint/hygiene | **A / R** | I | C | C | I | I |
| API / contract / DDT automation | C | C | **A / R** | C | I | I |
| E2E Playwright POM automation | C | C | **A / R** | I | I | I |
| Manual exploratory & WCAG 2.2 AA audits | I | **A / R** | C | I | I | C |
| Test framework core (`core/`, `scripts/`) | C | C | **R** | **A** | C | I |
| CI/CD quality gates & ephemeral envs | C | I | C | C | **A / R** | I |
| Performance / load & DR execution | C | I | **R** | C | **A / R** | I |
| Security scanning & remediation (SAST/DAST) | **R** | C | C | **A** | **R** | I |
| Defect triage & severity/priority assignment | C | **R** | C | C | I | **A** |
| Flaky test quarantine & 5-day SLA fix | **R** | C | **A / R** | I | C | I |
| UAT execution & business sign-off | I | C | I | I | I | **A / R** |
| Release Go / No-Go decision | C | **R** | C | C | C | **A** |

> *Note:* For P0/Security/Compliance waivers, Architecture Lead and Engineering/Product Director co-sign alongside the Accountable owner.

---

## 6. Framework & Governance Index

| Topic | Standard Document / Location |
| :--- | :--- |
| Defect lifecycle, SLAs, RCA taxonomy, evidence | [`DEFECT_LIFECYCLE_AND_SLA.md`](./DEFECT_LIFECYCLE_AND_SLA.md) |
| Flake budget, `@flaky` quarantine, banned patterns | [`FLAKINESS_GOVERNANCE.md`](./FLAKINESS_GOVERNANCE.md) |
| 6 Golden TDM rules, masking, GDPR/SOC 2 cleanup | [`TEST_DATA_MANAGEMENT_POLICY.md`](./TEST_DATA_MANAGEMENT_POLICY.md) |
| Stage entry/exit gates, Go/No-Go scorecard, KPIs | [`RELEASE_READINESS_AND_KPIS.md`](./RELEASE_READINESS_AND_KPIS.md) |
| Master Test Plan, RTM, checklists, UAT sign-off | `manual_qa/` |
| Automated pytest markers & CLI targets | `pytest.ini`, `Makefile`, `.github/workflows/qa-pipeline.yml` |
