# New Application Onboarding Guide (10 Minutes)

Scale `company-qa-framework` to App #2, #3, ... #N using one standardized layout under `apps/<app_name>/`.

---

## 1. Choose a Clean App Slug

- Use lowercase `snake_case` matching the service name (e.g., `orders`, `billing`, `identity_portal`).
- Uppercase prefix for environment variables: `<APP_UPPER>` (e.g., `ORDERS`, `BILLING`, `IDENTITY_PORTAL`).

---

## 2. Scaffold the App Folder

### Option A — Automated Scaffolding Script (Recommended)

```bash
python scripts/new_app.py --name orders
```

*(If `scripts/new_app.py` supports additional flags in your checkout, run `python scripts/new_app.py --help` first.)*

### Option B — Manual Template Copy

```bash
cp -r apps/_template apps/orders
cp -r api_collections/_template api_collections/orders
```

Verify the resulting structure:

```text
apps/orders/
├── README.md
├── routes.py          # APIRoutes(str, Enum) — zero raw URLs in tests
├── schemas.py         # Pydantic v2 request/response contracts
├── client.py          # Subclass of core.http.BaseClient with @allure.step
├── assertions.py      # Domain-specific assertions (status, schema, rules)
├── pages/             # Playwright Page Objects extending core.ui.BasePage
│   └── login_page.py
├── data/              # UTF-8 CSV test matrices (source of truth)
└── tests/
    ├── api/           # @pytest.mark.api — fast HTTP, RBAC, concurrency tests
    ├── ddt/           # @pytest.mark.ddt — inline + CSV data-driven tests
    └── e2e/           # @pytest.mark.e2e — API-first Playwright journeys
```

---

## 3. Wire Environment Variables & Secrets

1. Add **placeholder** keys to `.env.example` (never real credentials!):
   ```dotenv
   # Orders service
   ORDERS_API__URL=http://127.0.0.1:8001
   ORDERS_API__TIMEOUT=15.0
   ORDERS_WEB__URL=http://127.0.0.1:3001
   ORDERS_ADMIN_EMAIL=qa-orders-admin@example.invalid
   ORDERS_ADMIN_PASSWORD=change-me-in-local-env
   ```
2. Copy matching real values into your local `.env` (gitignored).
3. Request staging/pre-prod credentials in **GitHub Environment Secrets** (or Vault via OIDC) — see [`ENVIRONMENTS_AND_SECRETS.md`](../architecture/ENVIRONMENTS_AND_SECRETS.md).

---

## 4. Register Pytest Marker & Ownership

1. Add the app marker to `pytest.ini` (required because `--strict-markers` is enabled):
   ```ini
   markers =
       ...
       orders: Tests for the Orders service.
   ```
2. Update `testpaths` in `pytest.ini` (or run directly via `pytest apps/orders`).
3. Add the owning squad to [`.github/CODEOWNERS`](../../.github/CODEOWNERS):
   ```text
   /apps/orders/               @company/orders-squad @company/qa-leads
   /api_collections/orders/    @company/orders-squad
   ```

---

## 5. Implement the 5 Core App Files

1. **`routes.py`:** Enumerate every endpoint path using `APIRoutes(str, Enum)`. Zero hardcoded `/api/...` strings inside test files.
2. **`schemas.py`:** Define Pydantic v2 models with strict types. Always use `Decimal` (never `float`) for currency, prices, balances, and tax calculations.
3. **`client.py`:** Extend `core.http.BaseClient`, wrap each endpoint in a typed method annotated with `@allure.step(...)`, and return raw `httpx.Response` objects so negative tests can assert `4xx`/`5xx` payloads cleanly.
4. **`assertions.py`:** Add reusable domain checks combining HTTP status, JSON Schema (`core/assertions/schema.py`), business invariants, and exact field diffs (`core/assertions/base.py`).
5. **`pages/`:** Extend `core.ui.BasePage`. Use semantic accessible locators (`get_by_role`, `get_by_label`, `get_by_test_id`), Playwright auto-waiting `expect(...)`, and `wait_for_api_response()`. Zero `time.sleep()`.

---

## 6. Author Initial High-Value Coverage

Start with a thin vertical slice before expanding:

- **1 Smoke API check** (`@pytest.mark.api`, `@pytest.mark.smoke`): health endpoint + auth boundary (`401` without token).
- **1 RBAC / negative check** (`@pytest.mark.security`): horizontal/vertical access denial (`403`).
- **1 CSV DDT matrix** (`@pytest.mark.ddt`): boundary, equivalence, empty/whitespace, Unicode, and injection cases under `apps/orders/data/`.
- **1 API-first E2E journey** (`@pytest.mark.e2e`): seed preconditions via `client.py`, verify critical UI flow via Page Objects.
- **Manual Bruno collection:** Populate `api_collections/orders/` with `01_health.bru`, `02_login.bru`, and `environments/local.bru`.

---

## 7. Verify & Open PR

```bash
ruff check apps/orders
ruff format --check apps/orders

# Offline core regression check (must remain green)
pytest -m "core or example"

# Run new app suite (when target URL is running)
pytest apps/orders -m "api and not flaky" -n auto --alluredir=allure-results
```

Confirm before opening your PR:
- [ ] Zero imports from other `apps/<other_app>/` folders.
- [ ] Zero hardcoded URLs, tokens, or passwords.
- [ ] All PR checklist items in [`CODE_REVIEW_STANDARDS.md`](./CODE_REVIEW_STANDARDS.md) satisfied.
