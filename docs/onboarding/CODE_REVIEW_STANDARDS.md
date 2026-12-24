# Code Review Standards & PR Checklist

Use this checklist when reviewing pull requests across `core/`, `apps/`, DDT CSV matrices, and Playwright Page Objects.

---

## 1. Universal Hygiene (Every PR)

- [ ] **No secrets or real `.env` data:** Zero tokens, passwords, real customer emails, or prod hostnames committed.
- [ ] **No `stock`-specific or internal prod coupling:** Framework remains strictly black-box with zero DB drivers or product source imports.
- [ ] **Lint & format green:** `ruff check .` and `ruff format --check .` pass cleanly with zero `# noqa` shortcuts unless justified.
- [ ] **Strict dependency direction:**
  - `core/` imports nothing from `fixtures/`, `apps/`, `examples/`, or `scripts/`.
  - `apps/<app_a>/` imports nothing from `apps/<app_b>/`.
- [ ] **No `time.sleep()` in tests or Page Objects:** Use Playwright auto-waiting `expect(...)`, `wait_for_api_response()`, or deterministic polling with explicit timeout & error message.
- [ ] **No `verify=False` / disabled TLS** outside `QA_ENV=local` fixture defaults.
- [ ] **Proper pytest markers:** Every new test carries valid registered markers (`smoke`, `regression`, `api`, `e2e`, `ddt`, `security`, `concurrency`, `core`).
- [ ] **Flaky quarantine compliance:** Any newly added `@pytest.mark.flaky` marker includes a tracked issue ID, reason, and 5-business-day SLA date (see [`ADR-006`](../adr/ADR-006-flaky-test-quarantine-sla.md)).

---

## 2. Reviewing `core/` & `fixtures/` Changes (`@company/sdet-core`)

- [ ] **100% app-agnostic:** Changes contain no business logic specific to any single product.
- [ ] **Offline unit test coverage:** New behavior is covered in `tests_self/` using `httpx.MockTransport` or pure unit tests — zero network calls required.
- [ ] **Backward compatibility:** Public signatures in `BaseClient`, `BasePage`, `FrameworkSettings`, and `core/ddt/` remain backward-compatible or include coordinated updates and migration notes.
- [ ] **Secret redaction intact:** Logger changes preserve `SecretRedactingFormatter`; HTTP hooks log metadata only (never headers or bodies).
- [ ] **Optional dependencies preserved:** `core/` does not require `playwright` or `locust` at import time.

---

## 3. Reviewing `apps/<app>/` API Clients, Schemas & Tests

- [ ] **Routes centralized:** All endpoint paths live in `apps/<app>/routes.py` (`APIRoutes(str, Enum)`).
- [ ] **Typed Pydantic v2 schemas:** Monetary values use `Decimal` (not `float`); unexpected status codes and error schemas are validated.
- [ ] **Allure observability:** Client methods carry descriptive `@allure.step(...)` annotations.
- [ ] **No assertion swallowed:** Tests assert HTTP status, response contract, business invariants, and relevant side effects (not merely `assert res.status_code == 200`).
- [ ] **Parallel-safe test data:** Unique Faker/UUID identifiers ensure safe execution under `pytest -n auto`.
- [ ] **Negative & RBAC coverage:** Features with auth/state transitions test unauthenticated (`401`), unauthorized (`403`), invalid input (`400`/`422`), and missing resource (`404`).

---

## 4. Reviewing DDT CSV Matrices (`apps/<app>/data/*.csv` & `examples/data/*.csv`)

- [ ] **CSV committed, NOT `.xlsx`:** Styled Excel workbooks are generated artifacts under `reports/` (see [`ADR-004`](../adr/ADR-004-csv-source-of-truth-xlsx-audit.md)).
- [ ] **UTF-8 encoding, clean headers:** Column names match expected loader schema (no accidental BOM or trailing spaces in headers).
- [ ] **Raw inputs preserved:** Leading/trailing whitespace, Unicode, emoji, boundary numbers, SQLi/XSS payloads are intentional and unaltered.
- [ ] **Pre-declared expected outcomes:** `expected_status`, `expected_total`, `expected_error` reflect PRD/spec rules — **not** blindly copied from failing SUT output.
- [ ] **Traceability filled:** Every row carries a meaningful `test_id`, `req_id`, `category`, `technique` (e.g., BVA, EP, Security, Negative), and `priority` (`P0`–`P3`).
- [ ] **Audit run passes:** `scripts/run_ddt_audit.py` (or the app DDT runner) executes cleanly with readable `diff_notes`.

---

## 5. Reviewing Playwright Page Objects (`apps/<app>/pages/*.py`) & E2E Specs

- [ ] **API-first setup:** Preconditions (users, auth, seed records) are created via `client.py` instead of clicking through unrelated UI forms (see [`ADR-003`](../adr/ADR-003-api-first-e2e-data-setup.md)).
- [ ] **Semantic locators only:** Prefer `get_by_role`, `get_by_label`, `get_by_placeholder`, or `get_by_test_id`. Reject fragile deep CSS (`div > div:nth-child(4) > span`) or absolute XPath.
- [ ] **No assertions inside Page Object constructors or raw click helpers** unless clearly named `expect_*`.
- [ ] **Uses `traced_page` fixture** so failures automatically capture screenshots and Playwright traces into Allure.
- [ ] **Minimal E2E footprint:** E2E tests focus strictly on critical end-to-end user journeys; combinatorial matrix testing belongs in `tests/api/` or `tests/ddt/`.
- [ ] **Clean teardown:** Synthetic records created during the test are cleaned up or uniquely isolated.

---

## 6. Reviewing CI/CD Workflows & Security Configs (`@company/platform-arch`, `@company/security`)

- [ ] **Pinned action versions:** Real release tags (or full SHAs) — zero `@master` or `@main`.
- [ ] **Explicit `permissions:` block:** Least-privilege (`contents: read` by default).
- [ ] **Graceful optional jobs:** Workflows pass cleanly on PRs when external live app URLs or optional secrets are not configured.
- [ ] **No secret echoing:** Never print `${{ secrets.* }}` or dump `env` in CI steps.
