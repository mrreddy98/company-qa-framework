# CI/CD and Quality Gates

Two pipelines are easy to mix up:

| Pipeline | Tests | Where |
| :--- | :--- | :--- |
| **Your app's** | Your app | Copied from a recipe or [`ci/`](../../ci/README.md) into your repository |
| **This repository's** | The framework itself | [`.github/workflows/`](../../.github/workflows/) |

---

## 1. Your app's pipeline

Any CI host works, because the logic is in `scripts/qa.py`.

```mermaid
flowchart LR
    PR["Pull request<br/>local, stage pr"] --> G1["Gate"]
    G1 --> M["Merge<br/>dev, stage merge"]
    M --> G2["Gate"]
    G2 --> N["Nightly and release<br/>staging"]
    N --> G3["Gate and sign-off"]
    G3 --> P["Production<br/>read-only smoke test"]
```

Each stage includes the earlier ones. Which category belongs to which stage is in the [rulebook](../../rulebook/rulebook.yaml).

The gate fails when:

- a report is missing or empty;
- a test fails that is not in quarantine;
- a P0 or P1 test failed, was skipped or is in quarantine;
- too many tests are in quarantine, or an entry is missing or expired;
- line coverage is below the limit;
- a required category has no command, checklist or valid waiver (with `--app` and `--stage`).

Values: `gates` in [`rulebook.yaml`](../../rulebook/rulebook.yaml). Unstable tests: [flakiness governance](../qa_strategy/FLAKINESS_GOVERNANCE.md).

**Keep it fast.** Aim for under 10 minutes on a pull request. Cache dependencies, run suites in parallel, cancel old runs of the same branch, and move slow tests to nightly. Never cancel a release run.

---

## 2. This repository's workflows

| Workflow | When | What fails it | Only reports |
| :--- | :--- | :--- | :--- |
| `qa-pipeline.yml` | Pull request, push to `main` | Formatting, self-tests and examples, data audit, secret scan, Semgrep rules | Known vulnerabilities in dependencies, SBOM |
| `recipes.yml` | Changes to recipes, rulebook or `qa*.py` | A recipe example or its gate | – |
| `nightly-regression.yml` | Every night, by hand | Self-tests on Python 3.11 to 3.14 | – |
| `recipes.yml` | Pull requests and `main` that touch recipes or the engine | The example of each language, through `qa.py run` and the gate | – |
| `security-and-sbom.yml` | Every Monday, by hand | Semgrep rules; vulnerabilities only with `fail_on_cve` | Vulnerabilities, SBOM |
| `release-gate.yml` | By hand, before a release | Formatting, self-tests, data audit | SBOM, sign-off list |

Load tests and scans of a running app are not part of these workflows. They run in your app's pipeline: [load](../../non_functional/load/README.md), [security](../../non_functional/security/README.md).

### Artifacts

| Artifact | Kept for |
| :--- | :--- |
| `test-reports`, `nightly-results-*` | 30 days |
| `security-pr-reports`, `playwright-e2e-artifacts` | 14 days |
| Recipe example reports | 7 days |
| `sbom-cyclonedx`, `trivy-security-audit`, `semgrep-sast-report`, `release-bundle-*` | 90 days |

Need evidence for longer? Copy it to permanent storage: [evidence to keep](../reference/ENTERPRISE_ROLLOUT.md#4-evidence-to-keep).

---

## 3. Branch protection

A gate that is not required can be ignored. Use the list in [branch protection and release tags](../reference/ENTERPRISE_ROLLOUT.md#5-branch-protection-and-release-tags).

Required checks for this repository: `Lint & Format`, `Core & DDT Audit`, `Secret Scan`, `Static Security`. Two approvals are recommended for `core/`, `rulebook/` and `.github/workflows/`.

---

## 4. Safe pipelines

- Pin every action, image and tool. A full commit SHA is best, because a tag can be moved. Never use `@main` or `@master`. Dependabot proposes updates.
- Give each workflow the least rights it needs, starting with `permissions: contents: read`.
- Never print secrets or the whole environment.
- Do not give secrets to jobs that run code from forks.
