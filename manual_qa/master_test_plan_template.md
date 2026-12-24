# Master Test Plan Template

*Adapted from IEEE 829 / ISO/IEC/IEEE 29119 for pragmatic agile and release-based delivery.*

---

## 1. Document Control

| Field | Value |
| :--- | :--- |
| **Document ID** | `MTP-<APP>-<YYYY-MM>-v1.0` |
| **Application / Product** | `[Application Name]` |
| **Release / Milestone** | `[vX.Y.Z / Sprint NN]` |
| **Author (QA Lead)** | `[Name]` |
| **Reviewers** | `[Eng Lead, PM/PO, SDET Lead, Security/SRE]` |
| **Status** | `Draft / In Review / Approved / Archived` |
| **Linked Strategy** | [`docs/qa_strategy/MASTER_TEST_STRATEGY.md`](../docs/qa_strategy/MASTER_TEST_STRATEGY.md) |
| **Linked RTM** | `[Link to populated rtm_template.csv / tracker view]` |

---

## 2. Objectives & Release Context

Briefly state what business problem this release solves, key architectural changes, and the overall **risk tier** (`Low / Medium / High / Critical`).

- **Primary Release Objective:** `[Summarize release goals]`
- **Key Reference Specs / ADRs / PRD:** `[Links]`
- **Target Go-Live Date (UTC):** `[YYYY-MM-DD]`

---

## 3. Scope

### 3.1 In-Scope
| ID | Feature / Module / API | Priority | Test Layers Required | Owner |
| :--- | :--- | :---: | :--- | :--- |
| `REQ-001` | `[Feature / endpoint / workflow]` | `P0` | Unit + API + DDT + E2E Smoke + Exploratory | `[Name]` |
| `REQ-002` | `[Feature / endpoint / workflow]` | `P1` | Unit + API + DDT | `[Name]` |
| `REQ-003` | `[UI / Accessibility / Perf change]` | `P2` | WCAG 2.2 AA + k6 Smoke + Visual check | `[Name]` |

### 3.2 Out-of-Scope
Explicitly list items **not** tested in this cycle and why (reduces ambiguity during Go/No-Go):
- `[Example: Legacy v1 endpoint scheduled for deprecation in Q3 — unaffected by PRs]`
- `[Example: Real payment processor settlement — validated via sandbox mock only]`
- `[Example: Native mobile app — separate release train]`

---

## 4. Test Approach & Pyramid Split

Align with the company **65% Unit / 25% API+Contract+DDT / 10% E2E+Manual** target:

- **Unit & Component (65%):** `[Scope, coverage expectations, mutation target > 75% on critical domain modules]`
- **API, Contract & DDT (25%):** `[Endpoints, Pydantic/JSON Schema checks, inline parametrize vs CSV/XLSX DDT suites, RBAC/negative probes, concurrency/idempotency]`
- **Web E2E & Exploratory (10%):** `[Critical P0/P1 Playwright POM flows with API-first setup; 45–60 min exploratory charter]`
- **Non-Functional Testing:**
  - Security: `[Semgrep SAST, Trivy SCA, OWASP ZAP/Nuclei DAST, auth/IDOR/SQLi/XSS]`
  - Performance/Load: `[k6/Locust script path, target VUs/RPS, p95/p99 SLOs]`
  - Accessibility: `[Automated axe-core + manual_qa/accessibility_manual_checklist.md]`
  - Compatibility / i18n: `[Browsers, viewports, Unicode/currency/timezone checks]`

### Test Suspension & Resumption Criteria
- **Suspend testing if:** Staging build fails smoke health check, P0 blocker prevents core login/navigation, environment/DB corruption invalidates results, or real PII/secret leak is discovered.
- **Resume testing when:** Fix deployed, smoke passes 100%, clean synthetic seed restored, and build SHA updated in defect/execution tracker.

---

## 5. Environment, Browser & Device Matrix

| Environment | URL / Namespace | Purpose | Data Policy | Owner |
| :--- | :--- | :--- | :--- | :--- |
| **Local / Ephemeral PR** | `localhost` / ephemeral container | Dev unit, lint, inline DDT | Synthetic (`TestDataFactory`) | Dev / CI |
| **QA / Integration** | `[URL]` | API, contract, external DDT, smoke | Namespaced `qa_*` synthetic | DevOps / SDET |
| **Staging (Prod Parity)** | `[URL]` | Full E2E, load, DAST, a11y, UAT | Synthetic rolling 30-day snapshot | DevOps / QA |

