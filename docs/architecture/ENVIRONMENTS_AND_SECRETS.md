# Environments & Zero-Trust Secret Management

> **Golden Rule:** Zero real secrets, API tokens, passwords, or private keys ever enter Git history, pull request diffs, CSV test matrices, Excel audit workbooks, or CI logs.

---

## 1. Environment Promotion Matrix

| Environment | `QA_ENV` | Purpose | Network / Target | Allowed Suites | Data Strategy | Live Mutations Allowed? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Local** | `local` | Developer & SDET inner loop | `http://127.0.0.1:<port>` or mocked `httpx.MockTransport` | `core`, `example`, `api`, `ddt`, `e2e` | Local seeded DB / synthetic CSV | Yes (disposable) |
| **Dev / Ephemeral PR** | `dev` | Per-PR preview & integration feedback | Internal preview URL (ephemeral) | `smoke`, `api`, `ddt`, selective `e2e` | Auto-seeded via API-first fixtures | Yes (ephemeral) |
| **Staging** | `staging` | Pre-release full functional, security & load verification | Dedicated staging VPC / TLS enabled | Full `regression`, `api`, `e2e`, `ddt`, `security`, `k6`/`Locust`, DAST | Dedicated synthetic tenants; teardown after run | Yes (synthetic only) |
| **Pre-Prod** | `preprod` | Production-parity release gate & dry-run verification | Prod-mirror infrastructure & quotas | `smoke`, `regression` (non-destructive), release gate checks, accessibility | Masked/synthetic canary accounts | Controlled / canary only |
| **Prod-Synthetic** | `prod` | Post-deploy read-only health & synthetic canary monitoring | Public/edge production endpoints | **Read-only** `smoke` checks only (never load, DAST, or destructive writes) | Dedicated read-only synthetic probe identity | **NO** (written CAB approval required for any exception) |

### TLS Verification Policy

- `ignore_https_errors` in `fixtures/playwright.py` is automatically enabled **only** when `settings.qa_env == "local"`.
- In `dev`, `staging`, `preprod`, and `prod`, strict TLS certificate validation is mandatory for both `httpx` and Playwright. Never pass `verify=False` (enforced by Semgrep rule in `non_functional/security/.semgrep.yml`).

---

## 2. Typed Multi-Environment Configuration

Configuration is powered by `pydantic-settings` in [`core/config.py`](../../core/config.py):

- `env_file=".env"` loads local overrides automatically for developer ergonomics.
- `env_nested_delimiter="__"` maps environment variables to nested Pydantic models:
  - `APP_API__URL` → `settings.app_api.url`
  - `APP_API__TIMEOUT` → `settings.app_api.timeout`
  - `APP_WEB__URL` → `settings.app_web.url`
- `extra="ignore"` allows multiple app variable prefixes to coexist safely on shared CI runners.
- `.env` is excluded in `.gitignore`; **only** `.env.example` (containing placeholder values such as `change-me-in-local-env`) is committed.

### Naming Convention for Additional Apps

```dotenv
# Format: <APP_UPPER>_<SUBSYSTEM>__<FIELD>
ORDERS_API__URL=https://orders-api.staging.internal
ORDERS_API__TIMEOUT=15.0
ORDERS_WEB__URL=https://orders.staging.internal
ORDERS_ADMIN_EMAIL=qa-orders-admin@example.invalid
ORDERS_ADMIN_PASSWORD=<injected-from-secret-store>
```

---

## 3. Zero-Trust Secret Management Architecture

```mermaid
flowchart LR
    DEV["Local Developer"] -->|".env (gitignored)"| PY["FrameworkSettings"]
    CI["GitHub Actions Runner"] -->|"OIDC Short-Lived Token"| SM["Vault / Cloud Secret Manager"]
    CI -->|"GitHub Environment Secrets"| PY
    SM -->|"Runtime Env Injection (no disk write)"| PY
    PY --> HC["core/http/BaseClient"]
    HC -->|"SecretRedactingFormatter"| LOG["Redacted CI Logs &amp; Reports"]
    GIT["Git Repository"] -. "Gitleaks + Pre-commit Block" .-x SEC["Plaintext Secrets"]
```

### Secret Storage Hierarchy (Preferred → Fallback)

