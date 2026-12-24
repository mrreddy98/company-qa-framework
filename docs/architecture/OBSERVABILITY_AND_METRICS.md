# Observability, Reporting & Quality Metrics

> **Objective:** Turn every test execution into actionable engineering telemetry — clear root-cause evidence on failure, zero leaked secrets in logs, and trendable KPIs for leadership.

---

## 1. Logging Architecture & Secret Redaction

### Current Implementation (`core/logger.py` + `core/http/event_hooks.py`)

- Every module obtains its logger via `get_logger(__name__)`, which:
  - Honors `QA_LOG_LEVEL` (default `INFO`).
  - Guards against duplicate `StreamHandler` attachment (preventing doubled log lines across pytest imports).
  - Sets `propagate = False` to avoid noisy root-logger duplication.
  - Formats messages through `SecretRedactingFormatter` using line format:
    ```text
    %(asctime)s | %(name)s | %(levelname)s | %(message)s
    ```
- HTTP traffic hooks (`log_request_event_hook`, `log_response_event_hook`) emit:
  - Outbound: `-> <METHOD> <URL>`
  - Inbound: `<- <STATUS> <REASON> from <URL> (<elapsed>ms)`
- Request/response bodies and headers are **never** logged by default, eliminating accidental PII or credential dumps.

### Structured JSON Logging Target (For Log Aggregators)

When shipping nightly or release-gate logs to ELK / OpenSearch / Cloud Logging / Datadog, emit single-line JSON records preserving the exact same redaction pass before serialization:

```json
{
  "timestamp": "2026-12-24T20:15:30.412Z",
  "level": "INFO",
  "logger": "HTTP_CLIENT",
  "qa_env": "staging",
  "run_id": "gh-1234567890",
  "app": "sample_app",
  "test_id": "TC-AUTH-001",
  "message": "<- 200 OK from https://staging.example.com/api/v1/health (42.3ms)",
  "duration_ms": 42.3
}
```

**Mandatory Correlation Fields:**
- `run_id`: GitHub Actions `GITHUB_RUN_ID` or local UUID.
- `qa_env`: Active `QA_ENV` (`local` / `dev` / `staging` / `preprod` / `prod`).
- `test_id` / `nodeid`: Maps HTTP traffic directly to a single pytest case.
- `trace_id`: Propagated `X-Request-ID` / W3C `traceparent` header when supported by the SUT so QA failures correlate directly with backend distributed traces.

---

## 2. Multi-Format Reporting Architecture

```mermaid
flowchart TD
    RUN["pytest Execution + run_ddt_audit.py"] --> JUNIT["reports/junit.xml<br/>(CI Summary &amp; Test Analytics)"]
    RUN --> ALLURE["allure-results/<br/>(Steps, Tags, Timings, Attachments)"]
    RUN --> DDT_OUT["reports/ddt/<br/>(test_results.csv + test_results.xlsx)"]
    RUN --> PW["reports/screenshots/ &amp; reports/traces/<br/>(Playwright Failure Evidence)"]

    ALLURE --> AL_HTML["Allure HTML Report<br/>(Trends, Categories, Retries, Timeline)"]
    DDT_OUT --> AUD["Compliance &amp; Stakeholder Sign-Off<br/>(Summary_Dashboard + Execution_Results)"]
    JUNIT --> DASH["Engineering KPI Dashboard<br/>(Pass Rate, MTTR, Flaky Rate)"]
```

| Format | Audience | Primary Value |
| :--- | :--- | :--- |
| **Allure HTML** | SDETs & Developers | Step-by-step `@allure.step` traces, failure categorization, duration timelines, history trends, embedded screenshots/traces |
| **Styled XLSX Audit Workbook** (`core/ddt/reporter.py`) | QA Leads, Product Managers, Auditors | Two-tab Excel report (`Summary_Dashboard` KPIs + category breakdown + defect list, and `Execution_Results` with Expected vs Actual diffs, UTC timestamp, `duration_ms`) |
| **JUnit XML** | CI Platforms & Trend Aggregators | Standardized pass/fail/skip/error counts and execution duration per test case |
| **CSV Results** | Scripts, BI tools, Git diff review | Machine-readable flat execution log matching the 21-column DDT schema |
| **Playwright Trace ZIP & PNG** | UI Engineers | Full DOM snapshots, network waterfall, console logs, and pixel-level failure state |

