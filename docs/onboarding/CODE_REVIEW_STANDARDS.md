# Code Review Standards

Section 1 is for **tests of any app, in any language**. Sections 2 to 4 are for this repository and for suites that use our Python helpers.

---

## 1. Every pull request with tests

**Do the tests protect anything?**

- [ ] A new rule or bug fix has a test that fails without the change.
- [ ] Tests check the result and the side effect, not only "no error" or status 200.
- [ ] Limits, wrong input and missing rights are covered, not only the happy path.
- [ ] Each check sits at the lowest level that can catch the bug.
- [ ] The most important journeys carry `[P0]` or `[P1]`.

**Will they stay reliable?**

- [ ] No fixed waits. No test needs another test, a fixed order or shared data.
- [ ] Elements are found by role, label or test ID, not by layout.
- [ ] A test labelled `[flaky]` is not P0 or P1, and has an entry in `quarantine.json`: [rules](../qa_strategy/FLAKINESS_GOVERNANCE.md).

**Is it safe?**

- [ ] No secrets, real people, customer data or production addresses.
- [ ] Certificate checks stay on outside `local`.
- [ ] A test marked safe for production only reads.

**Were the rules changed quietly?** Read these files as carefully as code:

- [ ] `qa.yaml`: no required test was removed; each waiver has a reason, an approver and an end date.
- [ ] CI files: the gate still runs and is still required.
- [ ] Expected values were changed because the rule changed, not to make a test pass.

---

## 2. Changes to this framework

- [ ] No application's name, code, data or address: [contract](../../rulebook/CONTRACT.md#no-company-applications-in-this-repository).
- [ ] `core/` imports nothing from `fixtures/`, `apps/`, `examples/` or `scripts/`, and works without `playwright` and `locust`.
- [ ] New behaviour has a test in `tests_self/` that needs no network.
- [ ] Public functions stay compatible, or the [changelog](../../CHANGELOG.md) says what to change.
- [ ] Logs still hide secrets. HTTP logs hold no headers or bodies.
- [ ] A recipe says `verified: true` only if its example really ran.
- [ ] `ruff check .` and `ruff format --check .` pass.

---

## 3. Suites that use our Python helpers

- [ ] Paths are in `routes.py`; no address is written in a test.
- [ ] Money is `Decimal`, never `float`.
- [ ] Preconditions are created through the API client, not through the screen.
- [ ] Page objects hold actions; checks stay in the tests or in methods named `expect_*`.
- [ ] CSV is committed, generated `.xlsx` is not ([ADR-004](../adr/ADR-004-csv-source-of-truth-xlsx-audit.md)). Expected values come from the spec, not from the output.
- [ ] New markers are registered in `pytest.ini`.

---

## 4. Workflows

- [ ] Actions are pinned; a full commit SHA is best.
- [ ] `permissions:` is as small as possible.
- [ ] No step prints secrets. Jobs that run code from forks get none.
