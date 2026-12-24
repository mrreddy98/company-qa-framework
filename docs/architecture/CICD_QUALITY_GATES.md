# CI/CD Quality Gates & Pipeline Architecture

> **Design Goal:** Fast, deterministic PR feedback (< 5 minutes) with deep nightly regression, supply-chain security scanning, and auditable release sign-off — without failing PRs when optional live environments are not configured.

---

## 1. End-to-End Quality Pipeline

```mermaid
flowchart LR
    PR["Pull Request / Push"] --> L["Stage 1: Lint &amp; Format<br/>(ruff check + format)"]
    PR --> S1["Stage 2a: Secret Scan<br/>(Gitleaks / Trivy Secrets)"]
    PR --> S2["Stage 2b: Static Security<br/>(Semgrep + Trivy FS)"]
    L --> U["Stage 3: Core &amp; DDT<br/>(pytest + JUnit + XLSX Audit)"]
    U --> AR["Artifacts<br/>(DDT XLSX / JUnit / Allure)"]
    S1 --> G["Branch Merge Gate"]
    S2 --> G
    U --> G

    CRON["Nightly Cron / Manual"] --> N1["Matrix Py 3.11 &amp; 3.12<br/>(Core + Examples + Live App Opt-In)"]
    CRON --> N2["Quarantined @flaky Lane<br/>(continue-on-error)"]
    CRON --> N3["Optional Playwright E2E<br/>(if app URL configured)"]
    N1 --> NAL["Allure History &amp; Report Artifact"]
    N2 --> NAL
    N3 --> NAL

    WK["Weekly Schedule"] --> SBOM["CycloneDX SBOM +<br/>CVE Audit + SAST"]
    REL["Release Dispatch"] --> RG["Tag Check + Required Gates +<br/>Go/No-Go Bundle"]
```

---

## 2. Gate Matrix: PR vs Merge vs Nightly vs Release

