# Python suite onboarding

For teams that want our ready-made Python helpers for API, browser and data-driven tests. New to the framework? Read [START_HERE](../START_HERE.md) first.

> **Create the suite in your app's own repository, not here.** This public repository never holds real applications.
> Run `python scripts/new_app.py --name orders --dest /path/to/your-app/qa` and use the paths below inside that folder.

---

## 1. Choose a Clean App Slug

- Use lowercase `snake_case` matching the service name (e.g., `orders`, `billing`, `identity_portal`).
- Uppercase prefix for environment variables: `<APP_UPPER>` (e.g., `ORDERS`, `BILLING`, `IDENTITY_PORTAL`).

---

## 2. Create the suite

From this framework's folder:

```bash
python scripts/new_app.py --name orders --dest /path/to/your-app/qa
```

It also adds a `pytest.ini` and `conftest.py` if you have none. You get:

```text
qa/orders/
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
3. Keep dev, stage and production credentials in your Git host's protected secrets, or a vault — see [`ENVIRONMENTS_AND_SECRETS.md`](../architecture/ENVIRONMENTS_AND_SECRETS.md).

---

## 4. Name an owner

Add the team to the ownership file in **your** repository (`CODEOWNERS` on GitHub and GitLab) for `/qa/`. New pytest markers go in your `qa/pytest.ini`.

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
- **1 CSV DDT matrix** (`@pytest.mark.ddt`): boundary, equivalence, empty/whitespace, Unicode, and injection cases under `qa/orders/data/`.
- **1 API-first E2E journey** (`@pytest.mark.e2e`): seed preconditions via `client.py`, verify critical UI flow via Page Objects.
- **Manual Bruno collection:** Populate `api_collections/orders/` with `01_health.bru`, `02_login.bru`, and `environments/local.bru`.

---

## 7. Run it

In your app's `qa/` folder. `QA_HOME` is where you cloned this framework.

```bash
export PYTHONPATH="$QA_HOME"
pytest -m ddt                       # needs no running app
pytest -m "api and not flaky"       # needs ORDERS_API__URL
```

Before you open the pull request:

- [ ] No fixed URLs, tokens or passwords in the tests
- [ ] The most important journey has a `[P0]` test
- [ ] [Code review standards](./CODE_REVIEW_STANDARDS.md) checked
