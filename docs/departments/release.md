# Release and quality governance

**Mission:** turn test results into a clear yes or no, with evidence anyone can check later.

**Owns:** `uat`, the gate values in the [rulebook](../../rulebook/rulebook.yaml), waivers and the go/no-go decision.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Same build in staging and production; read-only smoke test after deploy; rollback works |
| PWA | Users with the old service worker get the new version |
| Mobile | Store readiness, staged rollout, minimum supported version, off switch |
| API | Migration order, old clients still work, dashboards and alerts are live |

Business users sign the [UAT form](../../manual_qa/uat_signoff_template.md). Stage by stage steps are in the [entry and exit checklist](../../manual_qa/entry_exit_checklist.md). The scorecard is in [release readiness](../qa_strategy/RELEASE_READINESS_AND_KPIS.md).

## What a senior sees that juniors miss

- **Test the thing you ship.** Rebuilding after testing means you tested something else. Build once and promote it.
- **A green build with no tests.** Check the count. This is why the rulebook has `min_tests`.
- **Waivers that never end.** Each needs an owner, a reason and an expiry date.
- **Rollback nobody tried.** A database change may make it impossible. Rehearse it.
- **UAT is not bug hunting.** If business users find basic bugs, an earlier stage failed.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Gate result, checklists, open bugs, waivers, rollback plan | Go/no-go record, release notes, evidence bundle for the tag |

## Exit criteria

- [ ] `qa.py gate` passed on the exact commit being released.
- [ ] Required checklists are signed by someone other than the author.
- [ ] Every waiver is approved and in date.
- [ ] Rollback was rehearsed; someone is named to watch the release.

## Handoffs

- From every department: evidence, not opinions.
- To operations: what changed, what to watch, how to undo it.
- Back to every department: each escaped bug, with the question "which category should have caught this?"

Rolling the framework out across many apps: [enterprise rollout](../reference/ENTERPRISE_ROLLOUT.md).
