# Flakiness Governance & Quarantine Policy

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-003` |
| **Version** | `2.0.0` |
| **Limit** | `max_flake_rate` in [`rulebook.yaml`](../../rulebook/rulebook.yaml) |
| **Deadline** | Fix or delete within 5 business days |
| **Ticket** | [`flaky_test.md`](../../.github/ISSUE_TEMPLATE/flaky_test.md) |

A flaky test passes and fails on the same code. Treat it as broken: people stop believing red builds, and real bugs slip through. We never hide it with more retries.

---

## 1. Rules

1. **P0 and P1 tests can never be quarantined.** Fix them now, or fix the product. The gate fails if one is marked flaky or skipped.
2. A flaky P2 to P4 test may be quarantined for at most 5 business days.
3. Every quarantined test has an entry with an owner and an end date in the app's `quarantine.json`. Without it, or after the date, the gate fails.
4. The quarantined share of all tests stays within the rulebook limit. One test is always allowed, so small apps are not blocked.
5. Quarantined tests do not count in the pass rate. All others must pass.
6. A test that passes only after a retry is shown as a warning in the gate report. Treat it as flaky.

---

## 2. How to spot one

- It fails, then passes, with no change to code, data or dependencies.
- It passes alone, but fails with others or in another order.
- It passes one at a time, but fails in parallel.
- It changes between pass and fail in the nightly runs.

First ask: **is the product flaky, not the test?** A race condition in the app looks exactly like this. If so, open a bug, not a quarantine.

---

## 3. Quarantine steps

```mermaid
flowchart LR
    D["Flaky test found"] --> P{"P0 or P1?"}
    P -- yes --> X["Fix now"]
    P -- no --> Q["Label it, open a ticket,<br/>add a quarantine.json entry"]
    Q --> F{"Within 5 business days"}
    F -- fixed --> V["Passes 10 times in a row,<br/>remove label and entry"]
    F -- not worth it --> R["Delete it, cover the risk<br/>at a lower level"]
    F -- neither --> E["Gate fails;<br/>engineering manager and QA lead decide"]
```

1. **Open a ticket** with the failing runs and an owner.
2. **Label the test** `[flaky]` in its name. This works in every language. Some recipes, such as [Python](../../recipes/python/README.md), add the label from a marker.
3. **Add an entry** to `quarantine.json` in the app. Copy `test_id` exactly as the gate report prints it:

   ```json
   {
     "entries": [
       {
         "test_id": "<id from the gate report>",
         "owner": "@team-orders",
         "reason": "Toast closes before the check; ticket 123",
         "quarantined_on": "2027-01-11",
         "expires_on": "2027-01-18"
       }
     ]
   }
   ```

4. **Find the cause** with the table below. Keep running the test, so you collect evidence.
5. **Finish:** ten passes in a row, in parallel if it normally runs that way. Then remove the label and the entry, and close the ticket with a [cause label](DEFECT_LIFECYCLE_AND_SLA.md#4-root-cause-taxonomy).

---

## 4. Usual causes

| Banned | Why it fails at random | Do this |
| :--- | :--- | :--- |
| Fixed wait, such as `sleep(2)` | Too short on a busy machine | Wait for the thing itself: text visible, response received, job done |
| Shared user, fixed email or ID | Parallel tests change each other's data | Each test creates its own data with a unique name |
| Random data without a seed | You cannot repeat the failure | Set and print the seed |
| Real clock | Breaks at midnight or at a clock change | Pass the time in, or freeze it. Use UTC |
| Selectors tied to layout | Break with any restyle | Find elements by role, label or test ID |
| Test 2 needs test 1 | Breaks when run alone or in parallel | Each test sets up what it needs |
| Real third-party service | Slow, limited or down | Use a stub; test the real sandbox at night |
| Money in floats | Rounding differs | Use decimals or whole cents |
| Catch and ignore errors | Hides real bugs | Let it fail with a clear message |

Our Python helpers for this are in `core/fakers.py` (unique names, seeded data, rounding) and `core/ui/base_page.py` (waits).
