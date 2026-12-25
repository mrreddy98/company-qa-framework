# Contributing

Fixes to a confusing sentence are as welcome as new recipes. If you did not understand something, that is a bug in this repo.

## Set up

Follow [Day 1 setup](docs/onboarding/DAY_1_DEVELOPER_SETUP.md). Then check that everything passes before you change anything:

```bash
make lint
pytest
```

## Make a change

1. Branch from `main`: `feat/…`, `fix/…` or `docs/…`.
2. Keep one topic per pull request.
3. Add or change tests in `tests_self/` when you change `core/` or `scripts/`.
4. Add a line under **Unreleased** in [CHANGELOG.md](CHANGELOG.md) if users will notice the change.
5. Run the two commands above again, then open the pull request and fill in its template.

Commit messages start with a type: `feat:`, `fix:`, `docs:`, `test:`, `ci:` or `chore:`. Reviewers use the [code review standards](docs/onboarding/CODE_REVIEW_STANDARDS.md).

**This repo is public.** No secrets, real people, customer data, internal addresses, product names or company applications. An app's tests stay in its own repository. Report vulnerabilities as described in [SECURITY.md](SECURITY.md).

## Where things go

| You want to change | Edit | Note |
| :--- | :--- | :--- |
| What every app must test, or a gate value | `rulebook/rulebook.yaml` | Needs QA lead and architect approval. Stricter is a major version |
| How to test one stack | `recipes/<id>/` | See below |
| What may run in an environment | `rulebook/environments.yaml` | Production stays read-only |
| The recipe format | `rulebook/CONTRACT.md` | All recipes must still be valid |
| A manual check | `manual_qa/` | Give it an expected result and evidence. `qa.py plan` finds a checklist by the category key in its file name, such as `pwa_offline_checklist.md` |
| CI for a Git host | `ci/` or `recipes/<id>/ci.yml` | Keep it thin; the logic stays in `scripts/qa.py` |
| A big design choice | `docs/adr/` | New numbered file; never rewrite an old decision |

A new rulebook category also needs a department, a row in the [department table](docs/departments/README.md#every-category-its-owner-and-its-checklist), and a checklist if a person does it.

## Add a recipe

For a language or framework that is not in `recipes/`. The full format is in the [contract](rulebook/CONTRACT.md).

**Only your app needs it?** You do not have to add anything here. Put a `qa.yaml` in your app, with your own commands. Come back when a second team needs the same.

1. **Copy the starting point:** `cp -r recipes/custom recipes/<id>`. Use a short lowercase name, such as `elixir`.
2. **Fill in `recipe.yaml`.** Make sure that:
   - `id` is the same as the folder name;
   - `detect` names a file that only this stack has, such as `mix.exs`;
   - each required category for your `app_types` has a command, comes from `extends`, or has a checklist;
   - `alternatives` lists other tools that also work, so teams keep their choice.
3. **Get the reports out.** Tests must write JUnit XML. Coverage must be lcov, Cobertura or JaCoCo. Most runners have an option or a converter; if not, write a small script and keep it in the recipe.
4. **Build `example/`.** Keep it tiny. Include one `[P0]` test, one boundary test and one error test. No network needed.
5. **Prove it.** Run the example and pass the reports to `python scripts/qa.py gate`. Then break the code and check that the gate fails.
6. **Be honest in `recipe.yaml`.** `verified: true` only if step 5 really ran. `versions.tested` lists only versions you ran.
7. **Write `README.md`, one page:** install, run, first test, common mistakes. Ask someone who does not know the stack to follow it.
8. **Add `ci.yml`,** with pinned action versions and `permissions: contents: read`.
9. **Check detection:** `python scripts/qa.py plan recipes/<id>/example --type <type>` must choose your recipe.
10. Add it to the [project selection table](docs/reference/PROJECT_SELECTION.md#from-type-to-recipe) and the changelog.

## Writing style

Short sentences and plain words. Show an example before a rule. Link to a page rather than repeat it. Do not invent numbers: cite an official source, or say that it is an example. Remove any sentence that a reader could skip.

## Releases

Version rules are in the [rollout guide](docs/reference/ENTERPRISE_ROLLOUT.md#6-versions-of-this-framework). To release: move **Unreleased** in the changelog to a new version with today's date, update `version` in `pyproject.toml`, merge, then tag that commit `vX.Y.Z`.
