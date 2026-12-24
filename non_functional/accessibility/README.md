# Accessibility (a11y) & Web Quality Guidelines

Automated and manual accessibility verification standards aligned with **WCAG 2.2 Level AA**.

---

## 1. Automated Gate Matrix

| Tool | Scope | Example Invocation | Budget / Release Gate |
| :--- | :--- | :--- | :--- |
| **axe-core** (with Playwright) | DOM rules, ARIA roles, labels, contrast, landmarks | Inject `axe-core` via Playwright fixture on key views | **0** `critical` violations; **0** unwaived `serious` violations |
| **Lighthouse CI** (`lhci`) | Accessibility, Performance, Best Practices, SEO | `npx @lhci/cli autorun --collect.url=https://staging.example.com` | **Accessibility ≥ 90** (target **≥ 95**); Best Practices ≥ 90; Perf ≥ 80 (desktop) |
| **Playwright Semantic Locators** | Built-in implicit accessibility check | Use `get_by_role`, `get_by_label` in Page Objects | If a button/input lacks an accessible name, fix the UI — don't fall back to fragile CSS |

---

## 2. Core Web Vitals & Lighthouse Budgets (Reference)

| Metric | Good (Target) | Needs Improvement | Budget Failure |
| :--- | :--- | :--- | :--- |
| **LCP** (Largest Contentful Paint) | ≤ 2.5 s | 2.5 – 4.0 s | > 4.0 s |
| **INP** (Interaction to Next Paint) | ≤ 200 ms | 200 – 500 ms | > 500 ms |
| **CLS** (Cumulative Layout Shift) | ≤ 0.10 | 0.10 – 0.25 | > 0.25 |
| **Accessibility Score** | ≥ 95 | 90 – 94 | < 90 |

---

## 3. WCAG 2.2 AA Verification Checklist

Automated scanners catch only ~30–40% of real accessibility barriers. Pair automated runs with this quick manual pass on every major UI release:

- [ ] **Keyboard Navigation:** All interactive elements reachable and operable using `Tab`, `Shift+Tab`, `Enter`, `Space`, and `Escape` with zero keyboard traps.
- [ ] **Visible Focus Indicator:** Distinct focus ring meets contrast requirements (WCAG 2.4.7 / 2.4.11 Focus Not Obscured).
- [ ] **Target Size:** Interactive controls meet **24 × 24 CSS px** minimum (WCAG 2.5.8).
- [ ] **Color Contrast:** Normal text ≥ **4.5:1**; large text (≥ 18pt / bold 14pt) & UI components ≥ **3:1**.
- [ ] **Zoom & Reflow:** Usable at **200% zoom** and **320 CSS px** width without horizontal scrolling (`BasePage.expect_no_horizontal_overflow()`).
- [ ] **Form Labels & Errors:** Every input has an explicit `<label>` or `aria-label`; errors are announced clearly via text + `aria-describedby` (never color alone).
- [ ] **Semantic Landmarks & Headings:** One `<h1>`, logical heading hierarchy, `<main>`, `<nav>`, `<header>`, `<footer>` landmarks.
- [ ] **Alt Text:** Informative images carry meaningful `alt` text; decorative images use `alt=""`.
- [ ] **Reduced Motion:** Animations respect `prefers-reduced-motion: reduce`.

---

## 4. Playwright + axe-core Integration Pattern

Example snippet for app E2E specs (requires installing `axe-core` / `axe-playwright-python` in an app-level or optional environment):

```python
import pytest


@pytest.mark.e2e
def test_home_page_has_no_critical_a11y_violations(traced_page, app_web_url):
    traced_page.goto(app_web_url, wait_until="domcontentloaded")
    # Inject axe.min.js from internal/local asset (no external CDN dependency in air-gapped CI)
    # Run axe.run() and assert zero violations with impact in ("critical", "serious").
    assert traced_page.locator("main").is_visible()
```

> **Enterprise Offline Tip:** Vendor `axe.min.js` internally rather than loading from a public CDN so accessibility tests remain deterministic inside air-gapped CI networks.
