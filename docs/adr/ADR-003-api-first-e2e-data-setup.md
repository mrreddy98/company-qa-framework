# ADR-003: API-First E2E Test Data Setup

- **Status:** Accepted
- **Date:** 2026-12-24
- **Decision Makers:** `@company/sdet-core`, `@company/qa-leads`

## Context

Traditional UI E2E tests often perform *every* precondition through the browser: open login page, type credentials, navigate to Admin, create a user, create a catalog item, save, navigate to checkout, and *finally* assert the feature under test. This causes:
- 5–10× slower test execution.
- Cascading flakiness where a minor CSS change on the Login screen breaks 80 unrelated feature tests.
- Poor failure localization (did Checkout break, or did User Creation time out?).

## Decision

All Playwright E2E specs in an app's `tests/e2e/` folder **MUST use API-first data setup and teardown** whenever an API endpoint exists:

1. **Preconditions via `client.py`:** Create users, seed records, obtain auth tokens, and prepare test state via the typed `BaseClient` subclass over HTTP.
2. **UI Strictly for the Behavior Under Test:** Reserve Playwright browser actions exclusively for the user journey being validated (e.g., testing login itself lives in one dedicated `test_login.py`; all other specs authenticate via API/storage state).
3. **Deterministic Unique Data:** Generate isolated entity identifiers using `core/fakers.py` so parallel `pytest-xdist` workers never collide.
4. **Best-Effort Teardown:** Clean up synthetic records via API in fixture teardown (or isolate inside ephemeral per-test entities).
5. **No Blind Sleeps:** Synchronize UI transitions with Playwright auto-waiting assertions (`expect(...)`) and `BasePage.wait_for_api_response()` — never `time.sleep()`.

## Consequences

### Positive
- **Dramatically faster suites:** Setup moves from 8–15 seconds of browser rendering to 50–150 ms of HTTP calls.
- **Pinpoint failure isolation:** If the Login UI breaks, only login tests fail — checkout and reporting tests still produce accurate signal.
- **Parallel-safe execution:** API-seeded unique records eliminate shared-database race conditions.

### Negative / Trade-offs
- Requires the target application to expose programmatic APIs for test-state creation (or dedicated QA-only seed endpoints disabled in production).
- Slightly more initial fixture wiring when onboarding a legacy UI-only app (documented exception permitted only when no API exists).

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **Pure UI-only setup (record-and-playback style)** | Slow, brittle, hides real root causes, unsustainable beyond ~30 specs. |
| **Direct database SQL seeding from QA repo** | Violates zero-coupling principle (ADR-001), bypasses API validation/business logic, and leaks schema credentials into test runners. |
| **Static pre-seeded shared staging database** | Causes order-dependent tests, breaks `pytest-xdist` parallelism, and decays silently over time. |
