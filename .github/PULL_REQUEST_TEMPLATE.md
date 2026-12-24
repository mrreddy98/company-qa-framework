## Summary
<!-- Briefly describe what changed and why. -->

- **Linked Issue / Ticket:** `Fixes #` / `Refs #`
- **Requirement / RTM Link:** `REQ-XXX` (link updated `rtm_template.csv` or tracker row if applicable)
- **Affected App / Module:** `[core / apps/<app> / manual_qa / docs / ci]`

## Change Type & Risk Level
- **Type:** `feat` | `fix` | `test` | `refactor` | `perf` | `security` | `docs` | `ci` | `chore`
- **Risk Level:** `Low` | `Medium` | `High` | `Critical`
  <!-- Medium/High/Critical changes should link a Feature Test Plan issue. -->
- **Feature Test Plan (if Medium+):** `[#issue or N/A]`

## Test Evidence
<!-- Check all executed and attach CI links, concise summaries, or screenshots. -->
- [ ] Lint & Format (`ruff check .`)
- [ ] Unit / Core Self-Tests (`pytest -m "core or example"` / `make test-core`)
- [ ] API / Contract / Schema Tests (`make test-api`)
- [ ] Data-Driven Tests (`make test-ddt` / `make ddt-audit` XLSX diff)
- [ ] Playwright E2E Smoke (`make test-smoke`)
- [ ] Manual / Exploratory Verification (steps + env + screenshots/trace)
- [ ] Non-Functional (Security / Load / WCAG 2.2 AA a11y — if applicable)

**Evidence / Artifact Links (Allure, JUnit, Trace Zip, Screenshots — redact secrets!):**
> `[Paste links or concise test output summary]`

## Quality, Security, PII & Flakiness Checkboxes
- [ ] Tests live at the **lowest effective pyramid layer** (65% unit / 25% API+DDT / 10% E2E)
- [ ] Zero blind sleeps (`time.sleep` / `wait_for_timeout`), zero shared mutable state, zero brittle CSS/XPath selectors
- [ ] Any quarantined intermittent test uses `@pytest.mark.flaky` with an open `flaky_test.md` ticket (5-day SLA)
- [ ] **Zero Real PII & Zero Secrets:** No `.env`, real emails, tokens, passwords, or API keys committed or logged
- [ ] Seeded deterministic data (`TestDataFactory`) and `Decimal` `ROUND_HALF_UP` used where applicable
- [ ] Documentation / RTM / `pytest.ini` markers updated if behavior or structure changed
- [ ] Breaking changes / DB migrations / rollback steps noted below (or `N/A`)

## Rollback / Migration Notes
<!-- Describe rollback plan, feature flag, or write N/A. -->
N/A

## Reviewer Checklist
- [ ] Acceptance criteria & edge cases (EP/BVA/negative/auth) adequately verified
- [ ] No unaddressed Critical/High Semgrep or Trivy findings
- [ ] Safe to merge under stage exit criteria (`docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md`)
