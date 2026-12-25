# Web and responsive checklist

The manual part of `compatibility` for anything that runs in a browser. Pick browsers with the [device matrix](compatibility_matrix.md). Accessibility has [its own checklist](accessibility_manual_checklist.md); do both for changed screens.

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. Layout at each width

Drag the window slowly from 320 to 1920 px. Bugs hide **between** the standard sizes.

| # | Width | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1.1 | 320 px | No sideways scroll; all actions reachable | Screenshot | `[ ]` |
| 1.2 | 390 px (phone) | Menu, forms and tables usable with a thumb | Screenshot | `[ ]` |
| 1.3 | 768 px (tablet), both directions | No layout stuck between phone and desktop | Screenshots | `[ ]` |
| 1.4 | 1280 px, and at 200% zoom | Nothing hidden or overlapping | Screenshots | `[ ]` |
| 1.5 | 1920 px and wider | Text lines not endless; images sharp | Screenshot | `[ ]` |
| 1.6 | One pixel either side of each breakpoint in your CSS | Clean change | Screenshots | `[ ]` |
| 1.7 | Phone on its side with the keyboard open | Active field and submit button reachable | Screenshot | `[ ]` |

Repeat the main screens with **difficult content**: no items, one item, 500 items, a 60-character name without spaces, a missing image.

## 2. Forms

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 2.1 | Submit empty, then fix one field at a time | Each message names the problem and disappears when fixed; other input is kept | Video | `[ ]` |
| 2.2 | Double-click submit; press Enter twice | One record | Server record | `[ ]` |
| 2.3 | Use browser autofill and a password manager | Right fields filled; validation notices it | Video | `[ ]` |
| 2.4 | Paste values with spaces before and after | Trimmed or accepted; paste is never blocked | Screenshot | `[ ]` |
| 2.5 | Look at the phone keyboard per field | Email, number and phone keyboards appear | Screenshots | `[ ]` |
| 2.6 | Server refuses the form | Message near the field or on top; input kept | Screenshot | `[ ]` |
| 2.7 | Let the session end while typing, then submit | After login, input is still there, or the user was warned | Video | `[ ]` |
| 2.8 | Leave with unsaved changes | Warning, or draft saved | Video | `[ ]` |

## 3. Browser behaviour

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 3.1 | Back and forward through a flow of several steps | Right step and data; nothing sent twice | Video | `[ ]` |
| 3.2 | Refresh on every page of the flow | Same page; no error; no second order | Video | `[ ]` |
| 3.3 | Copy the URL into a private window | Login, then that page. Filters and tabs are in the URL | Video | `[ ]` |
| 3.4 | Two tabs: log out in one, act in the other | Clear request to log in | Video | `[ ]` |
| 3.5 | Two tabs: edit the same record | Second save warns, or the rule is documented | Final record | `[ ]` |
| 3.6 | Open links with the middle button or "open in new tab" | Works; links are real links | Video | `[ ]` |
| 3.7 | Block third-party cookies; use an ad blocker | P0 journeys still work | Video | `[ ]` |
| 3.8 | Deploy a new version while a page is open, then continue | No blank page from missing files | Console | `[ ]` |
| 3.9 | Print, or save as PDF, pages people print | Readable; no menus | PDF | `[ ]` |
| 3.10 | Watch the console during P0 journeys | No errors | Screenshot | `[ ]` |

## 4. Keyboard, quick pass

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 4.1 | Do the main task without a mouse | Possible; focus always visible | Video | `[ ]` |
| 4.2 | Enter in a one-line field; Esc in a dialog | Submits; closes, and focus returns to the button | Video | `[ ]` |

## 5. Dark mode and user settings

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 5.1 | Switch the system to dark while the page is open | Follows, or keeps the user's own choice | Video | `[ ]` |
| 5.2 | Look at logos, icons, charts, shadows, borders and disabled buttons in dark | All visible; no white boxes | Screenshots | `[ ]` |
| 5.3 | Reload in dark mode | No white flash first | Video | `[ ]` |
| 5.4 | Set the browser's default font to large | Text grows; layout holds | Screenshot | `[ ]` |
| 5.5 | Turn on "reduce motion" | Large animations stop | Video | `[ ]` |

## 6. Browsers

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 6.1 | P0 journeys in each tier 1 browser | Same result everywhere | One line per browser | `[ ]` |
| 6.2 | On a real iPhone: date fields, fixed footers, full-height pages, video, file upload | Usable; not hidden behind the browser bar | Screenshots | `[ ]` |
| 6.3 | One version older than you support | A clear message, or basic use. Not a blank page | Screenshot | `[ ]` |
