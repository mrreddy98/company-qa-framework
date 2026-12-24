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
| **Reviewers** | `[Eng Lead, PM/PO, Security/SRE]` |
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

## 4. Test Approach

Paste the output of `python scripts/qa.py plan /path/to/app`. It lists every category, its command or checklist, and the gaps. Then add what it cannot know:

- **Highest risks, and the test that covers each one:** `[e.g. double payment: P0 API test]`
- **Tools that differ from the recipe:** `[as in qa.yaml]`
- **Waivers:** `[category, reason, approver, end date]`
- **Speed targets:** `[action, p95, peak load]`
- **Manual checklists for this release:** `[names and testers]`

### Test Suspension & Resumption Criteria
- **Suspend testing if:** Staging build fails smoke health check, P0 blocker prevents core login/navigation, environment/DB corruption invalidates results, or real PII/secret leak is discovered.
- **Resume testing when:** Fix deployed, smoke passes 100%, clean synthetic seed restored, and build SHA updated in defect/execution tracker.

---

## 5. Environment, Browser & Device Matrix

| Environment | URL / Namespace | Purpose | Data Policy | Owner |
| :--- | :--- | :--- | :--- | :--- |
| **`local`** | `localhost` | While coding, before every push | Made up | Developer |
| **`dev`** | `[URL]` | Every pull request and merge | Made up, removed afterwards | Developers |
| **`staging`** | `[URL]` | Nightly, release, UAT | Made up or masked | QA lead |
| **`prod`** | `[URL]` | Read-only smoke test after deploy | One read-only test account | Person on watch |

What may run where: [`environments.yaml`](../rulebook/environments.yaml).

**Supported clients.** The rows are examples; choose yours with the [compatibility matrix](compatibility_matrix.md)
| Platform / OS | Browser / Client | Viewport(s) | Coverage |
| :--- | :--- | :--- | :--- |
| Linux / Windows | Chrome (latest, latest−1) | `1440×900`, `1280×720` | Automated + Manual |
| macOS | Safari / WebKit (latest) | `1440×900` | Nightly + RC Spot-check |
| Windows / macOS | Firefox (latest) | `1440×900` | Nightly |
| Mobile (iOS/Android) | Safari / Chrome Mobile | `390×844` | Automated + Manual |
| Tablet | Safari / Chrome | `768×1024` | RC Spot-check |

---

## 6. Test Data Management & Security

Confirm adherence to [`docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md`](../docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md):
- [ ] **Zero Real PII** — synthetic accounts (`@example.com`) and seeded generators only.
- [ ] **Seeded Determinism** — generator seed recorded (`seed = [...]`).
- [ ] **Unique Run Namespacing** — every test uses its own unique names.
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
- **Exit Criteria:** Section 4 of that checklist is complete, including `qa.py gate` on the release commit.

---

## 9. Schedule & Milestones

| Milestone | Target Date (UTC) | Deliverable | Owner |
| :--- | :---: | :--- | :--- |
| Test Plan & RTM Baseline | `[YYYY-MM-DD]` | Approved MTP + RTM draft | QA Lead |
| Code Complete / Automation Ready | `[YYYY-MM-DD]` | `merge` stage green | Developers |
| Code Freeze & RC Cut | `[YYYY-MM-DD]` | RC deployed to staging | DevOps / Release |
| Regression, Perf, Security & A11y | `[YYYY-MM-DD]` | Nightly reports + checklists | Developers / QA / Security |
| Exploratory & UAT Window | `[YYYY-MM-DD]` | Charter notes + UAT sign-off | QA + PM/PO |
| Go / No-Go Review | `[YYYY-MM-DD]` | Signed scorecard | Release Lead |
| Production Deploy & Post-Deploy Smoke | `[YYYY-MM-DD]` | Prod smoke green + monitoring OK | SRE + QA |

---

## 10. Deliverables

- [ ] Populated RTM (`rtm_template.csv` or tracker export)
- [ ] Automated test results (JUnit XML, coverage, gate summary)
- [ ] Security and performance summaries
- [ ] Exploratory Charter notes (`exploratory_charter.md`)
- [ ] Manual checklists for the app type, including `accessibility_manual_checklist.md` for any UI
- [ ] UAT Sign-Off (`uat_signoff_template.md`)
- [ ] Defect list & waivers (if any)

---

## 11. Formal Approval & Sign-Off

| Role | Name | Decision (`Approve / Reject / Conditional`) | Date (UTC) | Signature / Handle |
| :--- | :--- | :---: | :---: | :--- |
| **QA Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Engineering Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Product Manager / PO** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **DevOps / SRE (if infra/perf)** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
