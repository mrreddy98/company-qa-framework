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
3. `verified: false` when the toolchain was not available. Never claim an example ran if it did not.
4. No product names, real URLs, credentials or personal data. This repo is public.
5. Required categories missing from `commands` must be covered by `extends` or by a checklist in `manual_qa/`.