| Tier | Mechanism | When to Use |
| :--- | :--- | :--- |
| **1. Preferred (Enterprise)** | **GitHub Actions OIDC → HashiCorp Vault / Cloud Secret Manager** | Staging, Pre-Prod, Nightly, and Release Gate pipelines requiring short-lived, auditable credentials and zero static long-lived secrets in GitHub. |
| **2. Standard CI** | **GitHub Environment Secrets** (`staging`, `preprod`, `prod-synthetic`) | Scoped secrets requiring reviewer approval on protected environments. Never store staging/prod credentials as repo-wide unguarded secrets. |
| **3. Local Dev** | **Local `.env` copied from `.env.example`** | Developer workstation pointing only to local/sandbox instances. Never copy production secrets into local `.env`. |
| **4. Prohibited** | Hardcoded literals, PR comments, CSV/XLSX data files, Slack/email | **Strictly forbidden.** Blocked automatically by `.pre-commit-config.yaml` and `.github/workflows/qa-pipeline.yml` secret scanning. |

---

## 4. RBAC Credential Isolation

Every application tested in staging/pre-prod must maintain **least-privilege, role-segregated synthetic accounts** rather than sharing a single super-admin credential:

| Identity Role | Env Variable Suffix | Permitted Operations | Purpose |
| :--- | :--- | :--- | :--- |
| **Unauthenticated** | *(none)* | Public health & login endpoints | Verify `401 Unauthorized` enforcement on protected routes |
| **Standard User** | `*_USER_EMAIL` / `*_USER_PASSWORD` | Own-resource CRUD | Verify normal flows and horizontal IDOR isolation (`User A` cannot read `User B`) |
| **Operator / Editor** | `*_EDITOR_EMAIL` / `*_EDITOR_PASSWORD` | Elevated workflow actions | Verify role-scoped mutations and vertical privilege boundaries |
| **App Admin (QA)** | `*_ADMIN_EMAIL` / `*_ADMIN_PASSWORD` | Test-tenant setup/teardown | API-first E2E data seeding and cleanup strictly inside the dedicated QA tenant |
| **Synthetic Probe** | `*_PROBE_TOKEN` | Read-only health/status GET | Prod-synthetic monitoring only — zero write scope |

**Cross-Environment Rule:** Credentials from `dev`, `staging`, `preprod`, and `prod` MUST be cryptographically distinct. Reusing a password across environments is a Sev-2 security violation.

---

## 5. Log & Artifact Redaction Guarantees

- `core/logger.py` installs `SecretRedactingFormatter` on every logger created via `get_logger()`.
- Redacted patterns include:
  - `Authorization: Bearer <token>` → `Bearer ***REDACTED***`
  - JSON fields matching `password`, `token`, `secret`, `api_key`, `authorization` (case-insensitive) → `***REDACTED***`
- `core/http/event_hooks.py` intentionally logs **only** HTTP method, URL, status code, reason phrase, and elapsed milliseconds — it does **not** dump raw request/response bodies or header maps.
- **Playwright Warning:** Traces (`*.zip`) and screenshots (`*.png`) captured on failure can contain rendered DOM fields or session cookies. Store them only in private CI artifacts with tight retention windows (see [`OBSERVABILITY_AND_METRICS.md`](./OBSERVABILITY_AND_METRICS.md)).

---

## 6. Secret Rotation & Incident Response Policy

| Credential Class | Rotation Cadence | Owner | Automated Enforcement |
| :--- | :--- | :--- | :--- |
| Short-lived OIDC / Vault leases | Every job run (15–60 min TTL) | Platform / Security | Vault lease expiry |
| QA Staging Service Account Passwords | Every **90 days** | App Squad + QA Lead | Calendar/Vault rotation alert |
| API Probe Tokens (Read-Only) | Every **60 days** | Platform SRE | Token expiry monitor |
| Third-Party SaaS Tokens (reporting, notifications) | Every **90 days** | `@company/platform-arch` | GitHub Secrets audit |
| Suspected / Confirmed Leak | **Immediate (< 15 min)** | `@company/security` | Rotate/revoke first, rewrite history only if required, log incident post-mortem |

### Secret Leak Response Playbook

1. **Revoke & Rotate immediately** in the target identity provider / secret store (do not wait for a PR to delete the line — Git history preserves deleted commits).
2. **Audit access logs** for unauthorized usage during the exposure window.
3. **Purge the secret** from the current branch (and coordinate history scrubbing with `@company/security` if pushed to a shared branch).
4. **Add regression protection** (verify `.gitleaks.toml` and `.pre-commit-config.yaml` catch that token pattern).
