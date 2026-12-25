# Test any website through the browser

Use this for every front end: plain HTML and CSS, server-rendered pages, or any framework. The tests only see what a user sees, so the app can be written in any language. **Developers own these tests**; an SDET helps.

## Set up

You need Node.js 22.22 or 24.15 and newer. In the app's folder:

```bash
npm install --save-dev @playwright/test @axe-core/playwright typescript @types/node html-validate prettier
npx playwright install chromium firefox webkit
```

Copy from `example/`: `playwright.config.ts`, `tsconfig.json`, `.htmlvalidate.json`, `tests/support.ts` and the `test:*` scripts in `package.json`. Set `webServer` to the command that starts your app, and add `node_modules/`, `reports/`, `test-results/` and `playwright-report/` to `.gitignore`.

| Folder | What goes there | Command |
| :--- | :--- | :--- |
| `tests/e2e/` | What users do | `npm run test:e2e` |
| `tests/accessibility/` | axe checks and keyboard use | `npm run test:a11y` |
| `tests/visual/` | Screenshots | `npm run test:visual` |
| `tests/compatibility/` | Screen sizes; also runs `e2e` in all browsers | `npm run test:compat` |

## Write the first test

```ts
import { expect, test } from "../support";

test("[P0] a visitor can send a message", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Email").fill("tester@example.com");
  await page.getByRole("button", { name: "Send message" }).click();
  await expect(page.getByRole("heading", { name: "Thank you" })).toBeVisible();
});
```

Then add what goes wrong: empty and invalid input, both sides of each limit, a missing page.

| Good | Bad |
| :--- | :--- |
| `getByRole("button", { name: "Send" })` | `locator("div > button:nth-child(2)")`: breaks on every redesign |
| `await expect(x).toBeVisible()`: waits as needed | `waitForTimeout(3000)`: slow, and still fails sometimes |
| Checks what the user gets | Clicks through without checking anything |
| Creates its own data | Needs the previous test to run first |

## Local, dev, stage, production

The tests stay the same. Only `QA_ENV` and `BASE_URL` change:

```bash
python "$QA_HOME/scripts/qa.py" run . --env local --stage pr
BASE_URL=https://stage.example.com python "$QA_HOME/scripts/qa.py" run . --env stage --only e2e
```

In production only tests with `[prod-safe]` in the name run, and `tests/support.ts` blocks every page request except GET, HEAD and OPTIONS. It does not block `page.request`, WebSockets, or a GET that changes data, so also use a read-only test account. Production needs its own command in `qa.yaml`, as in `example/qa.yaml`.

**In CI:** copy `ci.yml` to `.github/workflows/qa.yml`. Every result then passes the same quality gate as all other apps.

## Good to know

- **Screenshots** depend on the operating system's fonts. Create them on the same system as CI with `npm run test:visual:update`, look at them, and commit them. Those in `example/` come from one Linux machine.
- **axe finds only part of all accessibility problems.** Also use `manual_qa/accessibility_manual_checklist.md`.
- **A page without any script** has nothing to unit test. Say so in `qa.yaml`:

  ```yaml
  waivers:
    unit: { reason: no scripts, approved_by: qa-lead, expires: 2027-06-30 }
    component: { reason: no scripts, approved_by: qa-lead, expires: 2027-06-30 }
  ```

- **No browser download possible?** Set `PW_CHROMIUM_PATH` to an installed Chromium and run `--project=chromium`.
- **Tested here:** Node.js 22 with Chromium, desktop and phone size. Firefox and WebKit are configured but were not run.
