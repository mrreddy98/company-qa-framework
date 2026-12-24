# Test Data Management (TDM) Policy

| Field | Value |
| :--- | :--- |
| **Document ID** | `QA-STRAT-004` |
| **Version** | `1.0.0` |
| **Status** | `Approved Baseline` |
| **Compliance Alignment** | GDPR (Data Minimization / Art. 5 & 17), SOC 2 (CC6.1 / CC6.6), PCI-DSS principles |
| **Request Template** | `.github/ISSUE_TEMPLATE/test_data_request.md` |
| **Core Helper** | `core/fakers.py`, `core/logger.py` |

---

## 1. The 6 Golden Rules of Test Data Management

Every engineer, QA analyst, SDET, and script operating within `company-qa-framework` **must** adhere to these non-negotiable rules:

| # | Golden Rule | Standard Requirement | Framework Enforcement |
| :---: | :--- | :--- | :--- |
| **1** | **Zero Real PII** | Never copy, export, screenshot, commit, or paste real customer names, emails, phone numbers, addresses, government IDs, payment cards, or health data into test environments, CSV/XLSX sheets, or bug tickets. | Use synthetic reserved domains (`@example.com`, `@example.org`, RFC 2606) and `TestDataFactory.email()` (`core/fakers.py`). |
| **2** | **Seeded Determinism** | Test generators must accept an explicit seed so any CI failure can be replayed byte-for-byte locally. Money must use exact decimal rounding — never binary floats. | `TestDataFactory(seed=20261224)` and `round_money()` using `Decimal` + `ROUND_HALF_UP`. |
| **3** | **Ephemeral Infrastructure** | Prefer disposable per-PR databases/containers/namespaces destroyed after the run over long-lived shared staging databases that accumulate drift. | Ephemeral preview/CI test stacks; nightly full reset scripts. |
| **4** | **API-First Setup** | Provision prerequisite entities via API calls or DB fixtures — not by clicking through slow browser UIs before the test assertion begins. | `core/http/base_client.py` setup fixtures; thin Playwright POM tests (`core/ui/base_page.py`). |
| **5** | **Unique Run Namespacing** | Prefix/tag every created record with a collision-free run identifier so parallel workers (`pytest -n auto`) never collide or poison each other's assertions. | `unique_run_tag(prefix="qa")` yielding `<prefix>_<uuid8>_<UTC_ts>`. |
| **6** | **Zero Secrets in Code/Sheets** | Never commit `.env` files, real API keys, bearer tokens, session cookies, or production credentials in source code, Bruno collections, CSV/XLSX DDT sheets, PRs, or logs. | `.env` gitignored; `.env.example` holds placeholders only; `core/logger.py` auto-redacts tokens/passwords/API keys; CI uses encrypted secret stores. |

---

## 2. Data Classification & Masking Matrix

| Classification | Examples | Allowed in Dev / Test / CI? | Required Controls / Masking Strategy |
| :--- | :--- | :---: | :--- |
| **Public** | Reference country codes, currency enums, public marketing copy | **Yes** | Standard Git version control allowed. |
| **Internal** | Synthetic product catalogs, non-sensitive feature flags, HTTP error codes | **Yes** | Synthetic preferred; review for proprietary business secrets. |
| **Confidential** | Internal architecture configs, non-prod service accounts, pricing formulas | **Restricted** | Keep credentials/tokens in CI Secret Manager / vault only; redact in logs & artifacts. |
| **Restricted (PII / PCI / PHI / Secrets)** | Real customer emails, names, SSN/National IDs, PAN/CVV, auth tokens, passwords, medical/financial records | **PROHIBITED** | Must be **100% synthetic** OR tokenized/masked via approved Security-reviewed ETL pipeline before touching any non-prod tier. |

### Approved Masking Techniques (When Production Shape Is Required)
Only allowed via an approved [`.github/ISSUE_TEMPLATE/test_data_request.md`](../../.github/ISSUE_TEMPLATE/test_data_request.md) signed off by Security/DPO:

