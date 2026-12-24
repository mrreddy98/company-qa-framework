# Exploratory Testing Charter (45–60 min Time-Box)

| Field | Value |
| :--- | :--- |
| **Application / Feature** | `[App / Module]` |
| **Build / SHA & Environment** | `[vX.Y.Z / sha — Staging]` |
| **Tester / Date (UTC)** | `[Name / YYYY-MM-DD]` |
| **Time-Box / Actual Duration** | `45–60 min / [Actual min]` |
| **Risk Area / Linked REQ** | `[REQ-XXX — Auth / Payments / Data Integrity / UI]` |
| **Out-of-Scope** | `[Explicitly excluded areas]` |

**Mission:** Explore `[feature]` using `[boundary inputs / concurrency / offline mode / role switching]` to discover `[unexpected failure modes]`.

## High-Yield Probes
- Double-click submit / rapid retry after timeout (idempotency).
- Empty, whitespace-only, very long, Unicode/emoji/RTL, SQLi/XSS inputs.
- Switch user role mid-session or replay a revoked token (RBAC/IDOR).
- Mobile viewport (390×844) horizontal overflow, zoom 200%, & keyboard navigation.
- Network throttling / offline reload behavior.
- Refresh / Back-Forward browser buttons mid-workflow.

## Notes & Findings
| Time | Observation / Probe | Result (`OK / ISSUE / QUESTION`) | Bug Issue # |
| :--- | :--- | :---: | :--- |
| `00:10` |  |  |  |

## Session Debrief (SBTM Breakdown)
- **Bug Investigation vs. Feature Exploration vs. Setup:** `[e.g., 20% / 70% / 10%]`
- **Overall Confidence Assessment:** `High / Medium / Low — [1-line rationale]`
- **Open Questions for PM / Dev:** `[List ambiguities or UX concerns]`

## Candidates to Promote to Automation
- [ ] List any repeatable bug/edge case worth adding to the app's own tests, at the lowest level that can catch it.
