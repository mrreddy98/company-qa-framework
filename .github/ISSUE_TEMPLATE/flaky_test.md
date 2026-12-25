---
name: Flaky Test Quarantine
about: A P2 to P4 test that passes and fails on the same code. Fix or delete it within 5 business days
title: "[FLAKY] "
labels: ["qa", "flaky", "rca:flaky"]
---

> **P0 or P1 test? Do not quarantine it.** Fix it now. [All rules](https://github.com/mrreddy98/company-qa-framework/blob/main/docs/qa_strategy/FLAKINESS_GOVERNANCE.md).

### Test
- **Test ID, as printed by the gate:**
- **App and category:** `[app / unit, api, e2e …]`
- **Owner:** `@handle`
- **Quarantined on / fix by (5 business days):** `YYYY-MM-DD` / `YYYY-MM-DD`
- **Pull request with the `[flaky]` label and the `quarantine.json` entry:** `#`

### Evidence
- **How often:** `[e.g. 3 failures in 20 runs]`
- **Failing and passing run on the same commit:** `[URL]` / `[URL]`
- **Error, trace or log (no secrets):**

### Likely cause
- [ ] Waiting for a fixed time instead of the result
- [ ] Shared data, or tests that run in parallel
- [ ] Depends on another test or on the order
- [ ] Random data, clock or time zone
- [ ] Selector tied to the layout
- [ ] Outside service, network or overloaded machine
- [ ] **A real product bug.** Open a bug report instead

### Done when
- [ ] The cause is written in a comment
- [ ] **Fixed:** 10 passes in a row, label and entry removed; **or deleted:** the risk is still covered elsewhere
- [ ] The final `rca:*` label is set
