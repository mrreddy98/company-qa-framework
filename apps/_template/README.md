# Onboarding a New Company Application

Copy this entire `_template/` folder to `apps/<your_app_name>/` and replace placeholders:

1. **Config:** Add `<APP>_API__URL`, `<APP>_WEB__URL`, and credentials to `.env.example` (and GitHub Secrets for CI).
2. **Routes:** Define every API endpoint in `routes.py` using `APIRoutes(str, Enum)` — zero raw URL strings in tests.
3. **Schemas:** Define Pydantic v2 request/response contracts in `schemas.py` using `Decimal` for money.
4. **Client:** Extend `BaseClient` in `client.py` with typed methods + `@allure.step` descriptions.
5. **Assertions:** Add domain-specific assertions in `assertions.py` checking status, business rules, schema, and side effects.
6. **Page Objects:** Build semantic Playwright Page Objects in `pages/` extending `BasePage` (no blind sleeps, prefer `get_by_role`/`get_by_label`/`get_by_test_id`).
7. **Tests:**
   - `tests/api/` — Fast HTTP integration, contract, RBAC & concurrency tests (`@pytest.mark.api`).
   - `tests/ddt/` — Inline `@pytest.mark.parametrize` + external CSV/XLSX data-driven tests (`@pytest.mark.ddt`).
   - `tests/e2e/` — Thin user-journey UI specs using API-first data setup (`@pytest.mark.e2e`).
8. **Register marker:** Add `<your_app_name>` marker to `pytest.ini` and update `testpaths`.
9. **API Collection:** Copy `api_collections/_template/` to `api_collections/<your_app_name>/` for manual Bruno checks.
