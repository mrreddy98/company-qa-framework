# Ownership, Third-Party Licensing & Supply-Chain Policy

The framework is written here. We copy nothing from other QA frameworks, starter kits or templates: [ADR-007](../adr/ADR-007-rulebook-and-recipes.md). Test runners, libraries and scanners are building blocks that can be replaced.

---

## 1. What we depend on

- **No paid service is needed.** Everything can run on your own machines or CI runners.
- **Our code sends no test data to third parties.** Third-party tools have their own settings; check whether they report usage before you use them on private code.
- **`qa.py`, the self-tests and the examples in `examples/` need no network** once Python packages are installed. Recipe examples may download packages for their language.
- **Earlier versions** contained some adapted open-source code. It has been rewritten; the notice stays in [`LICENSE`](../../LICENSE) because the Git history still holds it.

---

## 2. Licences of dependencies

Check the licence before you add a package, here or in a recipe. Your legal team has the last word.

| Group | Licences | What to do |
| :--- | :--- | :--- |
| Fine | MIT, Apache-2.0, BSD, ISC, PSF-2.0, MPL-2.0 | Use |
| Ask first | LGPL, EPL-2.0 | Architects and legal approve |
| Not as a library | GPL, AGPL, SSPL | Only as a separate command-line tool, after legal approves |
| No | No licence, or not for commercial use | Do not use |

### Packages used by this repository

Language-specific tools are listed in each `recipes/<id>/recipe.yaml`.

| Package | File | Purpose | License Class |
| :--- | :--- | :--- | :--- |
| `pytest` | `requirements.txt` | Test runner & fixture engine | MIT (Permissive) |
| `pytest-xdist` | `requirements.txt` | Parallel worker execution (`-n auto`) | MIT (Permissive) |
| `httpx` | `requirements.txt` | Synchronous/async HTTP client + event hooks | BSD-3-Clause (Permissive) |
| `pydantic` / `pydantic-settings` | `requirements.txt` | Typed schemas & multi-env config | MIT (Permissive) |
| `jsonschema` | `requirements.txt` | Draft 2020-12 contract validation | MIT (Permissive) |
| `Faker` | `requirements.txt` | Deterministic synthetic test data | MIT (Permissive) |
| `openpyxl` | `requirements.txt` | Styled XLSX audit workbook generation | MIT (Permissive) |
| `allure-pytest` | `requirements.txt` | Allure result & attachment adapter | Apache-2.0 (Permissive) |
| `PyYAML` | `requirements.txt` | Reads the rulebook and recipes | MIT (Permissive) |
| `ruff` | `requirements.txt` | Python linter & formatter | MIT (Permissive) |
| `playwright` / `pytest-playwright` | `requirements-e2e.txt` | Browser automation & trace capture | Apache-2.0 (Permissive) |
| `locust` | `requirements-e2e.txt` | Python load testing template | MIT (Permissive) |

---

## 3. SBOM

A software bill of materials lists every package in a build. When a new vulnerability is announced, it tells you in minutes whether you are affected.

This repository creates one in CycloneDX format on every pull request, every week and in the release check. For your app:

```bash
trivy fs --format cyclonedx --output reports/sbom.cdx.json .
```

Keep the SBOM of each release with its [other evidence](../reference/ENTERPRISE_ROLLOUT.md#4-evidence-to-keep). CI storage expires.

---

## 4. Versions

- Set a lower and an upper limit for each package here. Apps commit the lock file of their language.
- For a release that must be repeatable, also store hashes (`pip-compile --generate-hashes`, `uv lock` or the same for your language).
- Pin CI actions and images: [safe pipelines](CICD_QUALITY_GATES.md#4-safe-pipelines).
- In a closed network, use an internal mirror for packages and browser files.
- Before you add a package: is the licence fine, is it maintained, is it free of critical and high findings, and can you do without it?

---

## 5. Who reviews what

The folder list is in [system architecture](SYSTEM_ARCHITECTURE.md#3-folders). The binding list is [`CODEOWNERS`](../../.github/CODEOWNERS). Its `@company/…` teams are placeholders: replace them with your own before you require reviews from code owners.
