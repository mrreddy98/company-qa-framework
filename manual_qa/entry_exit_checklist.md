# Stage-by-Stage Entry & Exit Gate Checklist

*Printable operational checklist aligned with [`docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md`](../docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md).*

| Release / PR | Build / SHA | Environment | Date (UTC) | Reviewer |
| :--- | :--- | :--- | :--- | :--- |
| `[PR # / vX.Y.Z]` | `[git sha]` | `[PR / Main / Staging / RC]` | `[YYYY-MM-DD HH:MMZ]` | `@handle` |

---

## Gate 1 — Pull Request (Target: `< 5–10 min`)

**Entry Criteria**
- [ ] Branch rebased/up to date with base branch (`main` / `develop`)
- [ ] Ticket / Requirement ID linked in PR description
- [ ] `.github/PULL_REQUEST_TEMPLATE.md` completed including risk level
- [ ] Test design reviewed (Feature Test Plan linked for Medium/High risk)

**Exit Criteria**
- [ ] `ruff check .` (lint & formatting) passes with zero errors
- [ ] Unit + `core` self-tests + inline DDT pass 100% (`pytest -m "core or example"`)
- [ ] New/changed code includes automated tests at the lowest effective pyramid layer
- [ ] Zero blind sleeps, zero shared mutable fixtures, zero unquarantined flakes
- [ ] Zero committed `.env`, real secrets, API keys, tokens, or real PII
- [ ] Semgrep SAST shows zero new Critical/High findings
- [ ] Trivy SCA dependency scan reviewed (no new unmitigated Critical/High CVEs)
- [ ] Required peer code review approved

---

## Gate 2 — Merge to Main (Target: `< 15 min`)

**Entry Criteria**
- [ ] Gate 1 completely passed and PR merged
- [ ] Target integration/QA environment healthy and running synthetic seed data

**Exit Criteria**
- [ ] API integration & Pydantic/JSON Schema contract tests pass (`make test-api`)
- [ ] External CSV/XLSX DDT suites pass and Audit Workbook archived (`make ddt-audit`)
- [ ] Playwright E2E `smoke` suite passes (`make test-smoke`, excludes `@flaky`)
- [ ] Flake rate in merge lane `< 0.5%`
- [ ] Allure results & JUnit XML uploaded to CI artifacts

---

## Gate 3 — Staging / Nightly (Overnight, `< 60 min`)

**Entry Criteria**
- [ ] Latest `main` build deployed to Staging with prod config parity
- [ ] Ephemeral/staging synthetic data refreshed & `qa_*` cleanup completed

**Exit Criteria**
- [ ] Full `regression` suite green (`-m "regression and not flaky"`)
- [ ] Full cross-browser E2E matrix green (Chrome, Firefox, WebKit, Mobile `390×844`)
- [ ] `concurrency` & idempotency checks pass
- [ ] `k6` / `Locust` performance smoke meets p95/p99 latency & error SLOs
- [ ] OWASP ZAP / Nuclei DAST scan reports zero new Critical/High vulnerabilities
- [ ] Automated `axe-core` accessibility scan has zero blocker violations
- [ ] Quarantined `@flaky` lane report reviewed; all tickets within 5-business-day SLA
- [ ] Rolling 7-day flake rate `< 1.0%`

---

## Gate 4 — Release Candidate (RC) & Go/No-Go

**Entry Criteria**
- [ ] Code freeze branch cut; no unapproved feature merges
- [ ] RC artifact built once (promote same artifact to prod — no rebuild)
- [ ] Staging deployment matches target release SHA and feature flags
- [ ] DB migration scripts dry-run on prod-shaped synthetic snapshot

**Exit Criteria**
- [ ] **0 open P0 (Blocker) defects**
- [ ] **0 open P1 (Critical) defects** (or written VP/Director waiver + workaround attached)
- [ ] RTM shows **100% P0/P1 requirements covered and passing**
- [ ] Time-boxed exploratory session completed (`manual_qa/exploratory_charter.md`)
- [ ] Manual WCAG 2.2 AA verification completed (`manual_qa/accessibility_manual_checklist.md`)
- [ ] Business/Product UAT signed off (`manual_qa/uat_signoff_template.md`)
- [ ] Release notes & deferred P2/P3 known limitations documented
- [ ] Observability dashboards/alerts active; rollback runbook tested (`< 15 min` RTO)
- [ ] Formal Go/No-Go Scorecard signed off

---

## Gate 5 — Expedited Hotfix (P0 Production Only)

*May never bypass security/PII hygiene or peer review.*

- [ ] Root cause isolated & minimal patch prepared (no unrelated refactors)
- [ ] Automated regression test added reproducing the exact incident
- [ ] Targeted sanity + `smoke` + `lint` + SAST checks green
- [ ] Independent peer review + QA/On-call verification on staging
- [ ] Post-deploy production smoke passed & monitoring verified green for `30 min`
- [ ] Blameless RCA & permanent test-gap ticket scheduled (within `48h`)

---

## Gate 6 — After Every Production Deploy

- [ ] Named person on watch who can roll back
- [ ] Read-only `[P0]` smoke test passes against production
- [ ] Error rate and response time watched for `30 min` and within normal range
- [ ] Rolled back at once if either check fails, then investigated
