# Entry and Exit Checklist

One section per stage. Tick it in the pull request, ticket or release record. The gate checks most limits for you; their values are in [`rulebook.yaml`](../rulebook/rulebook.yaml). Reasons and scorecard: [release readiness](../docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md).

| Release or PR | Commit | Environment | Date (UTC) | Checked by |
| :--- | :--- | :--- | :--- | :--- |
| `[PR # / vX.Y.Z]` | `[sha]` | `[local / dev / staging / prod]` | `[YYYY-MM-DD HH:MMZ]` | `@handle` |

---

## 1. Pull request (`local` or CI)

**Start when**
- [ ] Ticket is linked and the pull request template is filled in
- [ ] Branch is up to date
- [ ] Medium or high risk: feature test plan is linked

**Done when**
- [ ] `qa.py run . --env local --stage pr` and `qa.py gate` pass
- [ ] New or changed behaviour has a test at the lowest level that can catch a bug
- [ ] No new critical or high security finding; no secret or real personal data
- [ ] A colleague approved

---

## 2. Merge (`dev`)

**Start when**
- [ ] Section 1 is done and `dev` is healthy

**Done when**
- [ ] `merge` stage and gate pass
- [ ] Reports are stored with the CI run

---

## 3. Nightly (`staging`)

**Start when**
- [ ] The latest main build is deployed, with settings like production
- [ ] Made-up test data is fresh; old test data is removed

**Done when**
- [ ] `nightly` stage and gate pass
- [ ] Response times meet their targets and are at most 10% slower than the last release
- [ ] Security scan of the running app shows no new critical or high finding
- [ ] Quarantined tests were looked at; none is past its date

---

## 4. Release (`staging`)

**Start when**
- [ ] The release build is made once and will be the one that ships
- [ ] Staging runs that build, with the same feature flags as production
- [ ] Database changes were rehearsed on production-like volume

**Done when**
- [ ] `release` stage and gate pass on the release commit
- [ ] **No open P0.** No open P1, or a written director waiver with a workaround
- [ ] Every P0 and P1 requirement is covered and passing ([RTM](rtm_template.csv))
- [ ] [Exploratory session](exploratory_charter.md) done
- [ ] [Checklists for the app type](../docs/departments/README.md#every-category-its-owner-and-its-checklist) done, by someone other than the author
- [ ] [UAT](uat_signoff_template.md) signed
- [ ] Known limits are in the release notes
- [ ] Alerts are live; rollback was tried and takes under 15 minutes
- [ ] Go/no-go is recorded

---

## 5. After every production deploy (`prod`)

- [ ] A named person is watching and can roll back
- [ ] Read-only smoke test passes: `qa.py run . --env prod`
- [ ] Errors and response times stay normal for 30 minutes
- [ ] If not: roll back first, then investigate

---

## Hotfix for a P0 in production

Faster, but never without a review or the security checks.

- [ ] Smallest possible change
- [ ] A test repeats the incident: it failed before the fix and passes now
- [ ] `pr` stage and gate pass; the affected flow was checked on `staging`
- [ ] A second person approved
- [ ] Section 5 is done
- [ ] Review without blame is planned within 48 hours
