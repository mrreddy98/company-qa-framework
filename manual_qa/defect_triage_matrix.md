# Defect Triage Matrix (Quick-Reference Cheat Sheet)

*Companion to [`docs/qa_strategy/DEFECT_LIFECYCLE_AND_SLA.md`](../docs/qa_strategy/DEFECT_LIFECYCLE_AND_SLA.md). Use during triage meetings to align Severity, Priority, SLA, and Release Impact in under 60 seconds.*

---

## 1. Severity × Priority Decision Grid

| Priority | Severity | Definition | Concrete Examples (Web / API / Security / A11y) | Target Fix SLA | Release Gate |
| :---: | :---: | :--- | :--- | :---: | :--- |
| **P0** | **S1 (Blocker)** | Complete outage, data loss/corruption, security/PII breach, core revenue/auth flow dead, **zero workaround** | • App crashes / HTTP 500 on login or homepage<br>• Auth bypass / IDOR exposing another tenant's data<br>• Double-charge or decimal rounding corruption in checkout<br>• Live secret/real PII exposed in API response or logs | Ack `≤ 15m`<br>Fix `≤ 4h`<br>Verify `≤ 1h` | **Hard Blocker** (0 open allowed) |
| **P1** | **S2 (Major)** | Major feature broken or severely degraded, painful workaround, broken RBAC, or urgent S1 business impact | • Export/report returns wrong totals or times out<br>• Valid discount/promo boundary fails (`>=` off-by-one)<br>• Keyboard trap blocks checkout/form submission (WCAG 2.1.2)<br>• Password reset email fails silently | Ack `≤ 2h`<br>Fix `≤ 1 bd`<br>Verify `≤ 4 bh` | Fix OR written **Director/VP waiver** |
| **P2** | **S3 (Moderate)** | Non-core feature bug, edge-case validation gap, or minor functional issue **with easy workaround** | • Sorting by secondary column resets filter pill<br>• Missing friendly error copy (shows generic HTTP 400 message)<br>• Minor tablet (`768px`) table column wrapping<br>• Tooltip/toast dismisses too fast | Ack `≤ 1 bd`<br>Fix `≤ 10 days` (sprint) | Allowed with release-note mention |
| **P3** | **S4 (Minor)** | Cosmetic, wording, spacing, or low-impact polish issue; zero functional loss | • 2px icon misalignment in footer<br>• Typo in secondary help description<br>• Slightly inconsistent date separator in admin archive<br>• Console info warning with no user impact | Ack `≤ 3 bd`<br>Fix: Backlog | Non-blocking |

*(bd = business days, bh = business hours)*

---

## 2. Classic "Mismatch" Edge Cases (Severity ≠ Priority)

| Scenario | Severity | Priority | Why? |
| :--- | :---: | :---: | :--- |
| Typo or wrong company logo on the main landing/checkout page | `S4 (Minor)` | **`P1` / `P2`** | Low technical severity, high brand/legal urgency before launch. |
| Crash when clicking an obsolete admin-only report used once a year by 1 internal user (SQL workaround exists) | `S2 (Major)` | **`P2`** | Serious bug technically, but tiny blast radius and simple workaround. |
| Data leak or SQL injection on an internal/beta endpoint | `S1 (Blocker)` | **`P0`** | Security vulnerabilities are **always** P0/P1 regardless of low traffic. |
| Missing `alt` text on decorative icon vs. missing label on checkout "Pay Now" button | `S4` vs `S2` | **`P3` vs `P1`** | Decorative omission is minor; unusable primary CTA violates WCAG AA & blocks users. |
| Test that fails at random on `main` (not a product bug) | `N/A (Test)` | **`P1`** | A P0 or P1 test: fix it now. Others: quarantine, fix within 5 business days ([rules](../docs/qa_strategy/FLAKINESS_GOVERNANCE.md)). |

---

## 3. Triage Tie-Breaker Questions

Ask in order when the team disagrees on Priority:
1. **Security / Privacy / Legal / Financial Loss?** → Immediately escalate to **P0** (or **P1** if mitigated & unreachable externally).
2. **How many users / customers affected?** (`All / >50%` → bump up 1 tier; `<1% internal` → consider bumping down).
3. **Is there a reliable, self-service workaround?** (`No` → keep high; `Yes` → step down 1 tier unless S1).
4. **Is this a regression introduced in the current RC?** (Regressions take precedence over pre-existing backlog issues).
5. **Can we safely toggle it off with a feature flag?** (Feature-flag containment may downgrade launch urgency from P0 to P1/P2 with approval).

---

## 4. Mandatory Triage Labels Checklist

Before leaving `Triaged`, ensure the issue carries:
- [ ] One priority label: `priority:P0` / `priority:P1` / `priority:P2` / `priority:P3`
- [ ] One severity label: `sev:S1` / `sev:S2` / `sev:S3` / `sev:S4`
- [ ] App/module label: `app:<name>`
- [ ] Environment label: `env:local` / `env:dev` / `env:staging` / `env:prod`
- [ ] Candidate Root-Cause label *(finalized at close)*: `rca:product-bug` / `rca:test-bug` / `rca:env-data-issue` / `rca:spec-change` / `rca:flaky`
- [ ] Owner assigned + linked `REQ-XXX` / `TC-XXX`
