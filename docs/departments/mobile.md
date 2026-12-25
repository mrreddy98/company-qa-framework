# Mobile and device lab

**Mission:** prove the app works on the devices, browsers and networks your users really have.

**Owns:** `compatibility`, `offline`, `device`.

## What to check

| App | Focus |
| :--- | :--- |
| Web | Three browser engines, real iPhone Safari, narrow and wide screens |
| PWA | Install, offline, update and push; iOS and Android behave differently |
| Mobile | Upgrade from the live version, permissions, interrupts, weak network, battery savers |
| API | Old app versions stay in use for months. Can they still call the new API? |

Checklists: [mobile](../../manual_qa/mobile_device_checklist.md), [PWA](../../manual_qa/pwa_offline_checklist.md), [web and responsive](../../manual_qa/web_responsive_checklist.md). Choose devices with the [device matrix](../../manual_qa/compatibility_matrix.md).

## Emulator or real device?

| Use an emulator or simulator for | Use a real device for |
| :--- | :--- |
| Layout, logic, every pull request, many OS versions | Camera, biometrics, push, battery, heat, real network changes, final release check |

## What a senior sees that juniors miss

- **Upgrade beats fresh install.** Your users upgrade. Old data meeting new code is where apps crash.
- **The app is killed all the time.** The OS ends background apps. Does the half-written form survive?
- **"Don't allow" is a normal path**, and so is changing the answer later in Settings.
- **Weak network is not offline.** A request that hangs for 40 seconds finds more bugs than flight mode.
- **You cannot roll back a store release.** Users keep the bad version until they update. Use staged rollout and a remote off switch.

## In and out

| Inputs | Outputs |
| :--- | :--- |
| Usage analytics, minimum OS versions, signed build, the live version for upgrade tests | Filled device matrix, checklist, videos and device logs of failures |

## Exit criteria

- [ ] All tier 1 devices pass the P0 journeys.
- [ ] Upgrade from the live version keeps login and data.
- [ ] Offline and weak network never lose user input.

## Handoffs

- From [automation](automation.md): a build that already passed on emulators.
- To the API team: the oldest app version still in use.
- To [release](release.md): store checks and the rollout plan.
