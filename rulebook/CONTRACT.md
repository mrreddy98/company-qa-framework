# Recipe contract

`rulebook.yaml` says **what** to test. Each folder in `recipes/` says **how** for one stack.

```text
recipes/<id>/
├── recipe.yaml   # machine-readable, read by scripts/qa_plan.py
├── README.md     # one-page guide for a developer new to testing
├── ci.yml        # GitHub Actions workflow to copy into the app repo
└── example/      # small working project with real tests
```

`recipe.yaml`:

```yaml
id: react-ts                      # same as the folder name
name: React + TypeScript
languages: [typescript, javascript]
app_types: [web, pwa]             # keys from rulebook.yaml
detect:                           # any match selects the recipe
  files: [vite.config.ts]         # path globs, relative to the app root
  contains: {package.json: ['"react"']}   # file -> any of these strings
priority: 50                      # higher wins when several recipes match
extends: []                       # recipes also applied, e.g. [web-any]
commands:                         # category from rulebook.yaml -> tool and command
  unit: {tool: Vitest, run: npm run test:unit}
reports:
  junit: [reports/junit/*.xml]    # required: every stack reports JUnit XML
  coverage: {format: lcov, path: coverage/lcov.info}   # lcov | cobertura | jacoco
verified: true                    # true ONLY if example/ was really run and passed
```

Rules

1. Every stack writes JUnit XML and one of the three coverage formats.
2. A P0 or P1 test carries `[P0]` or `[P1]` in its name; a quarantined one carries `[flaky]`. This works in every language.
   Quarantined P2 to P4 tests do not count in the pass rate, but each needs an in-date entry in the app's
   `quarantine.json`. P0 and P1 tests can never be quarantined or skipped: either one fails the gate.
3. `verified: false` when the toolchain was not available. Never claim an example ran if it did not.
4. No product names, real URLs, credentials or personal data. This repo is public.
5. Required categories missing from `commands` must be covered by `extends` or by a checklist in `manual_qa/`.

## Versions and free choice of tools

Teams choose their own language version, libraries and Git host. Only the rulebook and its gates are fixed.

`recipe.yaml` also carries:

```yaml
versions: {supported: ["20", "22"], tested: ["22"]}   # tested = really run here, [] if none
alternatives:                       # other tools that satisfy the same category
  unit: [Jest, "node:test"]
```

An app can replace any tool with a `qa.yaml` in its own root. It is optional.

```yaml
app_type: web                       # or a list
recipes: [react-ts]                 # skips detection
commands:
  unit: {tool: Jest, run: npx jest --ci}
reports:
  junit: [out/junit.xml]
  coverage: {format: cobertura, path: out/cobertura.xml}
waivers:                            # skip a category, visibly and for a limited time
  visual: {reason: no UI changes planned, approved_by: qa-lead, expires: 2027-03-31}
```

An app can change tools, never lower a gate. An expired waiver counts as a gap.

CI is a thin wrapper around `scripts/qa_gate.py`, so any Git host works. `recipes/<id>/ci.yml` is for
GitHub Actions; `ci/` holds the equivalents for GitLab, Azure DevOps, Bitbucket and Jenkins.

## Our own framework

- The rulebook, recipes, core engine, scripts, templates and documents are written here. Do not copy code
  or text from other QA frameworks, starter kits or template repositories, and do not depend on them.
- Standard building blocks are fine: language test runners, assertion and browser libraries, scanners.
  Prefer what each language ships with or treats as the default.
- Every third-party building block must be replaceable through `qa.yaml` or a recipe without changing the rulebook.
- Published standards and engineering guidance may inform a decision. Link them; do not reproduce them.

## Local, dev, stage, production

`environments.yaml` says what may run where. The tests stay the same; only `QA_ENV` and the URLs change.
Production is read-only: only tests marked safe for production run there, and writes are blocked.
In stacks without markers, put `[prod-safe]` in the test name. An app sets its commands per environment in `qa.yaml` only if they differ:

```yaml
environments:
  staging: {commands: {e2e: {tool: Playwright, run: npm run test:e2e:stage}}}
```

## No company applications in this repository

- This repository holds shared rules, tools, recipes and small invented examples. Nothing else.
- Do not add a real application's name, code, tests, URLs, screenshots or data, and do not run the examples against one.
- An application's tests live in its own repository, next to its code, and use this framework from there.
- `apps/` holds only the blank template.
