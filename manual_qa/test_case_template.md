# Manual Test Case Template

| Field | Value | Meta | Value |
| :--- | :--- | :--- | :--- |
| **Test ID** | `TC-001` | **Priority** | `P0 (Blocker)` |
| **Title** | User login with valid credentials | **Category / Suite** | Smoke / Auth |
| **Requirement ID** | `REQ-AUTH-01` | **Environment** | Chrome latest / Staging |
| **Preconditions** | Active synthetic test user exists in staging DB; browser cache cleared. | **Automatable?** | Yes (Playwright POM) |

### Steps
1. Navigate to `/login`.
2. Enter valid synthetic email and password.
3. Click **Sign in**.

### Expected Result
- HTTP 200; session/JWT issued.
- Redirected to dashboard with user name visible.

### Execution Record
- **Actual Result:** `[Fill during execution]`
- **Status:** `PASS / FAIL / BLOCKED`
- **Executed By / Date (UTC):** `[Name / YYYY-MM-DD HH:MMZ]`
- **Evidence:** `[Screenshot / Playwright Trace / Redacted curl / Linked Bug Issue #]`
