# WCAG 2.2 Level AA Manual Accessibility Checklist

*Automated tools (`axe-core`, Lighthouse) catch ~30–40% of accessibility defects. This manual checklist covers the remaining human-verified WCAG 2.2 AA requirements before every UI release.*

| Application / Page(s) | Build / SHA | Browser + AT Combo | Tester | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[App / Routes]` | `[sha]` | `[e.g., Chrome + NVDA / Safari + VoiceOver]` | `[Name]` | `[YYYY-MM-DD]` |

**Status Legend:** `PASS` | `FAIL` (attach Bug #) | `N/A` (not present on page)

---

## 1. Keyboard Navigation & Operability

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 1.1 | All interactive controls reachable & operable by keyboard only | `2.1.1` (A) | Complete full workflow using only `Tab`, `Shift+Tab`, `Enter`, `Space`, Arrow keys, `Esc` (no mouse) | `[ ]` | |
| 1.2 | No keyboard traps (incl. modals, drawers, datepickers, embeds) | `2.1.2` (A) | Enter every modal/menu and confirm `Esc` or `Tab` exits cleanly | `[ ]` | |
| 1.3 | Skip-to-main-content link appears on first `Tab` and moves focus | `2.4.1` (A) | Press `Tab` once from top of page; activate skip link | `[ ]` | |
| 1.4 | Single-key shortcuts can be turned off, remapped, or require focus | `2.1.4` (A) | Test custom hotkeys while outside/inside text inputs | `[ ]` | |
| 1.5 | Dragging / swipe actions have single-pointer button/input alternatives | `2.5.7` (AA) | Reorder/slider/upload controls operable via click/arrow buttons *(new in 2.2)* | `[ ]` | |

---

## 2. Focus Order & Visibility

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 2.1 | Logical focus order matches visual reading/DOM order | `2.4.3` (A) | Tab through entire page; verify no erratic jumps or hidden off-screen focus | `[ ]` | |
| 2.2 | Visible focus indicator on **every** interactive element | `2.4.7` (AA) | Ensure outline/ring is clearly visible (never suppressed via `outline: none` without replacement) | `[ ]` | |
| 2.3 | Focus indicator is **not obscured** by sticky headers/footers/banners | `2.4.11` (AA) | Tab down long pages & forms; ensure focused item stays visible *(new in 2.2)* | `[ ]` | |
| 2.4 | Focus moves into opened modal & returns to trigger on close | `2.4.3` (A) | Open/close dialog, drawer, or popover via keyboard | `[ ]` | |

---

## 3. Screen Reader & Semantic Structure

*Test at least one primary combo: **NVDA + Chrome/Firefox** (Windows), **VoiceOver + Safari** (macOS/iOS), or **TalkBack + Chrome** (Android).*

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 3.1 | Unique, descriptive `<title>` and valid page `lang` attribute | `2.4.2`, `3.1.1` (A) | Confirm tab title updates on SPA route change; `<html lang="en">` matches content | `[ ]` | |
| 3.2 | Proper heading hierarchy (`h1` once, no skipped levels used for styling) | `1.3.1` (A) | Open screen reader headings list; inspect landmarks (`header`, `nav`, `main`, `footer`) | `[ ]` | |
| 3.3 | Meaningful `alt` text on informative images; empty `alt=""` on decorative | `1.1.1` (A) | Navigate images; confirm SVGs/icons have `aria-hidden="true"` or accessible name | `[ ]` | |
| 3.4 | Buttons (`<button>`) vs links (`<a>`) expose correct role, name, value, state | `4.1.2` (A) | Check `aria-expanded`, `aria-selected`, `aria-checked`, `aria-pressed` updates live | `[ ]` | |
| 3.5 | Data tables use `<th>` with `scope="col"`/`"row"` and caption/label | `1.3.1` (A) | Navigate table cells with SR table shortcuts; confirm headers announced | `[ ]` | |
| 3.6 | Dynamic toasts, errors, loading spinners use `aria-live` / `role="status"` / `role="alert"` | `4.1.3` (AA) | Trigger submit error & success toast; confirm SR announces without moving focus | `[ ]` | |
| 3.7 | Consistent help mechanism (contact/docs/support) appears in same order across pages | `3.2.6` (A) | Compare header/footer help links across 3+ routes *(new in 2.2)* | `[ ]` | |

---

## 4. Color, Contrast & Visual Readability

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 4.1 | Normal text contrast `≥ 4.5:1` (`< 18pt` / `< 24px` regular) | `1.4.3` (AA) | Measure foreground vs background (incl. placeholders, muted labels, disabled-look text, hover/focus) | `[ ]` | |
| 4.2 | Large text contrast `≥ 3.0:1` (`≥ 18pt` / `24px` or `≥ 14pt` bold) | `1.4.3` (AA) | Check headings, hero text, big KPIs | `[ ]` | |
| 4.3 | Non-text UI controls & icons contrast `≥ 3.0:1` (borders, focus rings, chart series) | `1.4.11` (AA) | Inspect input outlines, toggle switches, checkboxes, focus rings against adjacent bg | `[ ]` | |
| 4.4 | Color is **never the sole conveyor** of meaning (errors, status badges, charts) | `1.4.1` (A) | Switch to grayscale filter; verify icons/text labels distinguish Pass/Fail/Warning | `[ ]` | |

---

## 5. Zoom, Reflow & Text Spacing

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 5.1 | **200% browser zoom** preserves all text, controls, and functionality | `1.4.4` (AA) | Zoom desktop `1280px` to `200%`; confirm no overlap, clipping, or hidden CTAs | `[ ]` | |
| 5.2 | **Reflow at 320 CSS px** (400% zoom at 1280px) has zero 2D horizontal scrolling | `1.4.10` (AA) | Resize to `320px` (or `390×844` mobile); check `document.documentElement.scrollWidth` (`BasePage.expect_no_horizontal_overflow()`) | `[ ]` | |
| 5.3 | Custom text spacing override causes no clipped/overlapping text | `1.4.12` (AA) | Apply line-height `1.5`, paragraph `2em`, letter-spacing `0.12em`, word-spacing `0.16em` | `[ ]` | |
| 5.4 | Content works in both portrait and landscape orientations | `1.3.4` (AA) | Rotate mobile/tablet viewport `90°`; verify no locked orientation | `[ ]` | |

---

## 6. Forms, Errors & Authentication

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 6.1 | Every form input has a programmatic `<label>` (not placeholder-only) | `1.3.1`, `3.3.2` (A) | Click label to verify focus; confirm SR reads label + required state | `[ ]` | |
| 6.2 | Error messages identify field in text, explain how to fix, and associate via `aria-describedby` | `3.3.1`, `3.3.3` (A/AA) | Submit invalid/empty form; verify clear actionable feedback | `[ ]` | |
| 6.3 | No redundant data entry in multi-step flows (auto-populated or selectable) | `3.3.7` (A) | Walk through wizard/checkout/onboarding *(new in 2.2)* | `[ ]` | |
| 6.4 | Accessible authentication: password managers/paste allowed; no cognitive puzzle CAPTCHA without alternative | `3.3.8` (AA) | Verify copy/paste works on password/OTP fields; check `autocomplete` attrs *(new in 2.2)* | `[ ]` | |
| 6.5 | Legal/financial/destructive submits offer reversible confirm, review, or undo | `3.3.4` (AA) | Trigger delete or submit transaction; verify confirmation/review step | `[ ]` | |

---

## 7. Motion, Timing & Media

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 7.1 | Respects `prefers-reduced-motion: reduce` (disables/softens parallax, spinners, transitions) | `2.3.3` (AAA best practice) / `2.2.2` (A) | Emulate reduced motion in DevTools; verify no jarring motion | `[ ]` | |
| 7.2 | Auto-updating/scrolling/blinking content > 5s has pause/stop/hide control; nothing flashes `> 3×/sec` | `2.2.2`, `2.3.1` (A) | Inspect carousels, live tickers, banners, videos | `[ ]` | |
| 7.3 | Session timeouts warn users and allow extension without losing entered data | `2.2.1` (A) | Check idle timeout prompt behavior where applicable | `[ ]` | |
| 7.4 | Audio/video has accurate captions, transcripts (no auto-play audio) | `1.2.2`–`1.2.5` (A/AA) | Inspect embedded media players | `[ ]` | |

---

## 8. Mobile Touch Targets & Pointer Gestures

| # | Check | WCAG 2.2 SC | How to Verify | Status | Bug / Notes |
| :---: | :--- | :--- | :--- | :---: | :--- |
| 8.1 | Pointer/touch targets are **at least `24×24 CSS px`** (WCAG 2.2 AA minimum) — **target `44×44 px` recommended** | `2.5.8` (AA) | Measure icon buttons, close `×`, pagination links, checkboxes on mobile (`390×844`) *(new in 2.2)* | `[ ]` | |
| 8.2 | Sufficient spacing prevents accidental adjacent taps | `2.5.8` (AA) | Verify clustered action buttons/icons do not overlap hit zones | `[ ]` | |
| 8.3 | No multipoint/path-based gesture required without single-tap fallback | `2.5.1` (A) | Verify pinch-zoom/swipe actions also have buttons | `[ ]` | |

---

## Summary & Sign-Off
- **Automated `axe-core` Report Link:** `[URL]`
- **Total Manual Checks Failed:** `[#]` (List blocking issue IDs: `[#...]`)
- **Result:** `PASS (WCAG 2.2 AA Ready) / CONDITIONAL (waiver required) / FAIL`
- **Verified By / Date (UTC):** `[Name / YYYY-MM-DD]`
