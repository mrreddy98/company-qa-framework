# Mobile checklist

For native, hybrid and cross-platform apps. Covers the `device` category and the manual part of `offline`. Pick devices with the [device matrix](compatibility_matrix.md). Use **real devices** for sections 2 to 6. Mobile security is in the [security checklist](security_checklist.md#6-mobile-apps).

Short on time? Do 1.2, 2.2, 3.1, 3.4, 4.2 and 4.3. They find the most serious bugs.

| App and build | Environment | Device or browser | Tester (not the author) | Date (UTC) |
| :--- | :--- | :--- | :--- | :--- |
| `[app, version, sha]` | `[staging]` | `[model, OS, browser]` | `[name]` | `[YYYY-MM-DD]` |

Mark each row `PASS`, `FAIL` (add the bug number) or `N/A` (say why). "Evidence" says what to attach. Remove secrets and personal data first.

## 1. Install and upgrade

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 1.1 | Fresh install, open, finish the first-run steps | Works on the oldest and newest supported OS | Video | `[ ]` |
| 1.2 | Install the **live store version**, log in, create data, then upgrade to this build | Still logged in; all data kept; no crash | Video, both versions | `[ ]` |
| 1.3 | Upgrade from the oldest version still in use | As 1.2 | Version numbers | `[ ]` |
| 1.4 | Upgrade with unsynced offline data waiting | Data is sent after the upgrade | Record on server | `[ ]` |
| 1.5 | Install with almost no free storage | Clear message; no broken half-install | Screenshot | `[ ]` |
| 1.6 | Delete and reinstall | Starts clean, or restores as designed. iOS Keychain items may remain, so check login | Video | `[ ]` |

## 2. Permissions

Repeat for each permission: camera, location, photos, notifications, contacts, microphone.

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 2.1 | First use of the feature | Asked at that moment, not at launch, with a clear reason | Screenshot | `[ ]` |
| 2.2 | Refuse | App still works; it explains what is missing and how to turn it on | Video | `[ ]` |
| 2.3 | Refuse, then allow in system Settings and come back | Feature works without reinstalling | Video | `[ ]` |
| 2.4 | Allow, then take it away in Settings | No crash; falls back | Video | `[ ]` |
| 2.5 | Give the partial choice: "only once", approximate location, selected photos | Works within that limit | Screenshot | `[ ]` |

## 3. Interrupts and lifecycle

Do each one **in the middle of a form or a payment**, not on the home screen.

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 3.1 | Go to the background; let the system end the app; return. Android: `adb shell am kill <package>` while it is in the background | Same screen, or a sensible start; typed text kept | Video | `[ ]` |
| 3.2 | Take a call; set off an alarm; open the assistant | App pauses and continues | Video | `[ ]` |
| 3.3 | Lock for 30 minutes, unlock | Session rule applies; no blank screen | Video | `[ ]` |
| 3.4 | Leave the app during a payment, then return | One charge at most; true status shown | Server record | `[ ]` |
| 3.5 | Rotate; use split screen; fold and unfold | Content and scroll position kept; nothing cut off | Video | `[ ]` |
| 3.6 | Android back button or gesture on each screen | Goes to the expected place; warns before losing input | Video | `[ ]` |
| 3.7 | Connect and remove headphones during audio | Audio follows, and pauses when unplugged | Video | `[ ]` |
| 3.8 | Change system language, font size and dark mode, then return | App follows; no crash | Screenshots | `[ ]` |

## 4. Network and offline

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 4.1 | Start in flight mode | Saved content or a helpful message; never an endless spinner | Screenshot | `[ ]` |
| 4.2 | Use a very weak network (Network Link Conditioner on iOS, emulator throttling or a proxy) | Timeout, a clear message and a retry; input kept | Video | `[ ]` |
| 4.3 | Cut the connection right after tapping "Send" | Sent once in total, after reconnecting | Server record | `[ ]` |
| 4.4 | Move from Wi-Fi to mobile data during an upload | Continues or restarts by itself | Video | `[ ]` |
| 4.5 | Join Wi-Fi with a login page | Treated as no connection, not as strange data | Screenshot | `[ ]` |
| 4.6 | Change the same record offline on two devices, then reconnect | The conflict rule applies; nothing lost silently | Final record | `[ ]` |

## 5. Battery, heat and memory

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 5.1 | Use the app for 20 minutes; compare battery with the live version | No clear increase; phone not hot | Battery screens | `[ ]` |
| 5.2 | Leave it in the background overnight | Low on the battery list; location and network not used without reason | Battery screen | `[ ]` |
| 5.3 | Turn on battery saver. Android: also `adb shell dumpsys deviceidle force-idle` | Important messages still arrive, or the delay is documented | Times | `[ ]` |
| 5.4 | Scroll a long image list for 5 minutes on the weakest device | Smooth; no crash | Video, memory graph | `[ ]` |

## 6. Links and push

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 6.1 | Open a deep link with the app closed, in the background, and open | Right screen each time; Back makes sense | Video | `[ ]` |
| 6.2 | Open it logged out | Login, then the intended screen | Video | `[ ]` |
| 6.3 | Open it without the app installed | Web page or store, as designed | Screenshot | `[ ]` |
| 6.4 | Open a link to a deleted item | Friendly message | Screenshot | `[ ]` |
| 6.5 | Receive a push with the app closed, in the background, and open | Shown once; tapping opens the right screen | Video | `[ ]` |
| 6.6 | Log out, then send a push for that user | Not shown on this device | Screenshot | `[ ]` |
| 6.7 | Read push text on the lock screen | No private details | Screenshot | `[ ]` |

Commands to open a link: `adb shell am start -a android.intent.action.VIEW -d "https://example.com/orders/1"` and `xcrun simctl openurl booted "https://example.com/orders/1"`.

## 7. Store readiness

Rules change. Read the current ones each release: [Apple review guidelines](https://developer.apple.com/app-store/review/guidelines/), [Google Play policies](https://play.google/developer-content-policy/).

| # | Check | Expected result | Evidence | Status |
| :---: | :--- | :--- | :--- | :---: |
| 7.1 | Test the **signed release build**, not a debug build | P0 journeys pass; no test server or debug menu | Build number | `[ ]` |
| 7.2 | Android target API level | Meets the [Google Play rule](https://developer.android.com/google/play/requirements/target-sdk). Since 31 August 2026: API 36 for new apps and updates on phones and tablets | Build file | `[ ]` |
| 7.3 | Compare the privacy label and data safety form with real traffic | They match, including third-party SDKs | Traffic list | `[ ]` |
| 7.4 | If users can create an account, find how to delete it | Can be started inside the app | Video | `[ ]` |
| 7.5 | Buy, restore, cancel and refund with a store test account | Access matches the purchase state | Video | `[ ]` |
| 7.6 | Follow your own reviewer notes on a clean phone | Demo login works; all steps are possible | Notes | `[ ]` |
| 7.7 | Check screenshots, text, age rating, support and privacy links | Match this version; links open | Screenshots | `[ ]` |
| 7.8 | Check the rollout | Staged release, crash alert and a named person; forced update tested | Plan link | `[ ]` |
