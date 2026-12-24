---
name: Feature Test Plan
about: Shift-left QA checklist for reviewing a feature before merge
title: "[TEST PLAN] "
labels: ["qa", "test-plan"]
---

### Feature & Scope
- Application:
- Requirement / Ticket:
- Target Browsers / Devices / Roles:

### Test Design Checklist
- [ ] Equivalence Partitioning (valid + invalid classes)
- [ ] Boundary Value Analysis (min-1, min, min+1, max-1, max, max+1)
- [ ] Decision Table / Business Rules
- [ ] Negative, Null, Whitespace & Unicode/i18n probes
- [ ] Security (Auth 401/403, IDOR, SQLi, XSS)
- [ ] Concurrency / Idempotency (where applicable)

### Automation Plan
- [ ] Inline raw-input unit/DDT tests (`pytest.mark.parametrize`)
- [ ] External CSV/XLSX DDT sheet (if >25 rows or QA-reviewed)
- [ ] API contract & RBAC tests
- [ ] Thin Playwright POM E2E smoke test (API-first setup)

### Release Sign-Off
- [ ] Zero open P0 bugs
- [ ] All P1 bugs fixed or waived in writing
- [ ] CI quality gates green & flake rate < 1%
