# System Architecture

One rulebook for every app, one recipe per stack, one command to run and judge the tests. The reasons are in [ADR-007](../adr/ADR-007-rulebook-and-recipes.md).

---

## 1. The big picture

```mermaid
flowchart LR
    subgraph APP["App repository (any language)"]
        CODE["App code"]
        TESTS["Tests, owned by the developers"]
        CFG["qa.yaml, quarantine.json (optional)"]
        CI["CI file"]
    end
    subgraph QA["This repository, pinned to one commit"]
        RB["rulebook/<br/>what to test, gates, environments"]
        RC["recipes/<br/>how, per stack"]
        CLI["scripts/qa.py<br/>plan, run, gate"]
        PG["core/polyglot/<br/>reads apps and reports"]
        MQ["manual_qa/<br/>checklists"]
    end
    CI --> CLI
    CLI --> PG
    PG --> RB
    PG --> RC
    PG --> CFG
    CLI -- "run" --> TESTS
    TESTS --> CODE
    TESTS -- "JUnit XML + coverage" --> CLI
    CLI -- "pass or fail" --> CI
```

1. `plan` detects the stack, reads the rulebook and lists what the app must test and what is missing.
2. `run` starts the app's own test commands for one environment and stage.
3. `gate` reads the reports and applies the rulebook. It does not care which language wrote them.

---

## 2. What lives where

| In the app's repository | In this repository |
| :--- | :--- |
| Code, tests, test data | Rules, gate values, environments |
| `qa.yaml` with its own tools and waivers | Recipes with small invented examples |
| `quarantine.json` | `qa.py` and the shared Python helpers |
| CI file and addresses; secrets in the secret store | CI templates, manual checklists, guides |

No real application is stored here. `apps/` holds only a blank Python template.

---

## 3. Folders

| Folder | Purpose | Main reviewers |
| :--- | :--- | :--- |
| `rulebook/` | Categories, gates, environments, recipe contract | QA leads, architects |
| `recipes/<id>/` | Tools, commands, CI file and example for one stack | SDETs, architects |
| `ci/` | Pipelines for GitLab, Azure DevOps, Bitbucket, Jenkins | Architects |
| `scripts/` | `qa.py`, `new_app.py` and checks | Architects, SDETs |
| `core/polyglot/` | Detects stacks, reads JUnit and coverage, applies gates | SDETs |
| other `core/`, `fixtures/` | Python helpers for API, browser, data-driven and database tests | SDETs |
| `apps/_template/` | Blank Python suite that `new_app.py` copies into an app | SDETs, QA leads |
| `tests_self/`, `examples/` | Tests of this framework; small samples that need no server | SDETs |
| `manual_qa/`, `docs/` | Checklists and guides | QA leads |
| `non_functional/` | Load scripts, scanner settings | Architects, security |
| `api_collections/` | Blank Bruno collections for REST and GraphQL | QA leads |

The binding list of reviewers is [`CODEOWNERS`](../../.github/CODEOWNERS).

---

## 4. Two kinds of tests

| | Inside the code | From outside |
| :--- | :--- | :--- |
| Categories | `unit`, `component`, most `integration` | `api`, `e2e` and most others |
| Language | The app's own | Python for APIs, TypeScript for browsers, Maestro for phones, by default |
| Survives a rewrite of the app | No | Yes |

---

## 5. Rules for this repository

- `core/` never imports from `fixtures/`, `apps/`, `examples/` or `scripts/`.
- One app's suite never imports another's. Something two apps need belongs in `core/`.
- `playwright` and `locust` are optional (`requirements-e2e.txt`). Everything else runs without a browser.
- No fixed URLs or secrets in code. They come from environment variables.
- Self-tests and examples need no network.
- Every third-party tool can be replaced without changing the rulebook.

---

## 6. Many apps

| Question | Answer |
| :--- | :--- |
| How does a rule change reach 50 apps? | Each app pins a commit and upgrades by pull request: [versions](../reference/ENTERPRISE_ROLLOUT.md#6-versions-of-this-framework) |
| What about a monorepo? | `qa.py plan` finds the apps inside it and plans each one |
| New language? | Add a folder in `recipes/`; the core does not change |
| An app is retired? | Nothing to clean up here |
