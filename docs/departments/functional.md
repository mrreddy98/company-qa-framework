# Functional QA

**Mission:** find the problems nobody wrote a test for, before users do.

**Owns:** `exploratory`. Also helps write acceptance criteria, before code exists.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Back button in the middle of a flow, two tabs open, refresh after submit, session expiry on a half-filled form |
| PWA | The same flows, offline and just after an update |
| Mobile | The same flows with a call, rotation or app switch in the middle |
| API | Call order nobody planned: cancel before pay, pay twice, update a deleted item |

Use the [exploratory charter](../../manual_qa/exploratory_charter.md), and the [languages and regions checklist](../../manual_qa/i18n_l10n_checklist.md) when you support more than one locale.

## What a senior sees that juniors miss

- **The state after the error.** The error message is right, but was the stock already reserved?
- **Missing requirements.** "Discount applies over 500." Is 500.00 itself included? Ask before coding; it costs one message.
- **What the screen does not show:** the email, the invoice, the audit row, the report next morning.
- **Clusters.** One bug in rounding means looking at every other place that rounds.
- **"Works" is not "makes sense".** A flow can match the ticket and still confuse a user.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Acceptance criteria, a deployed build, test accounts per role, list of recent changes | Completed charter, bug reports with evidence, list of checks worth automating |

## Exit criteria

- [ ] Every changed high-risk area had one timed session (45–60 minutes).
- [ ] No open P0 or P1 from those sessions.
- [ ] Open questions are answered by the product owner, in writing.

## Handoffs

- To [automation](automation.md): any bug that can be repeated becomes a test.
- To [release](release.md): the debrief with a confidence level and one line of reasoning.
- From [automation](automation.md): a green build. Do not explore a build that fails its smoke test.
