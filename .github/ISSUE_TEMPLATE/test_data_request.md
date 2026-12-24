---
name: Test Data Request
about: Request synthetic or approved masked test data while enforcing the Zero-PII TDM policy
title: "[TDM] "
labels: ["qa", "test-data"]
---

> **Policy:** See [`docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md`](../../docs/qa_strategy/TEST_DATA_MANAGEMENT_POLICY.md). **NEVER paste real PII, production credentials, tokens, or customer data into this ticket.**

### Request Details
- **Application / Team:** `[App Name / Squad]`
- **Environment Target:** `Local / Ephemeral PR / QA Integration / Staging / Load` *(Production prohibited)*
- **Requester / Owner:** `@github-handle`
- **Needed By (UTC):** `YYYY-MM-DD`
- **Linked Requirement / Test Suite:** `REQ-XXX / apps/<app>/tests/...`

### Data Type & Classification
- **Generation Approach (check one):**
  - [ ] **Synthetic Generation (Default — preferred)** via `TestDataFactory` / scripted fixture
  - [ ] **Approved Masked Subset (Exception — requires Security/DPO approval below)**
- **Data Classification:** `Public / Internal / Confidential (vault only)` — *(Restricted/Real PII prohibited)*
- **Entities / Volume Needed:** `[e.g., 50 synthetic users across 3 RBAC roles, 200 catalog records]`
- **Seed / Determinism Requirement:** `[e.g., seed=20261224, exact Decimal ROUND_HALF_UP]`
- **Namespacing Prefix:** `[e.g., unique_run_tag("qa_load")]`

### Edge Cases / Distributions Required
- [ ] Boundary values (`min-1, min, min+1, max-1, max, max+1`)
- [ ] Null / empty / whitespace (`__NULL__`, `__EMPTY__`)
- [ ] Unicode / emoji / i18n / RTL strings
- [ ] Multi-role / multi-tenant isolation (for IDOR/RBAC testing)
- [ ] High-cardinality skew (for perf/load tests only)

### Retention, Cleanup & Zero-PII Attestation
- **Requested TTL:** `24–72h (ephemeral)` / `30 days (synthetic staging)` / `14 days max (masked exception)`
- **Automated Cleanup Mechanism:** `[Fixture teardown / nightly cron / ephemeral env destroy]`
- **Delivery Method (NO secrets in Git/tickets):** `[Git CSV/XLSX for synthetic | CI Secret Manager / vault path for creds]`
- [ ] **Attestation:** Confirmed zero real PII, PCI, PHI, or live production secrets will be stored in code, spreadsheets, or logs.

### Security / DPO Sign-Off *(Required ONLY for Masked Subset Exceptions)*
- **Business Justification (why synthetic cannot suffice):** `[Explanation]`
- **Masking/Tokenization Method:** `[Format-preserving tokenization / nulling free-text / date shift]`
- **Security / DPO Approver:** `@handle` — Date: `YYYY-MM-DD`
