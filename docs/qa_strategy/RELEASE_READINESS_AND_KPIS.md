# Release Readiness, Quality Gates & Executive KPIs

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-005` |
| **Version** | `1.0.0` |
| **Status** | `Approved Baseline` |
| **Printable Gate Checklist** | `manual_qa/entry_exit_checklist.md` |
| **UAT Sign-Off Form** | `manual_qa/uat_signoff_template.md` |

---

## 1. Stage-by-Stage Entry & Exit Criteria

Every change progresses through four standardized quality gates. No gate may be bypassed without a documented risk waiver signed by the Engineering Manager and QA Lead (or VP/Director for P0/Security gates).

| Stage | Target Feedback | Entry Criteria | Mandatory Automated & Manual Checks (Exit Criteria) | Blocking Artifacts |
| :--- | :---: | :--- | :--- | :--- |
| **1. Pull Request (PR)** | `< 5–10 min` | Feature branch up to date; PR template completed; linked ticket/REQ | `ruff check .` green; unit + `core` + inline `ddt` tests 100% pass; Semgrep SAST zero new high/critical findings; Trivy SCA CVE report generated; `0` new secrets/PII; peer code review approved | CI check summary, JUnit XML, DDT audit XLSX, Semgrep/Trivy report |
| **2. Merge to Main** | `< 15 min` | PR gate passed; squash/merge approval granted | API integration + JSON Schema/Pydantic contract tests pass; external CSV/XLSX `ddt` suites pass; Playwright E2E `smoke` suite passes (`-m "smoke and not flaky"`); flake rate `< 0.5%` | Allure results, API diff/schema log, failure traces (if any) |
| **3. Staging / Nightly** | Overnight (`< 60 min`) | Latest `main` deployed cleanly to staging with synthetic seed data | Full `regression` + full `e2e` cross-browser matrix pass; `concurrency` checks pass; `k6`/`Locust` perf smoke meets p95/p99 SLOs; OWASP ZAP/Nuclei DAST scan zero new Critical/High; automated `axe-core` scan green; `@flaky` lane report reviewed; overall flake rate `< 1.0%` | Nightly Allure report, load summary, DAST report, `flaky_test` tickets |
| **4. Release Candidate (RC)** | `1–2 days` pre-release | Code freeze branch cut; staging matches prod config parity; RC build deployed | RTM 100% P0/P1 requirements verified (`manual_qa/rtm_template.csv`); exploratory charter completed (45–60 min); WCAG 2.2 AA manual checklist completed; UAT sign-off approved; **0 open P0 bugs**; all P1 bugs fixed or waived in writing; rollback plan dry-run verified | Signed Go/No-Go Scorecard, RTM CSV, Exploratory Charter, UAT Sign-Off |

---

## 2. Go / No-Go Release Sign-Off Scorecard

Complete this scorecard at the RC Release Readiness Review. **Any `FAIL` in a Hard Gate triggers an automatic `NO-GO`** until resolved or escalated to Executive Waiver.

| # | Dimension | Gate Type | Target Threshold | Actual Result | Status (`PASS / WARN / FAIL`) | Evidence Link |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| **1** | **Open P0 (Blocker) Defects** | **Hard Gate** | `0` open | `[#]` | `[ ]` | `[Query URL]` |
| **2** | **Open P1 (Critical) Defects** | **Hard Gate** | `0` open (or written Director waiver + workaround) | `[#]` | `[ ]` | `[Query / Waiver URL]` |
| **3** | **P0/P1 Requirement Coverage (RTM)** | **Hard Gate** | `100%` covered & passing | `[%]` | `[ ]` | `[RTM CSV]` |
| **4** | **PR / Merge / Smoke Pass Rate** | **Hard Gate** | `100%` blocking suites green | `[%]` | `[ ]` | `[CI Run URL]` |
| **5** | **Security (SAST, SCA, DAST, Auth/RBAC)** | **Hard Gate** | `0` unmitigated Critical/High vulnerabilities | `[#]` | `[ ]` | `[Semgrep/Trivy/ZAP]` |
| **6** | **TDM / Zero-PII & Secrets Compliance** | **Hard Gate** | `0` real PII or leaked secrets | `[#]` | `[ ]` | `[Scan / Audit]` |
| **7** | **Flake Rate (7-day rolling)** | Advisory / Escalate | `< 1.0%`; zero P0 tests in `@flaky` past 5-day SLA | `[%]` | `[ ]` | `[Flake Dashboard]` |
| **8** | **Performance / Load SLOs** | Hard Gate (for perf-impacting changes) | p95/p99 & error rate within agreed SLA (no `> 10%` regression) | `[ms / %]` | `[ ]` | `[k6 / Locust Report]` |
| **9** | **Accessibility (WCAG 2.2 AA)** | Advisory / Mandatory for UI | `0` blocker `axe-core` + manual checklist complete | `[#]` | `[ ]` | `[a11y Checklist]` |
| **10** | **Exploratory Charter & UAT Sign-Off** | **Hard Gate** | Completed & signed by PM/PO | `[Y/N]` | `[ ]` | `[UAT Form]` |
| **11** | **Observability & Rollback Readiness** | **Hard Gate** | Dashboards/alerts live; rollback tested & `< 15 min` | `[Y/N]` | `[ ]` | `[Runbook Link]` |

**Decision Criteria**
- **GO:** All Hard Gates `PASS`; `WARN` items have named owners and follow-up dates.
- **CONDITIONAL GO:** Only advisory items warn OR a single P1 carries written VP/Director waiver with documented customer workaround and monitoring alert.
- **NO-GO:** Any Hard Gate is `FAIL` without executive waiver.

---

## 3. Executive QA & SDET KPIs

These metrics measure **effectiveness, speed, stability, and return on investment** — never vanity counts like raw total test cases or lines of test code.

| KPI | Formula / Definition | Target Benchmark | Data Source | Cadence | Accountable Owner |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **Defect Escape Rate (DER)** | `(Prod Bugs ÷ (Pre-Prod Bugs + Prod Bugs)) × 100` | **`< 5%`** | Issue tracker (`env:prod` vs `staging/qa`) | Monthly / Quarterly | QA Lead & Eng Manager |
| **P0/P1 Requirement Coverage** | `(P0+P1 REQs with passing manual or automated link ÷ Total P0+P1 REQs) × 100` | **`100%`** | `rtm_template.csv` / tracker | Per Release | QA Lead |
| **PR Feedback Time** | Median & p95 elapsed time from PR push to required CI checks complete | **`< 5 min` median / `< 10 min` p95** | GitHub Actions timings | Weekly | DevOps / SDET Lead |
| **Flake Rate** | `(Tests passing & failing on same SHA ÷ Total unique runs) × 100` | **`< 1.0%`** (`0%` PR gate) | CI rerun telemetry / Allure history | Weekly | SDET Lead |
| **Mutation Score** | `(Killed Mutants ÷ Total Valid Mutants) × 100` on critical domain modules | **`> 75%`** | Mutation tool (e.g. `mutmut` / Stryker) | Monthly / Quarterly | Tech Lead & SDET |
| **MTTD (Mean Time to Detect)** | Median time from defect/regression injection or prod onset to alert/bug filed | **`< 15 min`** (CI/prod P0) | CI alerts / observability / incident log | Monthly | DevOps / SRE & QA |
| **MTTR (Mean Time to Resolve)** | Median time from P0/P1 incident/bug detected to verified fix deployed | **P0 `< 2h`**, **P1 `< 8h`** (business hrs) | Incident tracker + deploy log | Monthly | Engineering Manager |
| **Automation ROI** | `(Manual Exec Hours Saved − (Creation + Maintenance Hours)) ÷ (Creation + Maintenance Hours)` | **`> 1.5×` by Month 6** (positive trend) | QA execution logs + CI run counts | Quarterly | QA Manager / SDET Lead |
| **Quarantine SLA Compliance** | `(Flaky tickets closed in ≤ 5 business days ÷ Total flaky tickets) × 100` | **`≥ 95%`** | GitHub Issues (`flaky` label) | Bi-weekly | SDET Lead |
| **Reopen Rate** | `(Reopened Defects ÷ Total Resolved Defects) × 100` | **`< 5%`** | Issue tracker workflow history | Sprint / Monthly | Eng Manager & QA Lead |

---

## 4. Governance & Review Cadence

| Ceremony | Frequency | Participants | Primary Focus |
| :--- | :--- | :--- | :--- |
| **Defect & Flake Triage** | 2–3× weekly (or daily in RC freeze) | QA Lead, Dev Leads, PM/PO | Prioritize new bugs, clear P0/P1, review `@flaky` 5-day SLA board |
| **Sprint Quality Retro** | End of sprint | Whole squad | Reopen rate, `rca:*` trends, PR feedback latency, test-gap promotions |
| **Release Readiness Review (Go/No-Go)** | Per release | PM/PO, QA Lead, Eng Manager, DevOps, Security (as needed) | Score Go/No-Go table, approve waivers, confirm rollback plan |
| **Executive Quality Review** | Monthly / Quarterly | Engineering & Product Leadership | DER, Mutation Score, MTTD/MTTR, Automation ROI, budget/resourcing |

> **Anti-Gaming Guardrail:** Never tie individual developer or QA performance bonuses to raw bug counts or line-coverage % alone. Pair quantitative KPIs with qualitative outcomes (escaped defect severity, customer CSAT, and RCA action completion).
