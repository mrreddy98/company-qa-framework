# Manual Test Case Template

| Field | Value | Meta | Value |
| :--- | :--- | :--- | :--- |
| **Test ID** | `TC-001` | **Priority / Severity** | `P0 (Blocker) / S1` |
| **Title** | User login with valid credentials | **Category / Suite** | Smoke / Auth |
| **Requirement ID** | `REQ-AUTH-01` | **Test Technique** | Positive / EP / BVA / Security |
| **Environment** | Chrome latest / Staging | **Automatable?** | Yes / No (at which level: unit, API, e2e) |
| **Preconditions & TDM** | Active synthetic `@example.com` test user exists in staging DB (Zero Real PII); browser cache cleared. | **Owner** | `[Name / @handle]` |

### Test Data (Synthetic Only)
- **Email / Username:** `[made-up account]`
- **Input Parameters:** `[boundary / negative / payload values]`

### Steps
1. Navigate to `/login`.
2. Enter valid synthetic email and password.
3. Click **Sign in**.

### Expected Result
- HTTP 200; session/JWT issued.
- Redirected to dashboard with user name visible.

### Execution Record
- **Actual Result:** `[Fill during execution]`
- **Status:** `PASS / FAIL / BLOCKED / N/A`
- **Build / Commit SHA:** `[vX.Y.Z / sha]`
- **Executed By / Date (UTC):** `[Name / YYYY-MM-DD HH:MMZ]`
- **Evidence (Secrets/PII Redacted):** `[Screenshot / Trace / Redacted curl / Linked Bug Issue #]`
