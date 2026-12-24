# UAT Acceptance & Go / No-Go Sign-Off Form

*Completed by Product / Business Stakeholders prior to production release.*

---

## 1. Release Identification

| Field | Value |
| :--- | :--- |
| **Application / System** | `[App Name]` |
| **Release Version / Tag** | `[vX.Y.Z]` |
| **Git Commit SHA / Build ID** | `[sha / build #]` |
| **Staging / UAT Environment** | `[URL]` |
| **UAT Window (UTC)** | `[YYYY-MM-DD to YYYY-MM-DD]` |
| **Target Production Release (UTC)** | `[YYYY-MM-DD HH:MMZ]` |
| **QA Lead / Coordinator** | `[Name / @handle]` |
| **Product Owner / Business Approver** | `[Name / @handle]` |

---

## 2. Business Acceptance Scenario Summary

| Scenario ID | Linked REQ | Business Workflow / Acceptance Criterion | Role Tested | Status (`PASS / FAIL / BLOCKED / WAIVED`) | Tester | Evidence / Defect # |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| `UAT-01` | `REQ-001` | `[Core end-to-end happy path]` | `[Standard User]` | `[ ]` | `[Name]` | `[Link]` |
| `UAT-02` | `REQ-002` | `[Key admin / approval / RBAC flow]` | `[Admin]` | `[ ]` | `[Name]` | `[Link]` |
| `UAT-03` | `REQ-003` | `[Error recovery / boundary / validation message]` | `[Standard User]` | `[ ]` | `[Name]` | `[Link]` |
| `UAT-04` | `REQ-004` | `[Reporting / export / notification accuracy]` | `[Analyst]` | `[ ]` | `[Name]` | `[Link]` |
| `UAT-05` | `REQ-005` | `[Accessibility / mobile viewport usability check]` | `[Guest / User]` | `[ ]` | `[Name]` | `[Link]` |

**Summary Counts:** Total: `[N]` | Pass: `[N]` | Fail: `[N]` | Blocked: `[N]` | Waived: `[N]`

---

## 3. Open Defects & Waiver Disposition

| Defect Issue # | Priority | Summary | Customer Impact | Workaround | Target Fix Release | Waiver Approver |
| :--- | :---: | :--- | :--- | :--- | :---: | :--- |
| `[#123]` | `P1` | `[Example — delete if none]` | `[Scope]` | `[Workaround]` | `[vX.Y.Z+1]` | `[Director/VP]` |
| `[#124]` | `P2` | `[Known minor issue]` | `[Minimal]` | `[Workaround]` | `[Next Sprint]` | `PM/PO` |

- [ ] Confirmed: **ZERO open P0 (Blocker) defects.**
- [ ] Confirmed: Every open P1 defect has a **written waiver** from Engineering/Product Director + verified workaround.
- [ ] Confirmed: All deferred P2/P3 defects are documented in customer-facing or internal release notes.

---

## 4. Operational & Compliance Readiness Confirmation

- [ ] **Automated Gates:** PR, Merge, Nightly, Security (SAST/SCA/DAST), and Performance gates meet [`RELEASE_READINESS_AND_KPIS.md`](../docs/qa_strategy/RELEASE_READINESS_AND_KPIS.md).
- [ ] **Data Privacy / Zero PII:** UAT executed strictly with synthetic/approved masked data (`TEST_DATA_MANAGEMENT_POLICY.md`).
- [ ] **Accessibility:** Manual WCAG 2.2 AA checklist completed for changed UI flows (`accessibility_manual_checklist.md`).
- [ ] **Support & Runbooks:** Customer Support / Ops briefed on user-facing changes, FAQs, and known limitations.
- [ ] **Monitoring & Rollback:** Production dashboards/alerts verified; rollback procedure tested (`< 15 min` recovery).
- [ ] **Documentation / Training:** Release notes and user help guides updated.

---

## 5. Final Release Decision

Select **one** decision:

- [ ] **GO** — Release approved for production deployment as scheduled.
- [ ] **CONDITIONAL GO** — Release approved subject to completion of conditions listed below prior to rollout.
- [ ] **NO-GO** — Release blocked. Re-test / remediation required before next Go/No-Go review.

**Conditions / Rationale / Notes:**
> `[Enter conditions, time-bound actions, monitoring focus areas, or blocking reasons]`

---

## 6. Formal Sign-Off

| Role | Name | Decision (`GO / CONDITIONAL / NO-GO`) | Date (UTC) | Signature / Handle |
| :--- | :--- | :---: | :---: | :--- |
| **Product Owner / Business Lead** *(Accountable)* | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **QA Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Engineering Manager / Lead** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **DevOps / SRE / Release Manager** | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
| **Security / Compliance** *(if applicable)* | `[Name]` | `[ ]` | `[YYYY-MM-DD]` | `@handle` |
