# Start here

New to testing? Follow the six steps below on your own app. You finish with one test that protects your most important feature, and a gate that stops a merge when it breaks.

**The one idea:** `rulebook/rulebook.yaml` says *what* to test. A recipe in `recipes/` says *how* for your language. **You choose the tools. The gates stay the same for everyone.**

## 1. Pick your app type

| You are building | `--type` | Recipes to read first |
| :--- | :--- | :--- |
| A site or React/Vue/Angular front end | `web` | [web-any](../recipes/web-any/README.md), [react-ts](../recipes/react-ts/README.md) |
| A site people install and use offline | `pwa` | [pwa](../recipes/pwa/README.md) |
| A phone or tablet app | `mobile` | [mobile-any](../recipes/mobile-any/README.md) |
| A backend service | `api` | [api-any](../recipes/api-any/README.md), [python](../recipes/python/README.md) |
| A desktop app | `desktop` | [desktop-any](../recipes/desktop-any/README.md) |
| A shared package | `library` | the recipe for your language |
| A pipeline, ML model or LLM feature | `data` | [data, ML and LLM guide](reference/DATA_ML_LLM_TESTING.md) |

Not sure, or more than one fits? Use the [project selection flowchart](reference/PROJECT_SELECTION.md).

## 2. Get your plan

From this repo:

```bash
python scripts/qa.py plan /path/to/app --type web
```

It lists the test categories your app needs, the command for each, and the gaps.

## 3. Copy the recipe

Open the recipe the plan names. Copy its config and `ci.yml` into your app. Run its `example/` first if you want to see a passing setup.

Prefer another tool? Put an optional `qa.yaml` in your app root. You only need it to change a default:

```yaml
app_type: web
commands:
  unit: {tool: Jest, run: npx jest --ci}
reports:
  junit: [out/junit.xml]
  coverage: {format: cobertura, path: out/cobertura.xml}
```

Any tool is fine if it writes JUnit XML and lcov, Cobertura or JaCoCo coverage. All fields: [recipe contract](../rulebook/CONTRACT.md).

## 4. Write your first P0 test

P0 means "if this breaks, we stop everything". Ask: *what would make users call us within ten minutes?* Login and checkout are typical. Write one test for it and put `[P0]` in its name, so the gate knows that no failure is allowed.

```ts
test('[P0] FLAT50 takes 50.00 off an order of exactly 500.00', () => {
  expect(checkoutTotal('500.00', 'FLAT50')).toBe('450.00');
});
```

```python
@pytest.mark.parametrize(
    "amount, total", [pytest.param("500.00", "450.00", id="[P0] exact minimum")]
)
def test_flat50(amount, total):
    assert checkout_total(amount, "FLAT50") == total
```

Now break the code on purpose, for example by changing `>=` to `>`. The test must go red. If it stays green, it protects nothing.

## 5. Run your tests, then the gate

Run these in your app's folder. `QA_HOME` is where you cloned this framework.

```bash
export QA_HOME=/path/to/company-qa-framework
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
python "$QA_HOME/scripts/qa.py" gate --app . --stage pr \
  --junit 'reports/junit/*.xml' --coverage lcov:coverage/lcov.info
```

The plan prints the exact gate command for your app. The gate fails if any test fails, if a P0 or P1 test was skipped, or if a required category is missing.

Your CI only has to call it, so it works on GitHub, GitLab, Azure DevOps, Bitbucket and Jenkins. Copy the file for your host from [ci/](../ci/README.md), then make the job a required check.

Existing app with little coverage? Do not switch on a blocking gate today. Follow the [rollout guide](reference/ENTERPRISE_ROLLOUT.md).

## 6. Test in all four places

The tests stay the same. Only the target changes.

| Where | When | Command | May tests change data? |
| :--- | :--- | :--- | :--- |
| Your machine | Before every push | `run . --env local --stage pr` | Yes |
| Dev | Every pull request and merge | `run . --env dev --stage merge` | Yes, made-up data |
| Stage | Nightly and before a release | `run . --env stage --stage release` | Yes, made-up data |
| Production | Right after each deploy | `run . --env prod` | **No, read-only** |

Production runs only commands you wrote for it in `qa.yaml`, and only tests marked `[prod-safe]` (`prod_safe` in Python). Use a read-only test account there as well: a tag is a label, not a lock. Details: [environments.yaml](../rulebook/environments.yaml).

## Where to go next

| I want to | Read |
| :--- | :--- |
| Choose good test cases | [Test design techniques](reference/TEST_DESIGN_TECHNIQUES.md) |
| Decide what to automate | [Manual or automated](reference/MANUAL_VS_AUTOMATION.md) |
| Know who checks what | [Departments](departments/README.md) |
| Test by hand before a release | [Checklists by category](departments/README.md#every-category-its-owner-and-its-checklist) |
| Decide how bad a bug is | [Defect triage matrix](../manual_qa/defect_triage_matrix.md) |
| Use our Python API and browser helpers | [Python suite onboarding](onboarding/NEW_APP_ONBOARDING.md) |
| Add a stack we do not list | [Contributing](../CONTRIBUTING.md#add-a-recipe) |
