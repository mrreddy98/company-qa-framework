# Defect Lifecycle, Severity/Priority & SLA Standard

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-002` |
| **Version** | `1.0.0` |
| **Status** | `Approved Baseline` |
| **Issue Template** | `.github/ISSUE_TEMPLATE/bug_report.md` |
| **Quick Triage Sheet** | `manual_qa/defect_triage_matrix.md` |

---

## 1. Defect Lifecycle

Every confirmed defect is tracked from discovery to verified closure in GitHub Issues (or the synced corporate tracker) using the standardized workflow below.

```mermaid
stateDiagram-v2
    [*] --> New
    New --> Triaged : Evidence complete & confirmed reproducible
    New --> Closed : Invalid / Duplicate / Cannot Reproduce (with reason)
    Triaged --> In_Progress : Assigned to owner & prioritized
    Triaged --> Deferred : Accepted risk / scheduled for future release
    In_Progress --> Fixed_in_PR : Fix PR opened with regression test
    Fixed_in_PR --> Ready_for_QA : PR merged & deployed to test env
    Ready_for_QA --> Verified : Original repro passes + regression green
    Ready_for_QA --> Reopened : Repro still fails or fix introduced regression
    Reopened --> In_Progress : Routed back to owner with fresh evidence
    Verified --> Closed : Release note / RTM updated
    Deferred --> Triaged : Re-evaluated during next release planning
    Closed --> [*]
```

### State Definitions & Transition Rules

| State | Owner | Entry Condition | Required Action / Exit Criteria |
| :--- | :--- | :--- | :--- |
| **New** | Reporter (QA/Dev/Support) | Defect discovered; bug ticket created from `bug_report.md` | Complete mandatory evidence checklist; no secrets or real PII attached. |
| **Triaged** | QA Lead + PM/PO | Confirmed valid & reproducible | Severity, Priority (`P0–P3`), Root-Cause candidate, app label, and RTM link assigned. |
| **In Progress** | Assigned Engineer | Prioritized & pulled into active work/hotfix | Root cause investigated; fix + automated regression test written. |
| **Fixed in PR** | Assigned Engineer | PR opened linking `Fixes #<issue>` | CI green; PR reviewer verifies test coverage matches defect scenario. |
| **Ready for QA** | Dev / CI Release | Fix merged & deployed to target test/staging env | Build/SHA recorded on ticket; ready for independent verification. |
| **Verified** | QA Engineer | Independent verifier (not PR author) re-runs original steps | Evidence of passing re-test attached; adjacent regression checks pass. |
| **Closed** | QA Lead / Automation | Verified in target env (and prod for hotfixes), OR closed as Duplicate/Invalid | RTM `defect_issue` / `coverage_status` updated; final Root-Cause label applied. |
| **Reopened** | QA Engineer | Fix fails verification or causes regression | New evidence posted; SLA clock resumes at higher visibility; routed to `In Progress`. |
| **Deferred** | PM/PO + QA Lead | Not fixed in current release (allowed only for P2/P3 or written-waiver P1) | Written justification, customer impact, workaround, and target release recorded. |

---

## 2. Severity vs. Priority Matrix

- **Severity** measures **technical/business impact** on users, data, or security (set by QA/Engineering).
- **Priority** measures **urgency to fix** relative to business schedule (set by PM/PO + QA Lead).

| Severity \ Priority | Critical Urgency | High Urgency | Normal Urgency | Low Urgency |
| :--- | :--- | :--- | :--- | :--- |
| **S1 — Blocker / Catastrophic** (outage, data loss/corruption, auth bypass, payment failure, zero workaround) | **P0** | **P0** | **P1** *(rare; requires VP waiver)* | **P1** *(never P3)* |
| **S2 — Major / Critical** (core flow broken, severe degradation, broken RBAC/security flaw, painful workaround) | **P0** | **P1** | **P1 / P2** | **P2** |
| **S3 — Moderate** (non-core feature defect, partial validation gap, reasonable workaround exists) | **P1** *(e.g. key customer demo)* | **P2** | **P2** | **P3** |
| **S4 — Minor / Cosmetic** (typo, slight alignment, non-blocking visual polish) | **P2** *(e.g. legal/brand copy)* | **P3** | **P3** | **P3** |

> For concrete examples across Web, API, Security, and Accessibility, use [`manual_qa/defect_triage_matrix.md`](../../manual_qa/defect_triage_matrix.md).

---

## 3. Target SLAs & Escalation Paths

