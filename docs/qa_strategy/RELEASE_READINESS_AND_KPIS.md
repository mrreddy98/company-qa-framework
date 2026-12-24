# Release Readiness, Quality Gates & Executive KPIs

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-005` |
| **Version** | `2.0.0` |
| **Status** | `Approved Baseline` |
| **Printable Gate Checklist** | `manual_qa/entry_exit_checklist.md` |
| **UAT Sign-Off Form** | `manual_qa/uat_signoff_template.md` |

---

## 1. Stages

What runs in each stage, and the gate values, are in [`rulebook.yaml`](../../rulebook/rulebook.yaml). Skipping a required category needs a [waiver](../reference/ENTERPRISE_ROLLOUT.md#3-waivers). Tick the steps in the [entry and exit checklist](../../manual_qa/entry_exit_checklist.md).

| Stage | Where | Aim for | Passes when |
| :--- | :--- | :---: | :--- |
| **1. Pull request** | `local` or CI | under 10 min | `pr` stage and gate pass; no new high or critical security finding; a colleague approved |
| **2. Merge** | `dev` | under 15 min | `merge` stage and gate pass |
| **3. Nightly** | `staging` | under 60 min | `nightly` stage and gate pass; no unexplained slowdown |
| **4. Release** | `staging` | 1–2 days | `release` stage, manual checklists and UAT done; rollback rehearsed; scorecard below signed |
| **5. After deploy** | `prod` | 30 min | Read-only smoke test passes; errors stay normal; otherwise roll back |

---

## 2. Go / No-Go Release Sign-Off Scorecard

Complete this scorecard at the RC Release Readiness Review. **Any `FAIL` in a Hard Gate triggers an automatic `NO-GO`** until resolved or escalated to Executive Waiver.

| # | Dimension | Gate Type | Target Threshold | Actual Result | Status (`PASS / WARN / FAIL`) | Evidence Link |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| **1** | **Open P0 (Blocker) Defects** | **Hard Gate** | `0` open | `[#]` | `[ ]` | `[Query URL]` |
| **2** | **Open P1 (Critical) Defects** | **Hard Gate** | `0` open (or written Director waiver + workaround) | `[#]` | `[ ]` | `[Query / Waiver URL]` |
| **3** | **P0/P1 Requirement Coverage (RTM)** | **Hard Gate** | `100%` covered & passing | `[%]` | `[ ]` | `[RTM CSV]` |
| **4** | **Automated gate (`qa.py gate`) on the release commit** | **Hard Gate** | Passed, all [rulebook gates](../../rulebook/rulebook.yaml) | `[%]` | `[ ]` | `[CI Run URL]` |
| **5** | **Security (SAST, SCA, DAST, Auth/RBAC)** | **Hard Gate** | `0` unmitigated Critical/High vulnerabilities | `[#]` | `[ ]` | `[Semgrep/Trivy/ZAP]` |
| **6** | **TDM / Zero-PII & Secrets Compliance** | **Hard Gate** | `0` real PII or leaked secrets | `[#]` | `[ ]` | `[Scan / Audit]` |
| **7** | **Quarantined tests** | **Hard Gate** | Within the rulebook limit, in date, no P0 or P1 | `[#]` | `[ ]` | `[Gate report]` |
| **8** | **Performance / Load SLOs** | Hard Gate (for perf-impacting changes) | p95/p99 & error rate within agreed targets; at most `10%` slower than the last release | `[ms / %]` | `[ ]` | `[k6 / Locust Report]` |
| **9** | **Accessibility (WCAG 2.2 AA)** | Advisory / Mandatory for UI | `0` blocker `axe-core` + manual checklist complete | `[#]` | `[ ]` | `[a11y Checklist]` |
| **10** | **Exploratory Charter & UAT Sign-Off** | **Hard Gate** | Completed & signed by PM/PO | `[Y/N]` | `[ ]` | `[UAT Form]` |
| **11** | **Observability & Rollback Readiness** | **Hard Gate** | Dashboards/alerts live; rollback tested & `< 15 min` | `[Y/N]` | `[ ]` | `[Runbook Link]` |

**Decision Criteria**
- **GO:** All Hard Gates `PASS`; `WARN` items have named owners and follow-up dates.
- **CONDITIONAL GO:** Only advisory items warn OR a single P1 carries written VP/Director waiver with documented customer workaround and monitoring alert.
- **NO-GO:** Any Hard Gate is `FAIL` without executive waiver. A failed automated gate (row 4) cannot be waived: only a missing category can, through `qa.yaml`.

---

## 3. Executive QA & SDET KPIs

These metrics measure **effectiveness, speed, stability, and return on investment** — never vanity counts like raw total test cases or lines of test code.

| KPI | Formula / Definition | Target Benchmark | Data Source | Cadence | Accountable Owner |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **Defect Escape Rate (DER)** | `(Prod Bugs ÷ (Pre-Prod Bugs + Prod Bugs)) × 100` | **`< 5%`** | Issue tracker (`env:prod` vs `staging/qa`) | Monthly / Quarterly | QA Lead & Eng Manager |
| **P0/P1 Requirement Coverage** | `(P0+P1 REQs with passing manual or automated link ÷ Total P0+P1 REQs) × 100` | **`100%`** | RTM or tracker | Per Release | QA Lead |
| **PR Feedback Time** | Median & p95 elapsed time from PR push to required CI checks complete | **`< 5 min` median / `< 10 min` p95** | CI timings | Weekly | DevOps / SDET Lead |
| **Quarantine Rate** | `(Quarantined tests ÷ All tests) × 100` | `max_flake_rate` in the [rulebook](../../rulebook/rulebook.yaml) | Gate JSON | Weekly | App team lead |
| **Mutation Score** | `(Killed Mutants ÷ Total Valid Mutants) × 100` on critical domain modules | **`> 75%`** | Mutation tool (e.g. `mutmut` / Stryker) | Monthly / Quarterly | Tech Lead & SDET |
| **MTTD (Mean Time to Detect)** | Median time from defect/regression injection or prod onset to alert/bug filed | **`< 15 min`** (CI/prod P0) | CI alerts / observability / incident log | Monthly | DevOps / SRE & QA |
| **MTTR (Mean Time to Resolve)** | Median time from P0/P1 incident/bug detected to verified fix deployed | **P0 `< 2h`**, **P1 `< 8h`** (business hrs) | Incident tracker + deploy log | Monthly | Engineering Manager |
| **Automation ROI** | `(Manual Exec Hours Saved − (Creation + Maintenance Hours)) ÷ (Creation + Maintenance Hours)` | **`> 1.5×` by Month 6** (positive trend) | QA execution logs + CI run counts | Quarterly | QA Lead |
| **Quarantine SLA Compliance** | `(Flaky tickets closed in ≤ 5 business days ÷ Total flaky tickets) × 100` | **`≥ 95%`** | `quarantine.json` and tickets | Bi-weekly | App team lead |
| **Reopen Rate** | `(Reopened Defects ÷ Total Resolved Defects) × 100` | **`< 5%`** | Issue tracker workflow history | Sprint / Monthly | Eng Manager & QA Lead |

---

## 4. Governance & Review Cadence

| Ceremony | Frequency | Participants | Primary Focus |
| :--- | :--- | :--- | :--- |
| **Defect & Flake Triage** | 2–3× weekly (or daily in RC freeze) | QA Lead, Dev Leads, PM/PO | Prioritize new bugs, clear P0/P1, review quarantined tests |
| **Sprint Quality Retro** | End of sprint | Whole squad | Reopen rate, `rca:*` trends, PR feedback latency, test-gap promotions |
| **Release Readiness Review (Go/No-Go)** | Per release | PM/PO, QA Lead, Eng Manager, DevOps, Security (as needed) | Score Go/No-Go table, approve waivers, confirm rollback plan |
| **Executive Quality Review** | Monthly / Quarterly | Engineering & Product Leadership | DER, Mutation Score, MTTD/MTTR, Automation ROI, budget/resourcing |

> **Anti-Gaming Guardrail:** Never tie individual developer or QA performance bonuses to raw bug counts or line-coverage % alone. Pair quantitative KPIs with qualitative outcomes (escaped defect severity, customer CSAT, and RCA action completion).
