# Exploratory Testing Charter (45–60 min Time-Box)

- **Application / Feature:** `[App / Module]`
- **Tester / Date:** `[Name / YYYY-MM-DD]`
- **Mission:** Explore `[feature]` using `[boundary inputs / concurrency / offline mode / role switching]` to discover `[unexpected failure modes]`.

## High-Yield Probes
- Double-click submit / rapid retry after timeout (idempotency).
- Empty, whitespace-only, very long, Unicode/emoji, SQLi/XSS inputs.
- Switch user role mid-session or replay a revoked token.
- Mobile viewport (390×844) horizontal overflow & keyboard navigation.
- Network throttling / offline reload behavior.

## Notes & Findings
| Time | Observation / Probe | Result | Bug Issue # |
| :--- | :--- | :--- | :--- |
| `00:10` |  |  |  |

## Candidates to Promote to Automation
- [ ] List any repeatable bug/edge case worth adding to `apps/<app>/tests/`.
