# ADR-001: Standalone QA Monorepo

- **Status:** Partly superseded by [ADR-007](ADR-007-rulebook-and-recipes.md) (where tests live)
- **Date:** 2026-12-24
- **Decision Makers:** `@company/platform-arch`, `@company/qa-leads`, `@company/sdet-core`

## Context

As the company grows from one product to multiple web services, APIs, and internal platforms, teams face a recurring structural choice:
1. Embed end-to-end, API contract, DDT, and non-functional suites inside each product repository separately (multi-repo duplication).
2. Centralize company-wide QA automation in a standalone QA monorepo decoupled from product source code.

When QA suites are scattered across product repositories, every squad rebuilds HTTP clients, auth helpers, secret redaction, Excel audit exporters, Playwright trace hooks, and CI templates independently. Quality standards drift, cross-app end-to-end journeys have no natural home, and upgrading shared tooling requires touching dozens of repositories.

## Decision

We adopt a **standalone, application-agnostic QA monorepo** (`company-qa-framework`) containing zero product source code and zero production database drivers.

- Shared, reusable plumbing lives in `core/` and `fixtures/`.
- Each application under test owns an isolated adapter and test namespace under `apps/<app_name>/` (scaffolded from `apps/_template/`).
- Product repositories trigger targeted suites in this repo via CI dispatch, container tags, or deployed environment URLs.
- Unit tests remain **inside** each product repository next to the source code they exercise.

## Consequences

### Positive
- **Write once, reuse everywhere:** Auth, logging, JSON Schema validation, DDT reporting, and Playwright trace hooks are maintained in one place.
- **True black-box testing:** Tests cannot accidentally couple to private internal functions or database tables.
- **Unified governance & auditability:** Single set of quality gates, SBOM, CODEOWNERS, and Excel/Allure reporting formats across the organization.
- **Natural home for cross-app journeys:** Multi-service workflows can reuse typed clients from the repo without cross-repo package publishing.

### Negative / Trade-offs
- Requires clear `CODEOWNERS` discipline so app squads own `apps/<app>/` without bottlenecking on `@company/sdet-core`.
- Product PRs that change an API contract require coordinating a corresponding test PR (mitigated by contract testing and versioned routes).
- Repository permissions must be managed carefully since one repo houses test harnesses for multiple services (mitigated by environment-scoped secrets and zero prod credentials in repo).

## Alternatives Considered

| Alternative | Why Rejected |
| :--- | :--- |
| **Per-repo copy-pasted QA suites** | High maintenance drift, duplicated security bugs (e.g., unredacted logging), inconsistent reporting for audits. |
| **Shared internal Python package (`company-qa-core`) imported by product repos** | Adds release/version-skew overhead across dozens of repos; still leaves cross-app E2E suites and unified dashboards homeless. May be revisited only if repo scale exceeds 50+ squads. |
| **Single company-wide source + QA monorepo** | Excessive blast radius, repo size, and permissions coupling across unrelated product teams. |