| Priority | Initial Ack | Triage Complete | Fix PR / Mitigation | QA Verification | Release Gate Rule | Post-Mortem / RCA |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **P0 (Blocker)** | `≤ 15 min` | `≤ 30 min` | `≤ 4 hours` (hotfix/rollback) | `≤ 1 hour` after deploy | **Hard blocker** — zero open P0s permitted | Mandatory blameless RCA within `48h` |
| **P1 (Critical)** | `≤ 2 hours` | `≤ 4 hours` | `≤ 1 business day` | `≤ 4 business hours` | Fix before release OR written VP/Director waiver + workaround | RCA summary within `5 business days` |
| **P2 (Medium)** | `≤ 1 business day` | `≤ 2 business days` | Current or next sprint (`≤ 10 days`) | `≤ 2 business days` | Document in release notes if deferred | Tracked in sprint retro trends |
| **P3 (Low)** | `≤ 3 business days` | `≤ 5 business days` | Backlog / best effort | Next regression cycle | Non-blocking | Quarterly hygiene review |

*Note: SLA clocks for P0 run **24×7** for production incidents and business-hours-extended during RC freeze. P1–P3 run on business hours (local engineering timezone).*

### Escalation Paths

| Trigger | Level 1 (Immediate) | Level 2 (SLA at 75% / Breach) | Level 3 (Sustained Breach / Exec) |
| :--- | :--- | :--- | :--- |
| **P0 Unacknowledged or Stalled** | On-call Engineer + QA Lead (Slack/Pager) | Engineering Manager + Product Lead | VP Engineering + CTO / Security Lead (if security/PII) |
| **P1 Exceeding 1 Business Day** | Feature Lead + Assigned Dev | Engineering Manager + QA Manager | Release Manager (Go/No-Go escalation) |
| **Repeated Reopens (≥ 2 times)** | Pair-debug (Dev + QA + SDET) | Tech Lead / Architect review | Mandatory test-gap audit before re-merge |
| **Data/PII/Security Incident** | Security On-Call immediately | DPO / Legal / Compliance | Executive Incident Commander |

---

## 4. Root-Cause Taxonomy

Every closed bug **must** carry exactly one primary `rca:*` label to drive defect-prevention metrics:

| Label | Definition | Typical Trigger | Preventive Action |
| :--- | :--- | :--- | :--- |
| `rca:product-bug` | Implementation violates spec, contract, security rule, or expected behavior | Missing validation, off-by-one, race condition, unhandled null | Add regression test at lowest effective pyramid layer |
| `rca:test-bug` | Automated test or manual script is wrong (bad assertion, stale selector, wrong expected value) | Spec changed without updating test, fragile assertion | Fix test + enforce contract/POM hygiene review |
| `rca:env-data-issue` | Failure caused by infra outage, config drift, stale seed data, or expired creds | Wrong env var, unseeded DB, shared mutable fixture | Move to ephemeral infra / API-first setup (`TEST_DATA_MANAGEMENT_POLICY.md`) |
| `rca:spec-change` | Behavior intentionally changed or AC was ambiguous/incomplete during refinement | Undefined boundary behavior, conflicting stakeholder expectation | Clarify AC in ticket; update RTM & test plan |
| `rca:flaky` | Non-deterministic pass/fail with no code change (timing, ordering, parallelism) | Blind sleep, clock skew, async race in test harness | Quarantine with `@flaky` (`FLAKINESS_GOVERNANCE.md`) — 5-day SLA |

---

## 5. Mandatory Evidence Checklist

Tickets submitted without minimum reproducible evidence are returned to reporter as `needs-info` (triage SLA paused).

- [ ] **Metadata:** App name, environment, build version / commit SHA, OS/device/browser version.
- [ ] **Traceability:** Linked Requirement ID (`REQ-XXX`), Test Case ID (`TC-XXX`), and/or RTM row.
- [ ] **Repro Steps:** Minimal numbered steps starting from a clean state (reproducible ≥ 3/3 or exact frequency if intermittent).
- [ ] **Expected vs. Actual:** Concrete statement of expected behavior per spec vs. observed behavior.
- [ ] **Attach Applicable Proof:**
  - **UI / E2E:** Screenshot/screen recording, Playwright trace zip, browser console & failed network log.
  - **API / Contract:** Redacted `curl` or Bruno `.bru` step, HTTP status, request/response body, correlation/trace ID.
  - **DDT / Data:** Exact row ID & workbook diff from `reports/ddt/test_results.xlsx` (or CSV snippet).
  - **Concurrency / Perf:** Concurrent worker count, payload/timestamp sequence, k6/Locust summary metrics.
  - **Security:** Minimal non-destructive PoC, impacted role/endpoint, OWASP category (never exploit production).
- [ ] **Hygiene Check (Mandatory):** All passwords, JWTs, `Authorization` headers, API keys, cookies, and personal data are **masked/redacted** (matches `core/logger.py` `redact_secrets()` standard).
