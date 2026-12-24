# Add a language or tool that is not listed

The gate does not know or care about languages. It needs two files from your test run:

1. **JUnit XML**, with `[P0]` or `[P1]` in the names of important tests.
2. **Coverage** in lcov, Cobertura or JaCoCo format.

The app's developers own the tests; an SDET helps to connect them.

## For one app: no recipe needed

Put a `qa.yaml` in the app's folder:

```yaml
app_type: api
recipes: [custom, api-any]
commands:
  static: {tool: mix format, run: mix format --check-formatted}
  unit: {tool: ExUnit, run: mix test --cover}
  integration: {tool: ExUnit, run: mix test --cover}
reports:
  junit: [reports/junit/*.xml]
  coverage: {format: lcov, path: reports/coverage/lcov.info}
```

## How to get JUnit XML

Take the first one that works:

1. **Built in.** Search your test runner's help for "junit" or "xml".
2. **A small reporter or converter** for your runner. Pin its version. Many runners can write TAP or JSON, which is easy to convert.
3. **Write it yourself.** `example/junit.xml` shows everything the gate reads. Escape `&`, `<` and `"` in names, and write the file even when tests fail.

No coverage tool exists? Pass `--no-coverage "reason"` to the gate; the reason is shown in every report.

Check your files before anything else:

```bash
python "$QA_HOME/scripts/qa.py" gate --junit example/junit.xml --coverage lcov:example/lcov.info
```

## For the whole company: add a recipe

1. Copy this folder to `recipes/<your-stack>/` and change every line of `recipe.yaml`.
2. In `example/`, build the same order total as the other recipes, with the same test names, so that people can compare. The rules are at the top of [pricing.py](../python/example/orders/pricing.py).
3. Copy a `ci.yml` from a similar recipe.
4. Write one page of README: set up, first test, good and bad, what was really run.
5. Set `verified: true` only after you ran the example. List only the versions you ran under `tested`.

The contract is in [CONTRACT.md](../../rulebook/CONTRACT.md).
