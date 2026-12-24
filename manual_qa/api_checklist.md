# API checklist

For probing an API by hand with Bruno, curl or similar, before or beside the automated tests. Templates: [REST](../api_collections/_template/), [GraphQL](../api_collections/_template_graphql/README.md). Access control and injection are in the [security checklist](security_checklist.md); load is in the [performance plan](performance_test_plan.md).

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. Each endpoint

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1.1 | Valid request | Documented 2xx code; body matches the schema; data is really saved | Response and a follow-up GET | `[ ]` |
| 1.2 | Leave out each required field in turn | 400 or 422; the message names the field | One response per field | `[ ]` |
| 1.3 | Wrong type: text for a number, `null`, empty string, empty list | 400 or 422, never 500 | Responses | `[ ]` |
| 1.4 | Limits: just below, on and just above | Matches the spec exactly | Table of value and code | `[ ]` |
| 1.5 | Broken JSON; wrong `Content-Type` | 400; 415 if the API checks the type | Responses | `[ ]` |
| 1.6 | Extra unknown field | Ignored or refused, as documented; never saved | Follow-up GET | `[ ]` |
| 1.7 | ID that does not exist; ID in the wrong format | 404; 400, 404 or 422 as documented | Responses | `[ ]` |
| 1.8 | Unsupported method, such as DELETE on a read-only route | 405, or 404 if documented | Response | `[ ]` |

## 2. Behaviour over several calls

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 2.1 | Send the same create request twice with one idempotency key | One record; the second answer matches the first | Record count | `[ ]` |
| 2.2 | Send PUT or DELETE twice | Same final state, no 500 | Both responses | `[ ]` |
| 2.3 | Two clients update the same record at the same time | One wins and the other gets a clear conflict, or the documented rule applies. No silent loss | Both responses, final record | `[ ]` |
| 2.4 | Break a request that writes to several tables (for example with an invalid last line) | Nothing is saved | Record count before and after | `[ ]` |
| 2.5 | Call steps in the wrong order, such as ship before pay | Refused; status unchanged | Response, follow-up GET | `[ ]` |

## 3. Lists

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 3.1 | First, last and beyond-last page | Right items; an empty list after the end, not an error | Responses | `[ ]` |
| 3.2 | Page size 0, −1 and very large | Refused or limited to the maximum | Responses | `[ ]` |
| 3.3 | Add a record while paging through | No item missing or repeated, or the limit is documented | List of IDs | `[ ]` |
| 3.4 | Sort by a field with equal values, twice | Same order both times | Both ID lists | `[ ]` |
| 3.5 | Combine filters; use a filter with no match | Right subset; empty list with 200 | Responses | `[ ]` |

## 4. Contract and errors

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 4.1 | Compare real responses with the published schema | Same fields, types and null rules | Diff or validator output | `[ ]` |
| 4.2 | Run the previous client version against this build | Still works | Client version, result | `[ ]` |
| 4.3 | Collect one error of each kind | One shape for all; no stack trace, SQL or file path | Error bodies | `[ ]` |
| 4.4 | Dates, money, large numbers | UTC with offset; decimals exact; IDs above 2^53 sent as text if browsers read them | Sample body | `[ ]` |
| 4.5 | Find the request in the logs by its correlation ID | Found; no token or personal data in the line | Redacted log line | `[ ]` |

## 5. Only if you use it

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 5.1 | **GraphQL:** a query with an error in one field | HTTP status as documented; `errors` is filled; the client checks `errors`, not only the status | Response | `[ ]` |
| 5.2 | **GraphQL:** a very deep or very wide query | Refused by a depth or cost limit | Response, time | `[ ]` |
| 5.3 | **gRPC:** call with a short deadline | `DEADLINE_EXCEEDED`; server work stops | Client output, server log | `[ ]` |
| 5.4 | **Webhooks:** receiver returns 500, then recovers | Retried with growing pauses; the receiver can ignore repeats by event ID | Delivery log | `[ ]` |
| 5.5 | **Webhooks:** wrong or missing signature | Refused | Response | `[ ]` |
| 5.6 | **Events:** publish the same message twice; publish a broken one | Handled once; the broken one goes to a dead-letter queue and does not block others | Queue view | `[ ]` |
| 5.7 | **Files:** empty, too large, wrong type with a renamed extension | Clear refusal | Responses | `[ ]` |

Repeatable failures become automated `api` or `contract` tests.
