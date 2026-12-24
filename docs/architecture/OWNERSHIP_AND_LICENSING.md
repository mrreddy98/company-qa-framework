# Ownership, Third-Party Licensing & Supply-Chain Policy

> **Principle:** Complete internal ownership, zero hidden SaaS runtime dependencies, permissive open-source licensing only, and reproducible dependency pinning.

---

## 1. Zero-External-Dependency Guarantee

This framework is engineered to operate fully inside an enterprise network, air-gapped CI runner, or offline developer laptop:

- **Zero mandatory paid SaaS dependencies:** Test execution, validation, Excel audit reporting, Allure result generation, and security scanning all run using open-source tools executed locally or on self-hosted/GitHub runners.
- **Zero telemetry phones home:** No test helper or assertion framework transmits test payloads, URLs, or execution metrics to third-party vendors.
- **Offline-first core suite:** `pytest -m "core or example"` and `python scripts/run_ddt_audit.py` require **zero** outbound internet connections once dependencies are installed.
- **Clean attribution:** Architectural patterns adapted from open-source references are documented in the root [`LICENSE`](../../LICENSE) file and preserved cleanly.

---

## 2. Third-Party Open-Source License Policy

Every runtime and CI dependency added to `requirements.txt`, `requirements-e2e.txt`, or `non_functional/` must pass license screening before merge.

| Category | Approved Licenses | Policy Action |
| :--- | :--- | :--- |
| **Permissive (Preferred)** | MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, PSF-2.0, MPL-2.0 (weak copyleft, file-level) | **Auto-approved** with attribution preserved in SBOM |
| **Conditional / Review Required** | LGPL-2.1, LGPL-3.0, EPL-2.0 | Requires Legal + `@company/platform-arch` written approval confirming dynamic linking / CLI-only usage |
| **Strong Copyleft (Prohibited in Libraries)** | GPL-2.0, GPL-3.0, AGPL-3.0, SSPL | **Blocked** from `requirements.txt` / `requirements-e2e.txt`. Standalone CLI scanners (if run externally) require Legal clearance |
| **Commercial / Unlicensed** | Missing license, proprietary EULA, non-commercial-only | **Blocked** without Procurement & Legal sign-off |

### Current Core Dependency Inventory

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
| `ruff` | `requirements.txt` | Python linter & formatter | MIT (Permissive) |
| `playwright` / `pytest-playwright` | `requirements-e2e.txt` | Browser automation & trace capture | Apache-2.0 (Permissive) |
| `locust` | `requirements-e2e.txt` | Python load testing template | MIT (Permissive) |

> **Governance Note:** Run an automated license check or inspect the CycloneDX SBOM (`sbom.cdx.json`) whenever upgrading or adding dependencies via PR.

---

## 3. SBOM Generation (CycloneDX via Trivy)

A Software Bill of Materials (SBOM) is automatically produced in **CycloneDX JSON** format on a weekly schedule and on every release gate run via [`.github/workflows/security-and-sbom.yml`](../../.github/workflows/security-and-sbom.yml) and [`.github/workflows/release-gate.yml`](../../.github/workflows/release-gate.yml).

### Generate an SBOM Locally

```bash
trivy fs --format cyclonedx --output reports/sbom.cdx.json --skip-dirs .venv .
```

### What the SBOM Captures
- Exact package name, resolved version, and Package URL (`purl`).
- Direct and transitive dependency tree from `requirements.txt` / `requirements-e2e.txt`.
- Detected license metadata (where published in package manifests).
- Baseline inventory enabling rapid blast-radius assessment during zero-day CVE disclosures.

### Retention
- Upload `sbom.cdx.json` as an immutable CI artifact retained for **90 days** (minimum; archive release SBOMs permanently in your enterprise artifact vault for SOC 2 / ISO 27001 / FDA / PCI audit compliance as applicable).

---

## 4. Internal Mirroring & Version Pinning Policy

| Requirement | Standard |
| :--- | :--- |
| **Upper & Lower Bounds** | Every package in `requirements.txt` and `requirements-e2e.txt` declares a compatible range (e.g., `httpx>=0.28,<1`) to prevent surprise major-version breakage. |
| **Reproducible Release Builds** | For regulated release gates, export a hash-verified lockfile (`pip-compile --generate-hashes` or `uv lock`) in an internal build job and archive it alongside `sbom.cdx.json`. |
| **Internal Registry Mirror** | In air-gapped or MNC networks, mirror PyPI packages and Playwright browser binaries through an internal caching proxy (e.g., Artifactory, Nexus, or Google Artifact Registry) configured via `PIP_INDEX_URL`. |
| **GitHub Actions Pinning** | Pin actions to immutable release tags (or 40-char commit SHAs in hardened orgs). Never reference `@main` or `@master`. |
| **Automated Dependency Hygiene** | [`.github/dependabot.yml`](../../.github/dependabot.yml) groups weekly `pip` and `github-actions` updates into manageable PRs with bounded PR limits. |
| **New Dependency Checklist** | Before adding a new package, confirm: (1) permissive license, (2) active maintenance (< 12 mo since last release), (3) zero Critical/High CVEs in Trivy, (4) cannot be cleanly solved with stdlib or existing `core/` utilities. |

---

## 5. Repository Ownership Summary

Detailed path-level review ownership is enforced in [`.github/CODEOWNERS`](../../.github/CODEOWNERS):

- **`@company/sdet-core`** — `core/`, `fixtures/`, `tests_self/`, `examples/`
- **`@company/qa-leads`** — `docs/qa_strategy/`, `manual_qa/`, `apps/_template/`, DDT standards
- **`@company/platform-arch`** — `docs/architecture/`, `docs/adr/`, `docs/onboarding/`, `scripts/`, `.github/workflows/`, `non_functional/load/`, `non_functional/accessibility/`
- **`@company/security`** — `non_functional/security/`, secret-scanning configs, `.github/CODEOWNERS`, `.github/dependabot.yml`
