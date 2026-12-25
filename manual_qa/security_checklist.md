# Security checklist

The manual half of the `security` category. Run the [automated scans](../non_functional/security/README.md) first; this covers what scanners miss.

**Only test systems you have written permission to test.** Use test accounts and harmless input. Do not run this on production.

Based on [OWASP Top 10:2025](https://owasp.org/Top10/2025/), [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) and [OWASP MASVS](https://mas.owasp.org/MASVS/) v2.1.0 (editions checked December 2026).

**You need:** two normal users (A and B), one admin, two tenants if you have tenants, and a proxy tool to edit requests.

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. Access control: start here

| # | Check | Expected result | Evidence | Ref | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1.1 | As A, create a record. As B, read, change and delete it by ID | 403 or 404 each time; record unchanged | Three requests and responses | A01, API1 | `[ ]` |
| 1.2 | As B, reach A's data through lists, search, export, files and reports | Nothing of A's appears | Responses | A01, API1 | `[ ]` |
| 1.3 | As a normal user, call each admin endpoint directly | 403 | List of endpoints and codes | A01, API5 | `[ ]` |
| 1.4 | Add fields the form does not send: `role`, `price`, `owner_id` | Ignored or refused; not saved | Follow-up GET | API3 | `[ ]` |
| 1.5 | Look at raw responses, not the screen | No extra fields such as password hashes or other people's emails | Response body | API3 | `[ ]` |
| 1.6 | Repeat 1.1 between two tenants | No access | Responses | A01 | `[ ]` |
| 1.7 | Give the server a URL to fetch (webhook, image import) that points to localhost or an internal address | Refused | Response | A01, API7 | `[ ]` |

In the 2025 list, server-side request forgery is part of A01.

## 2. Login and sessions

| # | Check | Expected result | Evidence | Ref | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 2.1 | Log out, then replay the old token or cookie | 401 | Response | A07, API2 | `[ ]` |
| 2.2 | Change the password, then use another open session | Session ended, or the documented rule applies | Response | A07 | `[ ]` |
| 2.3 | Enter a wrong password many times on a test account | Slowed or limited; the real user is not locked out forever | Responses, times | A07, API2 | `[ ]` |
| 2.4 | Log in and reset the password with a known and an unknown email | Same message, similar time | Both responses | A07 | `[ ]` |
| 2.5 | Use a reset link twice, and after it expires | Refused | Responses | A07 | `[ ]` |
| 2.6 | Edit the token: change the user, remove the signature, use an expired one | 401 | Responses | A07, API2 | `[ ]` |
| 2.7 | Inspect session cookies | `Secure`, `HttpOnly`, `SameSite`; new session ID after login | Header copy, values hidden | A02, A07 | `[ ]` |

## 3. Input and output

| # | Check | Expected result | Evidence | Ref | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 3.1 | Put `'` and `' OR '1'='1` in search, filters and sort | Treated as text; no error, no extra rows | Responses | A05 | `[ ]` |
| 3.2 | Save `<img src=x onerror=alert(1)>` in every text field; open it everywhere, including admin pages, emails and PDFs | Shown as text; nothing runs | Screenshots | A05 | `[ ]` |
| 3.3 | Upload a file with the wrong content, a path in its name, or a large size | Refused, or stored under a new name and never executed | Response | A05, A06 | `[ ]` |
| 3.4 | From another site, submit a form that changes data while logged in | Refused | Response | A01 | `[ ]` |
| 3.5 | Export a cell that starts with `=` to CSV and open it | Shown as text | Screenshot | A05 | `[ ]` |

## 4. Business logic and limits

| # | Check | Expected result | Evidence | Ref | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 4.1 | Skip a step: open the confirmation URL without paying | Refused | Response | A06 | `[ ]` |
| 4.2 | Use a one-time coupon in two requests at the same moment | Counted once | Both responses, record | A06, API6 | `[ ]` |
| 4.3 | Negative quantity, price changed in the request | Refused; the server uses its own price | Response | A06 | `[ ]` |
| 4.4 | Send many calls to costly endpoints: SMS, email, export, AI | Limited, with 429 | Count and responses | API4, API6 | `[ ]` |
| 4.5 | Make the permission or payment service fail | Access and payment are refused, not granted | Response, log | A10 | `[ ]` |

## 5. Setup, data and supply chain

| # | Check | Expected result | Evidence | Ref | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 5.1 | Trigger an error | No stack trace, version or path | Response | A02, A10 | `[ ]` |
| 5.2 | Look for debug pages, default logins, open storage, API docs meant to be private | None reachable | URL list | A02, API8 | `[ ]` |
| 5.3 | Check headers and cross-origin rules | HTTPS only; CSP and HSTS set; only known origins allowed with credentials | Header copy | A02, API8 | `[ ]` |
| 5.4 | List every running API version and test host | All known, owned and patched; old ones switched off | Inventory | API9 | `[ ]` |
| 5.5 | Return bad data from a third-party API stub: huge, wrong type, redirect | Checked like user input; clear failure | Log | API10 | `[ ]` |
| 5.6 | Review dependency scan, lock file, and who can change the build | No open critical or high; builds use pinned versions | Report link | A03, A08 | `[ ]` |
| 5.7 | Check stored passwords and sensitive data | Passwords use a slow salted hash; sensitive data encrypted in transit and at rest | Config or design note | A04 | `[ ]` |
| 5.8 | Do 1.1 and 2.3 again and look at the logs | Recorded, with an alert for repeats; no secret in the log | Redacted log, alert | A09 | `[ ]` |

## 6. Mobile apps

| # | Check | Expected result | Evidence | MASVS group | Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 6.1 | Look at app files, preferences, database, logs and backups after login | No token or personal data in plain text | File list | STORAGE | `[ ]` |
| 6.2 | Look for keys in the unpacked app | No secret or home-made encryption | Search output | CRYPTO, STORAGE | `[ ]` |
| 6.3 | Turn off biometrics, or cancel the prompt | Protected data stays locked; the server still checks the login | Video | AUTH | `[ ]` |
| 6.4 | Send traffic through a proxy with an untrusted certificate | Connection refused; no plain HTTP | Proxy log | NETWORK | `[ ]` |
| 6.5 | Open deep links with another user's ID, a script, or an unknown host | Input checked; login still needed | Video | PLATFORM | `[ ]` |
| 6.6 | Open the app switcher on a sensitive screen | Content hidden | Screenshot | PLATFORM | `[ ]` |
| 6.7 | Install an old version | Update asked for or forced, as designed | Screenshot | CODE | `[ ]` |
| 6.8 | High-risk apps only: run on a rooted device or a modified build | Reaction matches your threat model | Video | RESILIENCE | `[ ]` |
| 6.9 | Compare data sent with the privacy label and consent. Refuse consent | Only declared data; tracking stops; user can delete their data | Traffic log | PRIVACY | `[ ]` |

OWASP retired its own MAS checklists in 2026. For detailed steps, use the [MASTG](https://mas.owasp.org/MASTG/).

## 7. Tier 1 extra checks

For apps that handle money, health or personal data, or whose outage stops the business.

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 7.1 | Draw how data moves and list who could attack each step | Every serious threat has a fix and an owner | Threat model | `[ ]` |
| 7.2 | List every key and certificate with owner and expiry; replace one in staging | App keeps working | List, log | `[ ]` |
| 7.3 | Do a risky admin action, then read the audit log | Who, what and when are recorded; an admin cannot edit it | Log extract | `[ ]` |
| 7.4 | Send the same payment or approval twice at the same moment | Done once | Response log | `[ ]` |
| 7.5 | Remove a user's access while they are logged in | Next request is refused | Response log | `[ ]` |
| 7.6 | Have someone outside the team try to break in before the first release | No open critical or high finding | Report | `[ ]` |

LLM features need extra checks: [OWASP LLM Top 10 table](../docs/reference/DATA_ML_LLM_TESTING.md#security-owasp-top-10-for-llm-applications-2026).

**Found something?** Do not open a public issue. Follow [SECURITY.md](../SECURITY.md).
