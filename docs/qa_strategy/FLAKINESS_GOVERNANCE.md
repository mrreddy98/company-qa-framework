# Flakiness Governance & Quarantine Policy

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-003` |
| **Version** | `1.0.0` |
| **Status** | `Approved Baseline` |
| **Flake Budget** | `< 1.0%` across blocking CI suites |
| **Fix-or-Delete SLA** | `5 business days` from quarantine |
| **Pytest Marker** | `@pytest.mark.flaky` (configured in `pytest.ini`) |
| **Quarantine Ticket** | `.github/ISSUE_TEMPLATE/flaky_test.md` |

---

## 1. Why Flakiness Is Treated as a Build Defect

A single flaky test erodes trust in CI, trains engineers to blindly re-run red builds, masks real regressions, and burns runner compute. Under this policy, **intermittent tests are never ignored and never "fixed" with infinite retries.**

---

## 2. Flake Budget & Measurement

$$\text{Flake Rate (\%)} = \frac{\text{Tests exhibiting both PASS and FAIL on identical commit SHA}}{\text{Total unique test executions in rolling 7-day window}} \times 100$$

| Suite Tier | Target Flake Rate | Warning Threshold | Action on Breach |
| :--- | :---: | :---: | :--- |
| **PR Gate (`core`, `unit`, inline `ddt`)** | `0.0%` | `> 0.2%` | Immediate quarantine + owner ping within same business day |
| **Merge Gate (`api`, `smoke`, external `ddt`)** | `< 0.5%` | `≥ 0.5%` | Quarantine offending tests; freeze non-essential test additions in module |
| **Nightly / Full E2E (`e2e`, `regression`, `concurrency`)** | `< 1.0%` | `≥ 1.0%` | Release gate flagged **AMBER**; mandatory flake-burn-down sprint priority |

*Retries policy:* Blocking suites allow at most **1 diagnostic rerun** for reporting flake detection — never to silently turn a failing P0 security/auth/payment check green without flagging it as flaky.

---

## 3. Detection Rules

A test is classified as **flaky** when any of the following occurs:
1. **Same-SHA Divergence:** Fails on run 1 and passes on retry (or vice versa) with zero code, data, or dependency change.
2. **Repeated Nightly Oscillation:** Switches between `PASS` and `FAIL` ≥ 2 times within 14 rolling runs.
3. **Parallelism Sensitivity:** Passes sequentially (`-n 0`) but fails intermittently under parallel workers (`pytest -n auto`).
4. **Order Dependence:** Passes in isolation but fails when executed after another test (or vice versa).

---

## 4. `@flaky` Quarantine Workflow (5-Business-Day SLA)

```mermaid
flowchart LR
    D["Flaky Test Detected"] --> Q["1. Quarantine PR<br/>Add @pytest.mark.flaky(reason=...)<br/>+ open flaky_test.md ticket"]
    Q --> N["2. Non-Blocking Nightly Lane<br/>Excluded from blocking PR/Merge<br/>(`-m 'not flaky'`)"]
    N --> F{"3. Fix or Delete<br/>within 5 business days"}
    F -- "Root cause fixed" --> V["4. Re-Entry Proof<br/>10/10 consecutive green runs<br/>(parallel where applicable)"]
    V --> P["5. Promote Back<br/>Remove @flaky marker & close ticket"]
    F -- "Redundant / low value" --> R["Delete Test & Document<br/>Cover risk at lower pyramid layer"]
    F -- "SLA Breached (Day 6+)" --> E["Escalate to EM/QA Lead<br/>Default action: delete or block team PRs"]
```

### Step-by-Step Procedure
1. **Open a quarantine ticket** using [`.github/ISSUE_TEMPLATE/flaky_test.md`](../../.github/ISSUE_TEMPLATE/flaky_test.md). Populate: test node ID, flake rate, Allure/Playwright trace URL, suspected root cause, assigned owner, and hard due date (**+5 business days**).
2. **Mark the test in code** (never skip silently or comment it out):
   ```python
   @pytest.mark.flaky  # Quarantine: #<issue-id> | Owner: @handle | Due: YYYY-MM-DD
   def test_example_async_flow(...):
       ...
   ```
3. **Verify lane routing:** Blocking commands in `Makefile` already exclude quarantined tests via `-m "api and not flaky"`, `-m "e2e and not flaky"`, and `-m "smoke and not flaky"`. The nightly quarantine job runs `-m flaky` non-blockingly to collect reproduction traces.
4. **Fix or delete within 5 business days:**
   - **Fix:** Remove the root cause (not by inflating timeouts blindly or adding `time.sleep()`).
   - **Delete:** If the test duplicates unit/API coverage or tests an obsolete flow, delete it cleanly and verify RTM coverage remains intact.
5. **Re-entry verification (Un-quarantine):** Pass **10 consecutive runs** (including `-n auto` parallel execution for API/DDT suites) with zero failures before removing `@pytest.mark.flaky`. Close the ticket with the root-cause label (`rca:flaky` / `rca:test-bug` / `rca:env-data-issue`).

### SLA Escalation

| Business Day | Status | Required Action |
| :---: | :--- | :--- |
| **Day 0** | Quarantined | Ticket opened, `@flaky` PR merged, owner confirmed. |
| **Day 3** | Reminder | Automated/QA Lead ping in team channel requesting root-cause update. |
| **Day 5** | Due | Fix PR ready or deletion decision documented. |
| **Day 6+** | **SLA Breach** | Escalated to Engineering Manager & QA Lead. Quarantined P0/P1 tests become **release-readiness warnings**; stale P2/P3 tests are **auto-deleted** or moved back to engineering sprint top priority. |

---

## 5. Common Root Causes & Engineering Bans

| Banned Practice | Why It Causes Flakes | Approved Replacement in `company-qa-framework` |
| :--- | :--- | :--- |
| `time.sleep(N)` / `page.wait_for_timeout(N)` | Too short under CI load; wastes time when fast | `BasePage.expect_visible()`, `BasePage.expect_text()`, `BasePage.wait_for_api_response()` (`core/ui/base_page.py`), explicit polling with deadline for async APIs |
| Shared mutable users / fixed emails / hardcoded IDs | Parallel CI workers overwrite or delete each other's state | `unique_run_tag()` and per-test synthetic fixtures (`core/fakers.py`) |
| Unseeded `random` / `Faker()` / system clock assumptions | Non-reproducible inputs, midnight/DST rollover failures | `TestDataFactory(seed=...)`, explicit UTC timestamps (`datetime.now(UTC)`), frozen clocks |
| Brittle CSS/XPath selectors (`div > span:nth-child(4)`) | Breaks on minor layout/style tweaks | Semantic accessible locators: `get_by_role`, `get_by_label`, `get_by_test_id` |
| Test execution order coupling (`test_02` relies on `test_01`) | Breaks under `-n auto`, filtering, or rerun | Independent API-first setup & isolated assertions per test |
| Live third-party / production API dependencies | Rate limits, network blips, external outages | Mock/stub external boundaries (WireMock/MSW/respx) in PR/Merge; test real sandbox only in dedicated nightly contract job |
| Floating-point currency assertions (`0.1 + 0.2 == 0.3`) | Binary float rounding drift | `round_money()` with `Decimal` and `ROUND_HALF_UP` (`core/fakers.py`) |
| Silent `try/except pass` or blanket retry loops | Hides genuine product bugs and masks regressions | Fail fast with actionable diagnostic diff & Allure/trace artifacts |
