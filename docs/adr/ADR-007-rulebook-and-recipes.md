# ADR-007: One Rulebook, One Recipe per Stack

- **Status:** Accepted
- **Date:** 2026-12-25
- **Decision Makers:** `@company/platform-arch`, `@company/sdet-core`, `@company/qa-leads`
- **Partly supersedes:** [ADR-001](ADR-001-standalone-qa-monorepo.md) (where an app's tests live), [ADR-002](ADR-002-unified-python-test-stack.md) (one language for all tests)

## Context

ADR-002 chose Python for every test. That works for tests that see an app from the outside, but a Python test cannot check a Java class or a Swift function, and it cannot measure their coverage. Our teams use many languages, versions, libraries and Git hosts, and most developers are new to testing. We need one standard that all of them can follow without giving up their tools.

## Decision

1. **The rules are shared, the tools are free.** [`rulebook.yaml`](../../rulebook/rulebook.yaml) says *what* each type of app must test and holds the gate values. A folder in `recipes/` says *how* for one stack. Teams choose language, version, libraries and Git host.
2. **JUnit XML is the common report**, with lcov, Cobertura or JaCoCo for coverage. Nearly every test runner can write it, so one script, `scripts/qa.py`, judges every language on every CI host. `[P0]` and `[P1]` stand in the test name, because a name is the only field that every tool keeps.
3. **Two kinds of tests.** Unit and component tests use the app's own language. Tests from the outside use Python for APIs, TypeScript for browsers and Maestro for phones, so they stay the same when the app is rewritten.
4. **Tests live with the app.** An app's tests are in its own repository and use this framework from there, at a pinned commit. This repository holds rules, tools, recipes and small invented examples; `apps/` holds only the blank template. Developers own the tests of their app; SDETs support them.
5. **An app may change any tool, never a gate.** It does so in `qa.yaml`. To skip a required category it needs a waiver with a reason, an approver and an end date. A waiver is shown in the report, and an expired one counts as a gap.
6. **The framework is our own.** Nothing is copied from other QA frameworks, starter kits or templates, and we do not depend on them. Test runners, assertion libraries, browser drivers and scanners are building blocks: we prefer what a language ships with, and each one can be replaced.
7. **The same tests run in local, dev, stage and production.** Only the address changes. [`environments.yaml`](../../rulebook/environments.yaml) says what may run where; production is read-only.

## How this changes the earlier ADRs

| Earlier rule | Now |
| :--- | :--- |
| ADR-001: each app has a folder in `apps/` here | The folder is `qa/` in the app's own repository |
| ADR-002: Python is the only test language | Python is the language of `core/`, of API tests and of the gate |
| ADR-002: Playwright with Python for browsers | TypeScript is the default for browsers; Python stays allowed |

The rest of both ADRs still applies.

## Alternatives rejected

| Alternative | Why not |
| :--- | :--- |
| Python only, as before | No unit tests or coverage for other languages; developers avoid tests outside their language |
| A separate standard per language | Release decisions would mean something different in each team |
| Our own report format | Every language would need a plug-in that we maintain |
| One fixed tool per language | Breaks existing projects and is out of date quickly |
| A commercial test platform | Ties every team to one supplier for something JUnit XML already solves |

## Consequences

**Good:** one release rule for every app; a new stack needs one folder and no change to the core; people who change teams find the same structure.

**Costs:**
- Every recipe needs upkeep. `verified` and `versions.tested` show honestly what was really run; everything else needs a trial run first.
- JUnit XML is loosely defined, so the reader in `core/polyglot/` must handle small differences between tools.
- Some languages do not allow `[P0]` in a function name. Their recipes put it in a display name, a parameter or a prefix.
- Changing tools is easy, so reviews must check `qa.yaml` and waivers as carefully as code.

## Add a stack

Copy [`recipes/custom/`](../../recipes/custom/README.md) and follow its last section. The rules are in the [contract](../../rulebook/CONTRACT.md). To compare languages side by side, every example calculates the same order total: whole cents, limits on price and quantity, and 10% off from 10,000 cents, rounded half up.
