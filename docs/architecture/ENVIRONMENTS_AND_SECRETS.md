# Environments and Secrets

> **Golden rule:** no real secret ever enters Git, a ticket, a test data file, a report or a log.

---

## 1. Environments

There are four: `local`, `dev`, `staging` and `prod`. The rules (what may run, who, which data) are in [`environments.yaml`](../../rulebook/environments.yaml). `stage` is accepted as another name for `staging`. Teams with an extra pre-production step can use `preprod`; it follows the staging rules.

The tests are the same everywhere. Only `QA_ENV` and the addresses change:

```bash
python "$QA_HOME/scripts/qa.py" run . --env staging --stage nightly
```

An unknown name is refused, so a typo cannot reach production by accident.

### Production is read-only

- Only commands that you wrote for `prod` in `qa.yaml` run there, and only tests marked safe for production.
- Our Python HTTP client and Playwright setup block write requests when `QA_ENV=prod`. **Other tools have no such lock.** The label on a test does not stop it from writing.
- So always use a test account that has read-only rights on the server. That is the real protection.

### Certificates

Checks may be relaxed for self-signed certificates on `local` only. Everywhere else, never switch them off (`verify=False` and similar).

---

## 2. Settings

Read addresses and accounts from environment variables, in any language. Our Python helpers use this pattern (see [`core/config.py`](../../core/config.py)):

```dotenv
# <APP>_<PART>__<FIELD>
ORDERS_API__URL=http://127.0.0.1:8001
ORDERS_API__TIMEOUT=15.0
ORDERS_USER_EMAIL=qa-orders-user@example.invalid
ORDERS_USER_PASSWORD=change-me-in-local-env
```

Commit only an `.env.example` with placeholders. Keep `.env` in `.gitignore`.

---

## 3. Where secrets live

| Order | Where | Use for |
| :---: | :--- | :--- |
| 1 | Short-lived credentials: CI signs in to a vault or cloud with OIDC | Staging and production |
| 2 | The secret store of your CI host, limited to one environment | When option 1 is not available |
| 3 | Local `.env`, not committed | Your own machine; never production values |
| – | Code, tickets, chat, spreadsheets, CI files | **Never** |

Every environment has different credentials.

---

## 4. Test accounts

Use one account per role, never one shared administrator.

| Account | Rights | Needed to test |
| :--- | :--- | :--- |
| None | Public pages | Protected routes answer 401 |
| User A and user B | Own data only | A cannot see B's data |
| Editor | Extra actions | Limits between roles |
| Test admin | Set up and clean the test tenant | Preparing data |
| Production check | **Read-only** | Smoke test after a deploy |

---

## 5. Logs and artifacts

- Our Python logger (`core/logger.py`) hides tokens, passwords and API keys, and the HTTP log holds no headers or bodies. In other languages, check this yourself: log in once and search the log for the token.
- Browser traces, videos and screenshots can contain personal data and cookies. Keep them private and for a short time: [retention](OBSERVABILITY_AND_METRICS.md#4-evidence-from-failed-ui-tests).

---

## 6. Changing secrets

| Secret | Replace |
| :--- | :--- |
| Short-lived credentials | Every run, automatically |
| Read-only production check | Every 60 days |
| Staging accounts, reporting and chat tokens | Every 90 days |
| Any secret that may have leaked | **At once** |

### After a leak

1. **Revoke and replace it first.** Deleting the line does not help; Git keeps the history.
2. Tell the security owner.
3. Look in the access logs for use by others.
4. Remove it from the branch; clean the history if security asks for it.
5. Make sure the secret scanner would catch it next time.

Leaked personal data as well? Follow the [test data policy](../qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md#6-policy-violation-handling).
