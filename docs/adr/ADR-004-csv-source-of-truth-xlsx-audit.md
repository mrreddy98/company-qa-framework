# ADR-004: CSV as Source of Truth, Styled XLSX as Audit Output

- **Status:** Accepted
- **Date:** 2026-12-24
- **Decision Makers:** `@company/qa-leads`, `@company/sdet-core`

## Context

Data-Driven Testing (DDT) suites often involve dozens or hundreds of boundary, equivalence-partition, negative, Unicode, injection, and business-rule scenarios. Stakeholders (QA Leads, PMs, Compliance Auditors) love color-coded Excel workbooks for reviewing coverage and execution outcomes, while software engineers need clean Git diffs, pull request reviews, mergeability, and preservation of raw characters (leading zeros, whitespace, formulas).

Storing `.xlsx` binary files as the primary source of truth in Git causes:
- Unreviewable binary diffs in pull requests.
- Impossible merge-conflict resolution when two engineers add test rows concurrently.
- Silent Excel auto-formatting bugs (stripping leading zeros, turning strings into dates, executing leading `=`/`+` formula characters).

## Decision

We enforce a strict separation between **input source of truth** and **audit output**:

1. **CSV is the ONLY committed source of truth** (UTF-8, stored under `apps/<app>/data/*.csv` or `examples/data/*.csv`).
   - Raw input strings (whitespace, Unicode, SQLi, XSS payloads) are preserved verbatim.
   - Expected columns (`expected_status`, `expected_total`, `expected_error`) are authored from the PRD/spec **before** execution — never copied blindly from SUT output.
2. **Styled Excel (`.xlsx`) is strictly a generated build artifact** produced by `core/ddt/reporter.py` (`write_input_xlsx` and `write_results_xlsx`) and ignored by Git (`reports/`).
   - Every cell is written with Excel text format (`number_format = "@"`), preserving leading zeros and raw strings safely.
   - Output workbooks follow the 2-tab audit standard:
     - `Summary_Dashboard` — KPIs, pass rate, category breakdown, failed-defect action list.
     - `Execution_Results` — Full Expected vs Actual matrix, exact `diff_notes`, UTC `executed_at`, and `duration_ms`.

## Consequences

### Positive
- **Clean, reviewable PRs:** Adding or editing a DDT case produces a crisp 1-line text diff in GitHub.
- **Zero merge pain:** Concurrent additions to CSV matrices merge cleanly.
- **Executive & audit delight:** Every CI run still uploads a polished, color-coded Excel workbook (`ddt-audit-reports` artifact) ready for sign-off.
- **Data integrity:** Text formatting (`@`) prevents silent Excel corruption of phone numbers, ZIP codes, SKUs, or injection strings.

### Negative / Trade-offs
- Non-technical reviewers who prefer editing in Excel must export back to UTF-8 CSV (or submit edits via GitHub web CSV editor) before opening a PR.
- Extra step (`scripts/run_ddt_audit.py`) required in CI (takes < 2 seconds locally and in CI).

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **Commit `.xlsx` binaries directly as test inputs** | Unreviewable binary diffs, painful merge conflicts, risk of silent type coercion by spreadsheet editors. |
| **JSON/YAML test case files only** | Harder for manual QA and product stakeholders to scan/audit tabular matrices with 20+ columns compared to CSV/XLSX. |
| **External Test Management SaaS as sole source** | Violates zero-external-dependency guarantee and breaks PR-coupled versioning of tests with contracts. |