| Gate / Check | Pull Request (`qa-pipeline.yml`) | Push to `main` (`qa-pipeline.yml`) | Nightly (`nightly-regression.yml`) | Weekly Security (`security-and-sbom.yml`) | Release Gate (`release-gate.yml`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ruff check .` & `ruff format --check .` | **Blocking** | **Blocking** | — | — | Verified via tag SHA |
| Offline `core` + `example` pytest suite | **Blocking** | **Blocking** | **Blocking** (Py 3.11 & 3.12) | — | **Blocking** |
| Styled Excel DDT Audit (`run_ddt_audit.py`) | **Blocking** | **Blocking** | — | — | **Blocking** |
| Secret Scanning (Gitleaks + Trivy secrets) | **Blocking** | **Blocking** | — | Included | Verified |
| SAST (Semgrep custom `.semgrep.yml`) | Informational / Hardened | Informational / Hardened | — | **Blocking (Critical/High)** | Reviewed |
| SCA / Vulnerability Scan (Trivy `fs`) | Informational (`exit-code: 0` on PR) | Report uploaded | — | Artifact + summary | Reviewed |
| CycloneDX SBOM Generation | — | — | — | **Generated & Uploaded** | **Bundled** |
| App API / Regression (`-m "api and not flaky"`) | Optional (when app secrets set) | Optional | Optional via `app` dispatch input | — | Required per target app |
| Quarantined `@flaky` lane | Excluded | Excluded | Non-blocking (`continue-on-error: true`) | — | Excluded (must be fixed or waived) |
| Playwright E2E (`-m "e2e and not flaky"`) | Excluded (speed) | Excluded | Optional via `run_e2e` input | — | Required if UI changed |
| k6 / Locust Load & ZAP DAST | Excluded | Excluded | Scheduled in staging pipeline | Separate staging DAST job | Sign-off evidence attached |

---

## 3. Caching, Concurrency & Sharding Strategy

### Dependency Caching
- All Python jobs use `actions/setup-python@v5` with `cache: "pip"` keyed on `requirements.txt` (and `requirements-e2e.txt` when Playwright is enabled).
- Playwright browser binaries are cached only in the opt-in E2E job using `~/.cache/ms-playwright`.

### Concurrency Control
- PR workflows define concurrency groups (`${{ github.workflow }}-${{ github.ref }}`) with `cancel-in-progress: true` so rapid pushes cancel stale runs and save runner minutes.
- Release gate and nightly runs set `cancel-in-progress: false` to avoid aborting in-flight audit evidence generation.

### Parallel Execution & Sharding (`pytest-xdist`)
- Stateless API and DDT suites run with `-n auto` (`pytest-xdist`), scaling linearly across runner vCPUs:
  ```bash
  pytest apps/<app> -m "api and not flaky" -n auto --alluredir=allure-results
  ```
- For very large multi-app regressions (500+ tests), shard across GitHub Actions matrix legs by app directory (`apps/orders`, `apps/billing`, etc.) or test tier (`api`, `ddt`, `e2e`).
- **Rule:** Never mark tests depending on shared mutable server state as parallel-safe; use unique Faker/UUID payloads per test (`core/fakers.py`).

---

## 4. Artifact Retention Policy

| Artifact Name | Produced By | Contents | Retention |
| :--- | :--- | :--- | :--- |
| `ddt-audit-reports` | `qa-pipeline.yml`, `release-gate.yml` | `reports/ddt/test_cases_styled.xlsx`, `test_results.csv`, `test_results.xlsx`, `reports/junit.xml` | **30 days** (PR/main), **90 days** (release) |
| `allure-results-*` | All pytest workflows | Raw Allure JSON results, attachments, categories | **14 days** (PR), **30 days** (nightly), **90 days** (release) |
| `allure-report-html` | `nightly-regression.yml` | Generated HTML report (when Allure CLI is available) | **30 days** |
| `sbom-cyclonedx` | `security-and-sbom.yml`, `release-gate.yml` | `sbom.cdx.json` (CycloneDX format) | **90 days** |
| `security-scan-reports` | `security-and-sbom.yml` | Trivy JSON/SARIF & Semgrep reports | **90 days** |
| `playwright-traces` | `nightly-regression.yml` (on failure) | Full-page PNG screenshots + Playwright `.zip` traces | **7–14 days** (tight window due to size & DOM data) |

---

## 5. Allure History Publishing Strategy

To enable pass-rate trends, flaky-test detection, and duration histograms across nightly runs:

1. **Dedicated Branch / Pages Strategy (Recommended):**
   - Publish nightly `allure-report` to `gh-pages` (or an internal S3/GCS static bucket behind SSO for private enterprise repos).
   - Before running `allure generate`, copy `history/` from the previous published report into `allure-results/history/`.
2. **Retention Cap:** Keep the last 20–30 nightly history entries to prevent unbounded branch growth.
3. **Environment Metadata:** Write `allure-results/environment.properties` (Python version, `QA_ENV`, git SHA, app selector) so every trend point is traceable.

---

## 6. Recommended Branch Protection Rules (`main`)

Configure the following ruleset in GitHub Repository Settings → Branches / Rulesets:

- **Require a pull request before merging** (minimum 1 approval; 2 approvals recommended for `core/` and `.github/workflows/`).
- **Require review from Code Owners** (enforced via [`.github/CODEOWNERS`](../../.github/CODEOWNERS)).
- **Require status checks to pass before merging** (strict mode — branch must be up to date):
  - `Lint & Format`
  - `Core & DDT Audit`
  - `Secret Scan`
  - `Static Security`
- **Require conversation resolution before merging.**
- **Block force pushes and branch deletions on `main`.**
- **Require signed commits** (recommended for SOC 2 / ISO 27001 compliance).
- **Least-Privilege Workflow Permissions:** Every workflow declares explicit top-level `permissions: contents: read` and escalates only per job where required (e.g., `security-events: write` for SARIF upload).

---

## 7. Action Pinning & Supply-Chain Hygiene

- All GitHub Actions are pinned to verified major release tags (e.g., `actions/checkout@v4`, `actions/setup-python@v5`, `actions/upload-artifact@v4`, `aquasecurity/trivy-action@0.28.0`) — **never** floating `@master` or `@main`.
- For regulated environments, upgrade pins to full 40-character commit SHAs and let [`.github/dependabot.yml`](../../.github/dependabot.yml) open grouped weekly update PRs.
