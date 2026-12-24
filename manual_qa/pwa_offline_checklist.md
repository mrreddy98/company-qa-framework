# PWA checklist

For installable web apps. Covers `offline` and the PWA side of `device`. Do the [web and responsive checklist](web_responsive_checklist.md) too. **Store app, not a PWA?** Use [section 4 of the mobile checklist](mobile_device_checklist.md#4-network-and-offline) for offline tests.

Test the **production build over HTTPS**, on a real Android phone, a real iPhone and one desktop browser. A development server often has no service worker, or a different one.

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. Install

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1.1 | Install on Android and desktop Chrome or Edge | Install offered; right name and icon | Screenshots | `[ ]` |
| 1.2 | Install on iPhone: Share, then Add to Home Screen | App shows its own help for this, since it cannot show an install prompt | Screenshots | `[ ]` |
| 1.3 | Open from the icon | Own window; right start page; no content under the notch | Screenshot | `[ ]` |
| 1.4 | Look at the icon on round and square launchers, light and dark | Not cut off; readable | Screenshots | `[ ]` |
| 1.5 | Open a link to another site, then come back | User can always return, even with no browser buttons | Video | `[ ]` |
| 1.6 | Already installed: open the site in the browser | No repeated "install me" banner | Screenshot | `[ ]` |
| 1.7 | Uninstall and install again | Works; no broken old state | Video | `[ ]` |

## 2. Offline

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 2.1 | Visit once, go offline, close and open again | App opens; saved content is marked as possibly old | Video | `[ ]` |
| 2.2 | Offline, open a page never visited | Your offline page, not the browser's error | Screenshot | `[ ]` |
| 2.3 | Offline, submit a form | Saved and labelled "waiting to send", or clearly refused. Input never lost | Video | `[ ]` |
| 2.4 | Go online again | Sent once, in order; label updated | Server record | `[ ]` |
| 2.5 | Connected to Wi-Fi with no internet | Same as offline. `navigator.onLine` alone is not enough | Video | `[ ]` |
| 2.6 | Very slow network | Saved content appears quickly; no blank screen | Video | `[ ]` |
| 2.7 | Log out, go offline, look at earlier pages and the cache | No private data left | Cache view | `[ ]` |

## 3. Update

This is where PWAs hurt most: a bad service worker can keep users on an old version.

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 3.1 | Open the old version, deploy the new one, open again | User gets it, or sees "Update available" | Both version numbers | `[ ]` |
| 3.2 | Update while a form is half filled | Input not lost; no reload without asking | Video | `[ ]` |
| 3.3 | Two tabs open, update in one | No mix of old and new files; no missing file errors | Console | `[ ]` |
| 3.4 | Skip two versions, then update | Stored data is moved to the new shape | Video | `[ ]` |
| 3.5 | Check caching headers of the service worker file | Not cached for long | Header copy | `[ ]` |
| 3.6 | Practise the emergency exit: deploy a service worker that removes itself and its caches | Users recover without clearing browser data | Steps, result | `[ ]` |

## 4. Storage

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 4.1 | Clear site data while logged in | Clean start; no crash; server data comes back | Video | `[ ]` |
| 4.2 | Fill storage (browser tools can simulate a small quota) | Handled with a message; old cache removed first | Screenshot | `[ ]` |
| 4.3 | Use the app for a week or simulate it; watch the size | Does not grow without limit | Size before and after | `[ ]` |
| 4.4 | Ask for persistent storage, and have it refused | App still works; nothing important is stored only on the device | Console result | `[ ]` |

## 5. Push

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 5.1 | Open the app for the first time | No permission request until the user taps something that explains why | Video | `[ ]` |
| 5.2 | Allow; send a push with the app open and closed | Shown once; tap opens the right page | Video | `[ ]` |
| 5.3 | Refuse | App works; does not keep asking | Video | `[ ]` |
| 5.4 | Log out, then send | Not shown on this device | Screenshot | `[ ]` |
| 5.5 | Send to an expired subscription | Server removes it (404 or 410 from the push service) | Server log | `[ ]` |

## 6. iPhone and iPad differences

Checked December 2026. Look at the sources again before a big release.

| What differs | What to test |
| :--- | :--- |
| No install prompt event in Safari ([data](https://caniuse.com/mdn-api_window_beforeinstallprompt_event)) | Your own install help appears on iOS, and only there |
| Web push needs iOS 16.4 or later **and** an app on the Home Screen ([WebKit](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)) | In a Safari tab, explain that installing comes first |
| No Background Sync ([data](https://caniuse.com/background-sync)) | Waiting data is sent when the app is opened again. Tell the user it is still waiting |
| In Safari tabs, data written by scripts can be deleted after 7 days without use. Home Screen apps are exempt ([WebKit](https://webkit.org/tracking-prevention/)) | Come back after a week without use: the user can still recover their work |
| Home Screen app and Safari keep separate data ([same page](https://webkit.org/tracking-prevention/)) | Log in with Safari, then open the installed app: login is asked for in a friendly way |
| Since iOS 26, any site added to the Home Screen opens as a web app by default; the user can switch that off ([WebKit](https://webkit.org/blog/16993/news-from-wwdc25-web-technology-coming-this-fall-in-safari-26-beta/)) | Pages not designed for it still have a way back |

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 6.1 | Go through the table above on a real iPhone, newest and oldest supported iOS | Each row handled | Notes per row | `[ ]` |
| 6.2 | Switch to another app for 10 minutes and return | State kept, or a clean reload with input restored | Video | `[ ]` |