---

## 3. Flaky Test Tracking & Telemetry

Flaky tests destroy developer trust in CI quality gates. Track every intermittent test using these rules:

- **Detection Signal:** A test that fails and then passes on the same commit SHA (or alternates PASS/FAIL across 3 consecutive nightly runs without code changes).
- **Flaky Rate Formula:**

$$\text{Flaky Rate (\%)} = \frac{\text{Tests with Non-Deterministic Outcome in Window}}{\text{Total Distinct Executed Tests in Window}} \times 100$$

- **Target SLO:** **< 1.0%** flaky rate across the blocking PR & regression suites; **< 0.5%** for `@pytest.mark.smoke`.
- **Quarantine Tracking:** Decorate with `@pytest.mark.flaky` (see [`ADR-006`](../adr/ADR-006-flaky-test-quarantine-sla.md)). Every quarantined test must link an open defect issue and include an owner and expiry date (**5-business-day SLA**).
- **Root-Cause Taxonomy:** Tag closed flaky tickets as one of: `race-condition`, `async-ui-wait`, `shared-test-data`, `env-network-blip`, `clock-timezone`, or `real-product-bug`.

---

## 4. Enterprise QA KPI Dashboard Design

Track leading and lagging quality metrics weekly per onboarded application:

| KPI | Target / Healthy Band | Alert Threshold | Data Source |
| :--- | :--- | :--- | :--- |
| **PR Gate Duration (p95)** | **< 5 min** | > 8 min | GitHub Actions workflow timing |
| **PR First-Pass Green Rate** | **> 92%** | < 85% | GitHub Actions run history |
| **Core Offline Suite Pass Rate** | **100%** | < 100% | `reports/junit.xml` (`-m core`) |
| **Nightly Regression Pass Rate** | **100%, quarantined tests excluded** | Any failure | Allure history trend |
| **Flaky Test Count (`@flaky`)** | **≤ 1% of suite** | Any item > 5 business days old | `pytest --collect-only -m flaky` |
| **Mean Time to Repair (MTTR) Red Main** | **< 2 hours** | > 4 hours | CI red-to-green timestamp delta |
| **DDT Requirement Coverage** | **100% P0/P1 REQs mapped** | Unmapped P0 requirement | `manual_qa/rtm_template.csv` + CSV `req_id` column |
| **Defect Escape Rate (UAT/Prod)** | **< 2% of P0/P1 bugs** | > 5% | Issue tracker labels |
| **Security Findings (Critical/High)** | **0 open** | ≥ 1 Critical or High | Trivy / Semgrep / Gitleaks reports |

---

## 5. Playwright Trace, Screenshot & HAR Retention

`fixtures/playwright.py` enforces **evidence-on-failure-only** capture to balance deep debuggability with artifact storage costs and privacy:

| Artifact Type | Capture Trigger | Storage Path | CI Retention | Privacy Note |
| :--- | :--- | :--- | :--- | :--- |
| Full-page Screenshot (`.png`) | Test `rep_call.failed` & `PW_SCREENSHOT_ON_FAILURE=true` | `reports/screenshots/<test>.png` + Allure | 7–14 days | May display synthetic UI data; never run against real PII |
| Playwright Trace (`.zip`) | Test `rep_call.failed` & `PW_TRACE_ON_FAILURE=true` | `reports/traces/<test>.zip` + Allure | 7–14 days | Discard immediately on pass (`context.tracing.stop()` with no path) |
| Network HAR (optional opt-in) | Explicitly enabled per debug run (`record_har_path`) | `reports/har/<test>.har` | 3–7 days | **Disabled by default** because HAR files record auth headers and cookies |
| Local Cleanup | Developer workstation | `reports/` (gitignored) | Manual / overwritten | Run `rm -rf reports/ allure-results/` to reclaim disk |

### Inspecting a Downloaded Playwright Trace

```bash
playwright show-trace reports/traces/<failed_test_name>-trace.zip
```
