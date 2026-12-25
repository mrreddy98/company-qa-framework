# Reports, Logs and Evidence

Goal: when a test fails, a developer finds the cause without running it again.

---

## 1. Reports

| Report | Written by | Used for |
| :--- | :--- | :--- |
| **JUnit XML** | Every stack | Read by the gate |
| **Coverage**: lcov, Cobertura or JaCoCo | Every stack | Read by the gate |
| **Gate summary** | `qa.py gate --markdown FILE --json FILE` | Pull request comment; trends |
| Allure results | Our Python suites, optional | Steps, attachments, history |
| Excel and CSV audit | `core/ddt/reporter.py`, optional | Data-driven results for business readers |

Save the JSON of each run on the main branch if you want trends. It is one flat record per run.

---

## 2. Logs

Whatever the language, each log line of a test run should let you answer: which run, which environment, which test, which request?

| Field | Example |
| :--- | :--- |
| Run | CI run number |
| Environment | `QA_ENV` |
| Test | Test name |
| Request | `X-Request-ID` or `traceparent`, sent by the test and found again in the server log |

Never log passwords, tokens, request bodies or personal data.

Our Python helpers do part of this: `get_logger()` hides known secret patterns and can write JSON lines (see [`core/logger.py`](../../core/logger.py)). The HTTP client logs only method, address, status and time.

---

## 3. Numbers to watch

Definitions and targets are in one place: [release KPIs](../qa_strategy/RELEASE_READINESS_AND_KPIS.md#3-executive-qa--sdet-kpis). Limits for unstable tests: [flakiness governance](../qa_strategy/FLAKINESS_GOVERNANCE.md).

A useful first dashboard has four lines per app: gate result on the main branch, coverage, quarantined tests, and time from push to result.

---

## 4. Evidence from failed UI tests

Capture on failure only. It saves space and limits personal data.

| Evidence | Keep | Watch out |
| :--- | :--- | :--- |
| Screenshot | 7–14 days | Shows screen data |
| Playwright trace or video | 7–14 days | Contains page content and requests |
| HAR file | Off by default; 3–7 days if needed | Contains cookies and login headers |

In our Python setup, `PW_SCREENSHOT_ON_FAILURE` and `PW_TRACE_ON_FAILURE` control this. Files go to `reports/`, which Git ignores.

Open a trace: `playwright show-trace <file>.zip` (Python) or `npx playwright show-trace <file>.zip` (Node).
