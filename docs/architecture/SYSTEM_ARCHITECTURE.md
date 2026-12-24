# System Architecture — Company QA Framework

> **Scope:** Company-wide, application-agnostic QA & SDET automation monorepo (`company-qa-framework`).
> **Python Runtime:** 3.11+ | **Core Stack:** `pytest`, `httpx`, `pydantic` v2, `jsonschema`, `openpyxl`, `allure-pytest`, `Playwright` (optional).

---

## 1. Architectural Principles

1. **Zero Coupling to Product Source Code:** This repository holds **zero** application source code and **zero** production database drivers. Every System Under Test (SUT) is verified strictly over its public contracts (HTTP APIs, OpenAPI/JSON schemas, browser DOM, CLI outputs).
2. **Write Shared Plumbing Once:** Authentication helpers, redacted HTTP logging, retry/timeout defaults, DDT loaders, Excel audit generators, and Playwright trace hooks live exclusively in `core/` and `fixtures/`.
3. **One Onboarding Pattern for Every App:** Every company service receives an isolated namespace under `apps/<app_name>/` scaffolded from `apps/_template/`.
4. **Offline-First Core Verification:** Changes to `core/` and `examples/` must pass 100% offline via `pytest -m "core or example"` without requiring live servers, VPNs, or external credentials.
5. **Audit-Ready Evidence by Default:** Every CI execution produces machine-readable JUnit XML, Allure result bundles, and styled Excel DDT workbooks (`Summary_Dashboard` + `Execution_Results`).

---

## 2. Layered Monorepo Architecture

```mermaid
flowchart TD
    subgraph L1["Layer 1: Execution & Governance (CI/CD)"]
        GH["GitHub Actions Workflows<br/>(PR Gate / Nightly / Security / Release)"]
        MK["Makefile & CLI Scripts<br/>(scripts/)"]
    end

    subgraph L2["Layer 2: Test Suites & Non-Functional Lanes"]
        APPS["apps/&lt;app&gt;/tests/<br/>(api / ddt / e2e)"]
        SELF["tests_self/<br/>(Offline Core Self-Tests)"]
        EX["examples/<br/>(Reference DDT & Patterns)"]
        NF["non_functional/<br/>(k6 / Locust / Semgrep / Trivy / Gitleaks / axe-core)"]
        MQA["manual_qa/<br/>(RTM / Charters / Templates)"]
        BRU["api_collections/<br/>(Bruno Manual Requests)"]
    end

    subgraph L3["Layer 3: Application Adapters (Per-App Isolation)"]
        AC["apps/&lt;app&gt;/client.py &amp; routes.py"]
        AS["apps/&lt;app&gt;/schemas.py &amp; assertions.py"]
        AP["apps/&lt;app&gt;/pages/ (Page Objects)"]
        AD["apps/&lt;app&gt;/data/ (CSV Test Matrices)"]
    end

    subgraph L4["Layer 4: Pytest Fixture Orchestration"]
        CF["conftest.py"]
        FS["fixtures/settings.py"]
        FP["fixtures/playwright.py (Traces &amp; Screenshots)"]
    end

    subgraph L5["Layer 5: Shared Core Library (App-Agnostic)"]
        CFG["core/config.py (pydantic-settings)"]
        LOG["core/logger.py (Secret Redaction)"]
        HTTP["core/http/ (BaseClient &amp; httpx Hooks)"]
        ASS["core/assertions/ (Diffs &amp; Draft 2020-12 Schema)"]
        DDT["core/ddt/ (CSV/XLSX Loader &amp; Reporter)"]
        UI["core/ui/ (BasePage)"]
        FK["core/fakers.py (Deterministic Data &amp; Decimal)"]
    end

    subgraph L6["Layer 6: Reporting &amp; Audit Artifacts"]
        AL["Allure Results / HTML"]
        XL["Styled XLSX Audit Workbook &amp; CSV"]
        JU["JUnit XML &amp; Playwright Traces"]
        SB["CycloneDX SBOM &amp; SARIF Security Reports"]
    end

    GH --> MK
    GH --> APPS
    GH --> SELF
    GH --> EX
    GH --> NF
    MK --> SELF
    MK --> DDT

    APPS --> AC
    APPS --> AS
    APPS --> AP
    APPS --> AD
    APPS --> CF

    AC --> HTTP
    AS --> ASS
    AP --> UI
    AD --> DDT

    CF --> FS
    CF --> FP
    FS --> CFG
    FP --> CFG

    HTTP --> LOG
    HTTP --> CFG
    DDT --> ASS
    SELF --> L5
    EX --> L5

    APPS --> L6
    SELF --> L6
    NF --> SB
```

---

## 3. Separation of Concerns & Directory Contract

