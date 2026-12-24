# Languages and regions checklist (i18n and l10n)

*i18n* means the code can handle any language. *l10n* means one language is done well. Test i18n even if you ship only English: users have names like `Zoë` and live in other time zones.

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

**Choose three locales, not all of them:** one with long words (German), one right-to-left (Arabic or Hebrew), one with a non-Latin script (Hindi, Japanese). Add your biggest market.

## 1. Text

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1.1 | Turn on a fake language that lengthens text (`[!!! Šéţţîñĝš !!!]`) | Every text changes. Unchanged text is hard-coded | Screenshots | `[ ]` |
| 1.2 | Look at buttons, tabs and tables in the longest language | Nothing cut off or overlapping | Screenshots | `[ ]` |
| 1.3 | Show counts of 0, 1, 2, 5 and 21 | Correct plural for the language | Screenshots | `[ ]` |
| 1.4 | Read sentences with inserted values | Word order can change per language; no pieces glued together | Screenshot | `[ ]` |
| 1.5 | Remove one translation | Falls back to the default language; no key such as `cart.title` on screen | Screenshot | `[ ]` |
| 1.6 | Check errors, emails, PDFs, push messages and server messages | All in the user's language | Samples | `[ ]` |

## 2. Input and storage

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 2.1 | Save `José`, `O'Brien`, `李雷`, `मोहन`, `👩‍👩‍👧` as a name | Same text in the app, export and email | Export file | `[ ]` |
| 2.2 | Fill a field to its limit with emoji | Limit is clear; characters are not cut in half | Screenshot | `[ ]` |
| 2.3 | Search `jose` for `José`; sort names with accents | Follows the rule you chose for that language | Result list | `[ ]` |
| 2.4 | Enter a one-word name, a long name, an address without a postcode | Accepted | Record | `[ ]` |
| 2.5 | Type with a Chinese or Japanese keyboard; press Enter to choose a word | The form is not sent early | Video | `[ ]` |

## 3. Dates, numbers and money

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 3.1 | Show 3 April in US and UK English | 4/3 and 03/04, or a format nobody can misread | Screenshots | `[ ]` |
| 3.2 | Enter and show `1234.5` in German | `1.234,5`; the saved value is the same | Screenshot, record | `[ ]` |
| 3.3 | Show prices in currencies with 0, 2 and 3 decimals (JPY, EUR, KWD) | Right decimals and symbol position | Screenshots | `[ ]` |
| 3.4 | Two users 10 hours apart open the same event | Same moment, each in local time | Both screens | `[ ]` |
| 3.5 | Pick a date near midnight, west of UTC | The date does not move by a day | Record | `[ ]` |
| 3.6 | Repeat a task across a clock change | Runs once, at the expected local time | Log | `[ ]` |
| 3.7 | Change the language only | Currency and time zone do not change by surprise | Screenshot | `[ ]` |

## 4. Right-to-left

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 4.1 | Open key pages in Arabic or Hebrew | Layout is mirrored; back arrows flip; logos and media controls do not | Screenshots | `[ ]` |
| 4.2 | Mix an English product name, a phone number and Arabic text | Correct reading order | Screenshot | `[ ]` |
| 4.3 | Tab through a form | Focus follows the visual order | Video | `[ ]` |

## 5. Language quality

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 5.1 | A native speaker does the P0 journey | Clear, polite, one word for one thing | Notes | `[ ]` |
| 5.2 | Switch language in the middle of a task | Work is kept; page language attribute changes too | Video | `[ ]` |
