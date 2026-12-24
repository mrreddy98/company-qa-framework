# Test automation

**Mission:** tell a developer within minutes that a change broke something, and be right.

**Who:** developers write and own the tests of their app. SDETs coach them, review, and maintain the recipes.

**Owns:** `static`, `unit`, `component`, `integration`, `api`, `contract`, `e2e`, `visual`.

## Which test goes where

Put each check at the lowest level that can catch the bug. Lower is faster and more stable.

| Question | Category |
| :--- | :--- |
| Is this calculation right? | `unit` |
| Does this form show the error and disable the button? | `component` |
| Does my query work on the real database engine? | `integration` |
| Does the endpoint return the right status, body and side effect? | `api` |
| Can the client still read what the server sends? | `contract` |
| Can a user really log in and buy? | `e2e`, for a few journeys only |
| Did the page change its look by accident? | `visual` |

## What to check

| App | Focus |
| :--- | :--- |
| Web | Components with the network faked at the HTTP edge; 3–10 e2e journeys; locate elements by role and label |
| PWA | As web, plus one e2e test that goes offline and one that applies an update |
| Mobile | Most logic in unit tests without a device; a few journeys on an emulator per pull request |
| API | Each endpoint: success, invalid input, no login, wrong user, not found, repeated request |

Commands for your stack are in `recipes/`. Case selection: [test design techniques](../reference/TEST_DESIGN_TECHNIQUES.md). By-hand API probing: [API checklist](../../manual_qa/api_checklist.md).

## What a senior sees that juniors miss

- **Tests that cannot fail.** Break the code; if the test stays green, delete or fix it.
- **Mocking the thing under test.** A mocked database proves your mock works, not your SQL.
- **Coverage is a floor.** It shows what was never run. It does not show what was checked.
- **Asserting only the status code.** Check the body and the side effect too.
- **Flaky is broken.** Do not add retries until it passes. Follow [flakiness governance](../qa_strategy/FLAKINESS_GOVERNANCE.md).
- **Tests that depend on order.** Run them in random order once; surprises appear.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Acceptance criteria, API schema, stable element labels, seeded data | JUnit XML, coverage file, failure traces and screenshots |

## Exit criteria

- [ ] `qa.py gate` passes with the [rulebook gates](../../rulebook/rulebook.yaml).
- [ ] Every fixed bug has a test that failed before the fix.
- [ ] Each P0 journey has at least one `[P0]` test.

## Handoffs

- From [functional](functional.md): repeatable bugs to automate.
- From [data](data.md): seeded, synthetic data.
- To [release](release.md): the gate result for the exact commit being shipped.