| Directory | Owner | Responsibility | Allowed Imports |
| :--- | :--- | :--- | :--- |
| `core/` | `@company/sdet-core` | App-agnostic HTTP client, `BasePage`, config, redacted logger, assertions, JSON schema validation, CSV/XLSX DDT engine, deterministic fakers | Standard library + `requirements.txt` packages only. **Zero** imports from `apps/`, `examples/`, or `fixtures/`. |
| `fixtures/` | `@company/sdet-core` | Shared `pytest` fixtures (`settings`, Playwright `traced_page`, `ui_context_options`, failure screenshot/trace hooks) | `core/`, `pytest`, `allure` (lazy import Playwright). |
| `apps/_template/` | `@company/qa-leads` | Canonical blueprint copied for every newly onboarded company service | `core/`, `fixtures/`. |
| `apps/<app_name>/` | App Squad + `@company/qa-leads` | App-specific routes enum, Pydantic v2 schemas, typed API client, domain assertions, Page Objects, CSV matrices, and tests (`api/`, `ddt/`, `e2e/`) | `core/`, `fixtures/`, and **only its own** `apps/<app_name>/` package. |
| `tests_self/` | `@company/sdet-core` | Fast offline unit tests guaranteeing `core/` never regresses | `core/`, `pytest`, stdlib (`httpx.MockTransport`). |
| `examples/` | `@company/sdet-core` | Runnable reference implementations demonstrating inline & CSV DDT patterns | `core/`, `examples/`. |
| `scripts/` | `@company/platform-arch` | Developer & CI CLIs (e.g., `run_ddt_audit.py`, scaffolding utilities) | `core/`, stdlib, `examples/`. |
| `non_functional/` | `@company/platform-arch` / `@company/security` | k6 & Locust load tests, Semgrep rules, Trivy config, Gitleaks config, accessibility budgets | Standalone tool configs & JS/Python scripts. |
| `manual_qa/` | `@company/qa-leads` | Exploratory charters, Requirement Traceability Matrix (RTM) templates, manual test case standards | Markdown / CSV only. |
| `api_collections/` | App Squad | Bruno manual exploratory collections mirroring `apps/<app>/routes.py` | `.bru` / `bruno.json` only. |

---

## 4. Strict Dependency Direction Rules

To prevent circular imports and "big ball of mud" drift as dozens of company teams contribute:

```mermaid
flowchart LR
    T["apps/&lt;app&gt;/tests/"] --> P["apps/&lt;app&gt;/ (client, routes, schemas, assertions, pages)"]
    T --> FX["fixtures/"]
    P --> FX
    P --> C["core/"]
    FX --> C
    S["tests_self/"] --> C
    SC["scripts/"] --> C
    C -. "FORBIDDEN" .-x P
    C -. "FORBIDDEN" .-x FX
    A1["apps/app_a/"] -. "FORBIDDEN" .-x A2["apps/app_b/"]
```

- **Rule 1 (No upward imports):** `core/` MUST NEVER import from `fixtures/`, `apps/`, `examples/`, or `scripts/`.
- **Rule 2 (No horizontal cross-app imports):** `apps/payments/` MUST NEVER import from `apps/orders/`. If two apps share a helper, promote it to `core/` via PR reviewed by `@company/sdet-core`.
- **Rule 3 (Optional dependency isolation):** `playwright` and `locust` live in `requirements-e2e.txt`, not `requirements.txt`. Core API/DDT pipelines must remain installable and runnable without installing Chromium binaries.
- **Rule 4 (Zero raw URLs or secrets in tests):** Every HTTP path is declared in `apps/<app>/routes.py` (`APIRoutes(str, Enum)`), and every base URL/credential comes from `FrameworkSettings` / `pydantic-settings`.

---

## 5. Scaling to 10–50+ Company Applications

| Growth Dimension | How This Architecture Scales |
| :--- | :--- |
| **Directory Isolation** | Each application owns `apps/<app>/` and `api_collections/<app>/`. `.github/CODEOWNERS` routes reviews automatically to the owning squad. |
| **Configuration Isolation** | Nested environment prefixes via `env_nested_delimiter="__"` (`<APP>_API__URL`, `<APP>_API__TIMEOUT`, `<APP>_WEB__URL`) allow unlimited apps in one `.env` or CI runner without key collisions. |
| **Marker-Based Selective Execution** | `pytest.ini` uses `--strict-markers`. Each app registers a marker (e.g., `orders`, `billing`), enabling targeted PR runs (`pytest apps/orders -m "api and not flaky"`) and full nightly sweeps. |
| **Horizontal CI Sharding** | `pytest-xdist` (`-n auto`) parallelizes stateless API and DDT tests across CPU cores; GitHub Actions matrices split suites per app or Python version. |
| **Independent Test Data** | Deterministic `QA_SEED` + `core/fakers.py` + API-first setup/teardown guarantee tests run safely in parallel with zero shared-state collisions. |
| **Controlled Core Evolution** | `tests_self/` runs offline on every PR, protecting all onboarded apps from regressions in shared `core/` helpers. |
| **Lifecycle & Deprecation** | Sunsetting an app requires removing only `apps/<app>/`, `api_collections/<app>/`, its marker in `pytest.ini`, and its `.env.example` / `CODEOWNERS` block. |

---

## 6. Runtime Request & Failure-Evidence Flow

1. **Configuration Load:** `fixtures/settings.py` instantiates `FrameworkSettings` (reading OS environment variables, falling back to local `.env` when present).
2. **Client Creation:** App fixtures construct `create_http_client(config)` from `core/http/base_client.py`, attaching `log_request_event_hook` and `log_response_event_hook`.
3. **Safe Logging:** Hooks log method, URL, status code, and latency through `SecretRedactingFormatter` in `core/logger.py`, masking Bearer tokens and sensitive JSON keys (`password`, `token`, `secret`, `api_key`, `authorization`).
4. **Validation & Diffing:** Responses are verified via Pydantic v2 models, Draft 2020-12 JSON Schema (`core/assertions/schema.py`), and `compute_field_diffs` (`core/assertions/base.py`).
5. **UI Failure Forensics:** For browser specs using `traced_page` (`fixtures/playwright.py`), failures automatically capture a full-page screenshot and Playwright trace ZIP and attach both to the Allure report.
6. **Audit Artifact Generation:** `scripts/run_ddt_audit.py` and `core/ddt/reporter.py` persist styled Excel audit workbooks (`Summary_Dashboard` + `Execution_Results`) with UTC timestamps and per-row latency.
