# Master Test Strategy

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-001` |
| **Version** | `2.0.0` |
| **Applies to** | Every company application, in any language |
| **Review** | Every quarter, or when the rulebook changes |
| **Owner** | QA lead |

This page explains the thinking. The rules themselves live in two files, and those files win if this page disagrees:

- [`rulebook.yaml`](../../rulebook/rulebook.yaml): what each type of app must test, and the gate values.
- [`environments.yaml`](../../rulebook/environments.yaml): what may run where.

New here? Read [Start here](../START_HERE.md) first.

---

## 1. Principles

1. **The team that writes the code tests it.** Developers own the tests of their app, in the app's own repository. QA and SDETs coach, review and explore.
2. **Test early.** Agree on edge cases and limits before coding. A question is cheaper than a fix.
3. **Fast and repeatable.** Same code, same result. No shared test data, no fixed waits.
4. **Risk decides.** Automate what is repeated or dangerous. Let people judge what is new, visual or confusing.
5. **Evidence, not opinions.** A release decision points to reports.
6. **Free choice of tools, fixed gates.** See [ADR-007](../adr/ADR-007-rulebook-and-recipes.md).

---

## 2. Shape of the test suite

Put each check at the lowest level that can catch the bug.

```mermaid
flowchart TB
    E2E["Few: end-to-end journeys, exploratory, UAT"]
    API["Some: integration, API and contract tests"]
    UNIT["Many: unit and component tests"]
    E2E --> API --> UNIT
```

As a guide, aim for about 65% unit and component, 25% integration, API and contract, and 10% end-to-end. This is a shape, not a gate. If most of your tests click through a screen, move rules and field checks down a level. Set up test data through the API, not through the screen.

Which test goes where: [automation department](../departments/automation.md#which-test-goes-where).

---

## 3. From idea to production

| Step | What the team does | Result |
| :--- | :--- | :--- |
| Refine | Product, developer and QA agree on acceptance criteria, limits and error cases | Testable ticket with a risk level |
| Plan | For medium and high risk, open a [feature test plan](../../.github/ISSUE_TEMPLATE/feature_test_plan.md). Agree on the API contract | Test ideas before code |
| Build | Developer writes code and tests together, on `local` | `pr` stage passes locally |
| Pull request | CI runs the `pr` stage and the gate; a colleague reviews | Merge or fix |
| Merge | CI runs the `merge` stage on `dev` | Working main branch |
| Nightly | Slow tests run on `staging`: load, visual, compatibility, recovery | Bugs known by morning |
| Release | Exploratory, manual checklists and UAT on `staging` | [Go or no-go](RELEASE_READINESS_AND_KPIS.md) |
| Production | Read-only smoke test after each deploy; someone watches | Keep or roll back |

Each bug that reaches production ends with one question: which category should have caught it?

---

## 4. What we test

The rulebook has 18 categories. The [department table](../departments/README.md#every-category-its-owner-and-its-checklist) shows the owner and checklist of each one. Your own list comes from `python scripts/qa.py plan /path/to/app`.

How to choose test cases (limits, rule tables, states, pairs): [test design techniques](../reference/TEST_DESIGN_TECHNIQUES.md). Manual or automated: [decision guide](../reference/MANUAL_VS_AUTOMATION.md).

These cut across categories and are easy to forget:

| Topic | Check at least |
| :--- | :--- |
| Same action twice | Double click, retry after a timeout, two users at once |
| Money | Exact decimals, rounding rule, currency |
| Time | Stored in UTC, midnight, clock change |
| Text | Accents, emoji, right-to-left, very long values |
| Permissions | Other user, other tenant, lower role |
| Failure | Dependency slow, down, or answering nonsense |

---

## 5. Roles & RACI Matrix

**R** does the work, **A** answers for the result (one per row), **C** is asked, **I** is told.

| Activity | Dev | QA | SDET | Architect | DevOps / SRE | Product |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Acceptance criteria and risk level | C | C | I | C | I | **A / R** |
| Feature test plan | **R** | C | C | I | I | **A** |
| App tests: unit, component, integration, API, contract, e2e | **A / R** | C | C | I | I | I |
| Exploratory and manual checklists | C | **A / R** | I | I | I | C |
| This framework: rules, recipes, scripts, `core/` | C | C | **R** | **A** | C | I |
| CI pipeline and environments of the app | **R** | I | C | C | **A** | I |
| Load and recovery tests | **R** | C | C | C | **A** | I |
| Fixing security findings | **A / R** | C | C | C | C | I |
| Bug severity and priority | C | **R** | I | C | I | **A** |
| Fixing or deleting unstable tests | **A / R** | C | C | I | I | I |
| UAT and business sign-off | I | C | I | I | I | **A / R** |
| Release decision | C | **R** | I | C | C | **A** |

Small team? One person can hold several roles: [several hats](../departments/README.md#one-person-several-hats).

---

## 6. Related standards

| Topic | Page |
| :--- | :--- |
| Bugs: life cycle, priority, deadlines | [Defect lifecycle](DEFECT_LIFECYCLE_AND_SLA.md) |
| Unstable tests | [Flakiness governance](FLAKINESS_GOVERNANCE.md) |
| Test data and privacy | [Test data policy](TEST_DATA_MANAGEMENT_POLICY.md) |
| Gates, go/no-go, KPIs | [Release readiness](RELEASE_READINESS_AND_KPIS.md) |
| Bringing in many apps | [Enterprise rollout](../reference/ENTERPRISE_ROLLOUT.md) |
