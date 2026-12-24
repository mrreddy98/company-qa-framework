# ADR-006: Flaky Test Quarantine & 5-Business-Day SLA

- **Status:** Accepted
- **Date:** 2026-12-24
- **Decision Makers:** `@company/qa-leads`, `@company/sdet-core`, `@company/platform-arch`

## Context

When a single intermittent ("flaky") test fails randomly on pull requests, teams respond in one of two destructive ways:
- Engineers blindly hit "Re-run failed jobs" until green — normalizing ignored failures and letting real bugs slip into `main`.
- Teams disable entire test jobs or delete valuable regression checks permanently.

Without a formal quarantine lifecycle, flaky tests accumulate indefinitely and erode trust in the CI quality gate.

## Decision

We adopt an explicit **`@pytest.mark.flaky` quarantine lane governed by a strict 5-business-day SLA**:

1. **Immediate Unblocking (Quarantine):** When a test demonstrates confirmed non-deterministic behavior (fails and passes on the same commit SHA without code changes), an engineer opens a tracked Bug/Tech-Debt issue and tags the test:
   ```python
   @pytest.mark.flaky(reason="ISSUE-1234: intermittent race on async webhook — SLA 2026-12-31")
   def test_webhook_delivery(): ...
   ```
2. **Isolation from Blocking Gates:**
   - PR & Smoke gates execute `-m "not flaky"`, keeping merge feedback trustworthy and fast.
   - `nightly-regression.yml` executes `-m flaky` in a dedicated non-blocking lane (`continue-on-error: true`) so signal is **still collected** every night rather than silenced.
3. **Mandatory 5-Business-Day SLA:** Every quarantined test must reach one of three outcomes within **5 business days**:
   - **Fixed** (root cause eliminated — race condition, wait, test-data isolation, or product bug) and `@pytest.mark.flaky` removed.
   - **Demoted / Rewritten** (e.g., brittle UI check replaced by deterministic API contract test).
   - **Deleted** (proven redundant or obsolete) with owner approval.
4. **Release Gate Rule:** No P0/P1 critical-path test may remain quarantined through a production release without an explicit, documented Go/No-Go waiver from `@company/qa-leads`.
5. **No Blanket Retries:** We do **not** configure global auto-retries (`--reruns 3`) on blocking PR gates, because retries mask real intermittent production bugs and inflate CI runtime.

## Consequences

### Positive
- Preserves > 92% first-pass PR green rate and high engineer trust in CI failures.
- Keeps flaky tests visible and actively measured every night instead of buried under `@pytest.mark.skip`.
- Forces disciplined root-cause fixes rather than infinite retry loops.

### Negative / Trade-offs
- Requires lightweight weekly triage by `@company/qa-leads` to audit any `@flaky` item approaching day 5.
- Temporarily reduces blocking coverage for the quarantined path until remediated.

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **Global automatic retries (`pytest-rerunfailures --reruns 3`)** | Masks real race conditions and backend instability; triples failure runtime on genuine regressions. |
| **Leave flaky tests blocking on PRs** | Trains engineers to ignore red CI builds and repeatedly smash "re-run". |
| **Unconditional `@pytest.mark.skip` with no deadline** | Tests rot permanently in the codebase and are almost never re-enabled. |