| Technique | Use Case | Implementation Rule |
| :--- | :--- | :--- |
| **Synthetic Generation (Default)** | 95%+ of all unit, DDT, API, E2E, and load tests | `TestDataFactory` with fixed seed; zero link to real records. |
| **Format-Preserving Tokenization** | Structural testing of IDs, phone numbers, postal codes | Preserve length/regex pattern; irreversible one-way mapping with non-prod key. |
| **Deterministic Pseudonymization** | Referential integrity across anonymized multi-table snapshots | Consistent keyed hash within isolated snapshot; never store salt alongside data. |
| **Nulling / Redaction** | Free-text comments, notes, attachments, audit blobs | Drop or replace free-text fields entirely — they routinely hide incidental PII. |
| **Date Shifting** | Billing cycles, expiry rules, retention triggers | Shift all dates per entity by a random offset while preserving relative intervals. |

---

## 3. Synthetic vs. Masked Data Decision Rule

- **Default:** Always generate **synthetic data** (DDT CSV/XLSX + `TestDataFactory`).
- **Exception (Masked Subset):** Permitted **only** for performance skew calibration, legacy data migration dry-runs, or regulatory schema audits — requires written ticket approval, zero direct PII, encrypted transit/storage, and mandatory purge within the TTL below.

---

## 4. GDPR & SOC 2-Friendly Retention & Cleanup Rules

| Data Artifact / Environment | Maximum Retention (TTL) | Cleanup Mechanism | Audit Requirement |
| :--- | :---: | :--- | :--- |
| **PR Ephemeral DB / Containers** | End of CI job (`≤ 24h`) | Automated workflow teardown | Confirm teardown job green |
| **Namespaced Synthetic Test Records (`qa_*`)** | `24–72 hours` | Fixture teardown + nightly cleanup cron targeting `unique_run_tag()` prefix | Zero orphaned test growth |
| **Staging Synthetic Snapshot** | `30 days` (rolling refresh) | Automated nightly/weekly re-seed from versioned fixtures | Seed manifest stored in Git |
| **Approved Masked Subset (Exception)** | `14 days` (max; non-renewable without re-approval) | Automated TTL purge + owner attestation | Logged in TDM request ticket |
| **CI Test Artifacts (Allure, JUnit, Traces, DDT XLSX)** | `30 days` (standard) / `90 days` (RC release audit) | GitHub Actions `retention-days` / object-store lifecycle policy | Redacted logs only (`core/logger.py`) |
| **Production Incident Debug Extracts** | Prohibited in QA framework | Never ingest into repo or test suites | Security incident process only |

> **Right-to-Erasure / Legal Hygiene:** Because non-prod environments hold zero real PII, GDPR Art. 17 erasure requests never require hunting through test databases, Excel sheets, or CI artifacts.

---

## 5. External DDT Data Sheet Standards (`CSV` / `XLSX`)

When authoring data-driven sheets for `core/ddt/`:
- Encode CSVs as UTF-8 (BOM-safe loader handles Excel exports).
- Use explicit sentinel tokens (`__NULL__`, `__EMPTY__`) rather than ambiguous blank cells.
- Use synthetic test values only — never drop customer CSV exports into `apps/<app>/data/` or `examples/data/`.
- Store negative security probes (SQLi/XSS strings) strictly as inert test strings; never target production endpoints.

---

## 6. Policy Violation Handling

If real PII or a live secret is accidentally committed or uploaded to a ticket/artifact:
1. **Do NOT just overwrite with a normal commit** — history retains leaked data.
2. **Immediately rotate** any exposed credential, token, or API key.
3. **Notify Security / DPO & Repo Admin** within **1 hour** to purge Git history / delete affected CI artifacts or screenshots.
4. **File a blameless remediation item** (enable pre-commit secret scanning, strengthen `redact_secrets()` regexes in `core/logger.py`).
