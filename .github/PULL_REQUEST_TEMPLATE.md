## Summary
<!-- What changed, and why? -->

- **Ticket:** `Fixes #`
- **Area:** `[rulebook / recipes/<id> / core / scripts / ci / docs / manual_qa]`
- **Risk:** `Low` | `Medium` | `High`
  <!-- Medium or High: link a feature test plan. -->

## Evidence
<!-- Tick what you ran. Paste the result or a link. Remove secrets and personal data. -->
- [ ] `ruff check . && ruff format --check .`
- [ ] `pytest`
- [ ] Recipe changed: its example and `qa.py gate` ran, on version: `[ ]`
- [ ] Checked by hand: `[steps and environment]`

> `[Result or links]`

## Checklist
- [ ] New behaviour or fixed bug has a test that failed before the change
- [ ] No fixed waits, no shared test data
- [ ] No P0 or P1 test is skipped or quarantined; any other `[flaky]` test is in `quarantine.json`
- [ ] No secrets, real people, or company applications
- [ ] `verified` and `versions.tested` list only what really ran
- [ ] `CHANGELOG.md` updated if users will notice

## Effect on apps
<!-- Could an app that passes today fail after this? Say how to upgrade or go back. Otherwise write "None". -->
None

## For the reviewer
[Code review standards](https://github.com/mrreddy98/company-qa-framework/blob/main/docs/onboarding/CODE_REVIEW_STANDARDS.md)
