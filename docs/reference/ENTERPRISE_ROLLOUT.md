# Enterprise rollout

How to bring many apps, old and new, under the same gates without stopping delivery.

**What is fixed:** the categories and gate values in the [rulebook](../../rulebook/rulebook.yaml). **What each team chooses:** language, version, libraries, test tools and Git host. See the [contract](../../rulebook/CONTRACT.md).

## 1. Sort apps by risk

Take the highest row that is true.

| Tier | True if | Adopt | First goal |
| :---: | :--- | :--- | :--- |
| **1** | Handles money, health or personal data, or its outage stops the business | First, with help from a senior | All P0 journeys tested, security checklist done |
| **2** | Customers or many staff use it daily | Second | P0 journeys tested, coverage rising |
| **3** | Internal, few users, easy workaround | Last | Plan run, `static`, `unit` and `security` in CI |

Pilot with **one app per language** before the wider rollout. Fix the recipe, not each app. New apps start with the full gate from day one, whatever their tier.

## 2. Bring in an existing app without blocking it

The gate is never lowered. You decide **when it starts to block**.

| Stage | Example timing | CI behaviour | Leave this stage when |
| :--- | :--- | :--- | :--- |
| **See** | Weeks 1–2 | `qa.py gate` runs and reports. Its job is not a required check | Reports arrive on every pull request |
| **Hold** | Weeks 3–6 | The gate is required, without total coverage. Reviewers ask for tests on every **changed** line | Every P0 journey has a `[P0]` test |
| **Climb** | Until the agreed date | As Hold, plus total coverage may not fall | Total coverage and all required categories meet the rulebook |
| **Enforce** | From then on | The full gate is required, with `--app . --stage …` and `--coverage …` | – |

The command for Hold and Climb. The reason is printed in every report, so nobody forgets it:

```bash
python "$QA_HOME/scripts/qa.py" gate --junit "reports/junit/*.xml" \
  --no-coverage "existing app; coverage is climbing, full gate from 2027-06-30"
```

**The ratchet:** write today's coverage in a file in the app, for example 22%. CI fails if a new run is lower; when it is higher, update the file. This is a small check in your own pipeline; `qa.py` does not do it for you. Coverage rises with normal work, and nobody has to stop for a month to test old code.

Optional: a tool that measures only the changed lines, such as [diff-cover](https://pypi.org/project/diff-cover/), can do the reviewer's part.

For old code, do not chase the percentage. Test P0 journeys through the API or UI first. Then add unit tests wherever you change something.

Agree the Enforce date in writing at the start. "See" without an end date becomes permanent.

## 3. Waivers

A waiver skips one **category** for a limited time. It never excuses a failing test. It lives in the app's `qa.yaml`, so every reviewer sees it. An expired waiver counts as a gap.

```yaml
waivers:
  visual: {reason: redesign in progress, approved_by: qa-lead, expires: 2027-03-31}
```

| Request | Approved by | Suggested limit |
| :--- | :--- | :--- |
| Recommended category | QA lead | 90 days |
| Required category, tier 2 or 3 | QA lead and engineering manager | 60 days |
| Required category, tier 1 | The above, and a director | 30 days |
| Security category or finding | Security owner; see the [exception process](../../non_functional/security/README.md#3-waiver--exception-process) | 30 days |
| A failing P0 test | Nobody. Fix it or roll back | – |

- The person who asks never approves.
- Renew once. A second renewal means the plan is wrong; escalate it.
- Do not waive `unit` because coverage is low. That hides the problem. Use the stages above.
- Protect `qa.yaml` with a code owner rule, so a waiver cannot be merged without the approver.

## 4. Evidence to keep

For each release, store one bundle named after the tag:

- [ ] Commit SHA, tag, and version of this framework
- [ ] JUnit XML, coverage file and gate output from that commit
- [ ] Security scan reports and the SBOM
- [ ] Signed [checklists](../departments/README.md#every-category-its-owner-and-its-checklist) and [UAT form](../../manual_qa/uat_signoff_template.md)
- [ ] `qa.yaml` with the waivers at that time
- [ ] Go/no-go decision: who, when, conditions

Keep it as long as the [test data policy](../qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md) says, or longer if your auditor needs it. CI storage expires, so copy release bundles to permanent storage. Remove secrets and personal data first.

## 5. Branch protection and release tags

Every Git host has these settings, under different names. Set them on the default branch:

- [ ] No direct pushes; changes arrive by pull or merge request
- [ ] At least one approval, not from the author; new commits cancel old approvals
- [ ] The gate job is a required check once the app reaches Enforce
- [ ] Code owners must approve `qa.yaml`, CI files and gate settings
- [ ] No force push or deletion; administrators are not exempt

For releases: tag `vMAJOR.MINOR.PATCH` on a commit that passed the gate, protect `v*` tags so they cannot be moved, and build once from the tag. CI files for each host are in [ci/](../../ci/README.md).

## 6. Versions of this framework

The framework follows [Semantic Versioning](https://semver.org/). Changes are listed in the [changelog](../../CHANGELOG.md).

| Change | Version | Example |
| :--- | :--- | :--- |
| A passing app could now fail, or must edit files | Major | Stricter gate, new required category, renamed field |
| Something new that nobody has to use | Minor | New recipe, new checklist |
| A fix with no new demands | Patch | Typo, wrong command in a recipe |

**Pin it.** Apps use a tag or full commit SHA, never `main`. Otherwise a change here can break fifty builds on one morning.

```bash
git clone --depth 1 --branch <tag> <framework-repo-url> .qa
python .qa/scripts/qa.py plan .
```

**Upgrade** in a normal pull request: read the changelog, change the pin, look at the gate result, merge. Suggested pace: patch and minor versions within a quarter, major versions within two.

**Remove things slowly:** announce it under "Deprecated" in the changelog and say what to use instead. Keep it working for at least one minor version and 90 days. Remove it only in a major version.

## 7. Is it working?

Look at these monthly, per tier. Definitions are in [release KPIs](../qa_strategy/RELEASE_READINESS_AND_KPIS.md#3-executive-qa--sdet-kpis).

- Apps in each stage, and apps past their Enforce date
- Open and expired waivers
- Bugs that reached production, and the category that should have caught them

Do not rank teams by coverage. People will write tests that check nothing.