**Supported Client Matrix**
| Platform / OS | Browser / Client | Viewport(s) | Coverage |
| :--- | :--- | :--- | :--- |
| Linux / Windows | Chrome (latest, latest−1) | `1440×900`, `1280×720` | Automated + Manual |
| macOS | Safari / WebKit (latest) | `1440×900` | Nightly + RC Spot-check |
| Windows / macOS | Firefox (latest) | `1440×900` | Nightly |
| Mobile (iOS/Android) | Safari / Chrome Mobile | `390×844` | Responsive Playwright + Manual |
| Tablet | Safari / Chrome | `768×1024` | RC Spot-check |

---

## 6. Test Data Management & Security

Confirm adherence to [`docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md`](../docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md):
- [ ] **Zero Real PII** — synthetic accounts (`@example.com`) and seeded generators only.
- [ ] **Seeded Determinism** — generator seed recorded (`seed = [...]`).
- [ ] **Unique Run Namespacing** — `unique_run_tag()` prefixes used for parallel safety.
- [ ] **Zero Secrets in Code/Sheets** — `.env` excluded; CI vault/secrets configured.
- [ ] **Cleanup TTL Confirmed** — automated teardown or nightly purge scheduled.

---

## 7. Risks, Assumptions & Mitigations

| Risk ID | Risk Description | Likelihood (`L/M/H`) | Impact (`L/M/H`) | Mitigation / Contingency | Owner |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `R-01` | `[Third-party sandbox instability delays integration tests]` | `M` | `H` | `[Stub external service in PR/Merge; schedule dedicated nightly probe]` | `[Name]` |
| `R-02` | `[Late schema change invalidates DDT/contract suites]` | `M` | `M` | `[Freeze OpenAPI contract 5 days before RC; run PR schema diff]` | `[Name]` |
| `R-03` | `[Environment drift causes staging-only failures]` | `L` | `H` | `[IaC parity check + pre-RC smoke verification]` | `[Name]` |

**Key Assumptions:** `[e.g., Feature flags documented; monitoring/alerting ready before RC; rollback plan tested]`

---

## 8. Entry & Exit Criteria

Use [`manual_qa/entry_exit_checklist.md`](./entry_exit_checklist.md) for gate execution.

- **Entry Criteria:** Requirements frozen; Feature Test Plan reviewed; PR CI green; RC build deployed to staging; synthetic test data seeded; smoke test passes.
- **Exit Criteria:** 100% P0/P1 RTM requirements passing; `0` open P0 defects; P1 defects fixed or waived in writing; flake rate `< 1%`; SAST/SCA/DAST zero unmitigated Critical/High; exploratory charter, WCAG 2.2 AA checklist, and UAT sign-off complete.

---

## 9. Schedule & Milestones

| Milestone | Target Date (UTC) | Deliverable | Owner |
| :--- | :---: | :--- | :--- |
| Test Plan & RTM Baseline | `[YYYY-MM-DD]` | Approved MTP + RTM draft | QA Lead |
| Code Complete / Automation Ready | `[YYYY-MM-DD]` | Unit, API/DDT, E2E smoke green | Dev + SDET |
| Code Freeze & RC Cut | `[YYYY-MM-DD]` | RC deployed to staging | DevOps / Release |
| Regression, Perf, Security & A11y | `[YYYY-MM-DD]` | Nightly reports + checklists | QA / SDET / Sec |
| Exploratory & UAT Window | `[YYYY-MM-DD]` | Charter notes + UAT sign-off | QA + PM/PO |
| Go / No-Go Review | `[YYYY-MM-DD]` | Signed scorecard | Release Lead |
| Production Deploy & Post-Deploy Smoke | `[YYYY-MM-DD]` | Prod smoke green + monitoring OK | SRE + QA |

---

## 10. Deliverables

- [ ] Populated RTM (`rtm_template.csv` or tracker export)
- [ ] Automated test results (Allure HTML / JUnit XML / DDT Audit `test_results.xlsx`)
- [ ] Security & performance summaries (Semgrep, Trivy, ZAP, k6/Locust)
- [ ] Exploratory Charter notes (`exploratory_charter.md`)
- [ ] WCAG 2.2 AA checklist (`accessibility_manual_checklist.md`)
- [ ] UAT Sign-Off (`uat_signoff_template.md`)
- [ ] Defect list & waivers (if any)

---

## 11. Formal Approval & Sign-Off

| Role | Name | Decision (`Approve / Reject / Conditional`) | Date (UTC) | Signature / Handle |
| :--- | :--- | :---: | :---: | :--- |
| **QA Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Engineering Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **SDET Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Product Manager / PO** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **DevOps / SRE (if infra/perf)** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
