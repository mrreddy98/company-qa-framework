---
name: Flaky Test Quarantine
about: Quarantine an intermittent test with @flaky marker and enforce the 5-business-day fix-or-delete SLA
title: "[FLAKY] "
labels: ["qa", "flaky", "rca:flaky"]
---

> **Policy:** See [`docs/qa_strategy/FLAKINESS_GOVERNANCE.md`](../../docs/qa_strategy/FLAKINESS_GOVERNANCE.md). Quarantined tests run in the non-blocking nightly lane (`-m flaky`) and **must be fixed or deleted within 5 business days**.

### Quarantined Test Identification
- **Test Node ID:** `apps/<app>/tests/path/to/test_file.py::TestClass::test_name`
- **Application / Suite:** `[app name / smoke | api | e2e | regression | concurrency]`
- **Assigned Owner:** `@github-handle`
- **Quarantine Date (UTC):** `YYYY-MM-DD`
- **Hard SLA Due Date (+5 business days):** `YYYY-MM-DD`
- **Quarantine PR Link:** `[#PR]`

### Flake Metrics & Evidence
- **Observed Flake Rate (7-day rolling):** `[e.g., 3 failures / 20 runs = 15%]`
- **Failing CI Run URL(s):**
  - Run 1: `[URL]`
  - Run 2: `[URL]`
- **Trace / Allure / Log Link:** `[URL — ensure secrets/PII redacted]`
- **Error Signature / Assertion Snippet:**
  ```text
  [Paste concise failure traceback]
  ```

### Root-Cause Classification *(check all suspected)*
- [ ] Timing / async wait / blind sleep (`time.sleep` or missing `expect_visible` / `wait_for_api_response`)
- [ ] Shared mutable state / test-data collision under `-n auto`
- [ ] Order dependence between tests
- [ ] Unseeded randomness / clock / timezone / float rounding drift
- [ ] Brittle CSS/XPath selector
- [ ] External / third-party sandbox or network instability
- [ ] Environment / infra resource contention
- [ ] Genuine intermittent **product bug** (if confirmed, re-label & link `bug_report.md`!)

### Fix-or-Delete Resolution Checklist
- [ ] Root cause documented in a comment below (no blind timeout inflation or infinite retries)
- [ ] **Option A (Fixed):** Passed **10/10 consecutive runs** (parallel `-n auto` where applicable) AND `@pytest.mark.flaky` marker removed
- [ ] **Option B (Deleted):** Verified redundant or obsolete; RTM coverage verified intact
- [ ] Final `rca:*` label confirmed (`rca:flaky` / `rca:test-bug` / `rca:env-data-issue` / `rca:product-bug`)
