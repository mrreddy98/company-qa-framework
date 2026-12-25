---
name: Feature Test Plan
about: Agree on what to test before the code is written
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
Lowest level that can catch the bug first. Commands: `python scripts/qa.py plan /path/to/app`
- [ ] Unit or component tests for rules, limits and field errors
- [ ] API and contract tests, including no login and wrong user
- [ ] One end-to-end journey, only if the flow is critical
- [ ] `[P0]` or `[P1]` in the names of the most important tests

### Release Sign-Off
- [ ] Zero open P0 bugs
- [ ] All P1 bugs fixed or waived in writing
- [ ] `qa.py gate` passes on the release commit
