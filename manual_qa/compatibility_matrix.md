# Device and browser matrix

Covers the `compatibility` category. For browser apps, also do the [web and responsive checklist](web_responsive_checklist.md).

You cannot test every device. This method picks a small set from **your own users**, so you can defend the choice. Global market-share charts describe other people's users; do not use them if you have data.

## Step 1: Get your numbers

Export the last 90 days from your analytics or server logs, for people who are logged in or who buy:

- Mobile: device model, OS version, app version, screen size, memory if you have it
- Web: browser, major version, OS, window width

Remove bots and your own staff. Join small versions together (17.1 and 17.2 become 17).

## Step 2: Give each one a score

```text
score = share of users (%) × risk
```

| Risk | Meaning |
| :---: | :--- |
| 1 | Behaves like another one you already test |
| 2 | Different engine, maker, screen class or low memory |
| 3 | Known bugs or crashes, the oldest supported OS, or an OS released in the last 3 months |

## Step 3: Pick

| Tier | Pick | Test | When |
| :---: | :--- | :--- | :--- |
| **1** | Highest scores, until they cover about 80% of your users | P0 and P1 journeys, by hand on real devices | Every release |
| **2** | Next highest, up to about 95% | P0 journeys, automated on emulators or a device cloud | Nightly |
| **3** | The rest that you still support | Smoke test | When something changes there |

Then check that the set includes each of these. Add one if it is missing:

- [ ] The oldest OS version you support, and the newest
- [ ] The weakest phone in your top 20
- [ ] The smallest and the largest screen
- [ ] Each browser engine: Chromium, Gecko (Firefox), WebKit (Safari)
- [ ] A real iPhone. Desktop WebKit is close to iPhone Safari, but not the same
- [ ] For Android, two makers; some close background apps more aggressively
- [ ] A tablet or foldable, if you support them

### Worked example (made-up numbers)

| Device | Users | Risk | Score | Tier |
| :--- | ---: | :---: | ---: | :---: |
| Phone A, newest OS | 38% | 1 | 38 | 1 |
| Phone B, low memory | 14% | 2 | 28 | 1 |
| Phone C, OS from last month | 9% | 3 | 27 | 1 |
| Phone D, same family as A | 22% | 1 | 22 | 1 |
| Phone E, oldest OS | 3% | 3 | 9 | 2 |
| Tablet F | 4% | 2 | 8 | 2 |

Users alone would put C behind D. Risk moves C up. Tier 1 covers 38 + 14 + 9 + 22 = 83% of users.

## No data yet?

Start with the newest and the oldest supported version on each platform, one low-memory Android phone, and one iPhone. Mark the matrix as a guess and replace it after 30 days of real use.

## Your matrix

| Tier | Device or browser | OS or version | Users (own data) | Why chosen | Real or emulator | Owner | Expected result | Evidence | Status |
| :---: | :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | `[model]` | `[version]` | `[%]` | `[score, or gap filled]` | `[real]` | `[name]` | P0 and P1 journeys pass | `[link]` | `[ ]` |
| 2 | | | | | | | P0 journeys pass | | `[ ]` |
| 3 | | | | | | | Smoke test passes | | `[ ]` |

**Data source and date range:** `[analytics export, from – to]`  **Review again on:** `[date, at most 3 months ahead]`

## Desktop apps and libraries

Same method, other columns:

- **Desktop:** OS version, processor type, screen scaling (100%, 150%, 200%), two monitors, a user without admin rights. Also test install, upgrade, repair and uninstall.
- **Library:** the oldest and newest supported language version, each OS, and the oldest and newest version of each main dependency. Run it as a CI matrix, not by hand.

## When to stop supporting something

Use a rule, not a debate. For example: under 1% of users for two quarters, or no more security updates from its maker. Tell users before you do it.
