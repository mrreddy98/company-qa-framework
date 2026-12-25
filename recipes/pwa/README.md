# Test an installable web app (PWA)

These tests cover what makes a web app a PWA: offline use, updates and installing. `example/` holds only these tests. Everything else comes from [web-any](../web-any/README.md) and, for React, [react-ts](../react-ts/README.md). **Developers own these tests**; an SDET helps.

## Set up

You need Node.js 22.18 or newer, and Playwright as described in web-any. Copy `tests/pwa.spec.ts`, `tests/server.ts` and the `test:pwa` script from `example/`. Point `PUBLIC` in `server.ts` at your **production build**: development servers often switch the service worker off.

```bash
npm run test:pwa
```

If the app already has a `playwright.config.ts`, put the tests in `tests/pwa/` and use `playwright test tests/pwa`.

## What must work

| Risk | Test in `pwa.spec.ts` |
| :--- | :--- |
| The app does not open without network | Reload after the server stopped |
| A blank browser error offline | A page that was not saved shows an explanation |
| Users stay on an old version for ever | An update is offered and replaces the old files |
| An update deletes unsaved typing | The new version waits until the user agrees |
| A half-finished update breaks the app | A file fails during the update; the old version still works offline |
| The app cannot be installed | Manifest, icon sizes, and Chromium's own check |

## Write the first test

```ts
test("[P0] the app opens after a reload without network", async ({ page, server }) => {
  await openInstalled(page, server.url);
  server.stop();
  await page.reload();
  await expect(page.getByRole("heading", { name: "Offline notes" })).toBeVisible();
});
```

If your app saves changes offline, also test that they are sent **once** when the network returns, and what happens when the server refuses them.

| Good | Bad |
| :--- | :--- |
| Really stops the server | Checks only that `sw.js` exists |
| Waits until the service worker controls the page | Waits two seconds and hopes |
| Checks what the user sees offline | Checks the list of cached files |

**In CI:** copy `ci.yml` to `.github/workflows/qa.yml`. Every result then passes the same quality gate as all other apps.

## Good to know

- Installing itself, the home screen icon and iOS need a real device: use `manual_qa/pwa_offline_checklist.md`.
- Chromium's install check runs in a private window here, so the test ignores that one reason.
- **Tested here:** Node.js 22 with Chromium at phone size. Safari and Firefox were not run.
