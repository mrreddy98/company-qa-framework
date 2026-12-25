import { expect, test as base, type Page } from "@playwright/test";
import { startServer } from "./server";

const test = base.extend<{ server: Awaited<ReturnType<typeof startServer>> }>({
  server: async ({}, use) => {
    const server = await startServer();
    await use(server);
    server.stop();
  },
});

/** Open the app and wait until the service worker controls the page. */
async function openInstalled(page: Page, url: string) {
  await page.goto(url);
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
}

const checkForUpdate = (page: Page) =>
  page.evaluate(async () => void (await (await navigator.serviceWorker.ready).update()));

const updateButton = (page: Page) => page.getByRole("button", { name: "Update available" });

test("[P0] the app opens after a reload without network", async ({ page, server }) => {
  await openInstalled(page, server.url);
  server.stop();
  await page.reload();
  await expect(page.getByRole("heading", { name: "Offline notes" })).toBeVisible();
});

test("[P1] a page that was never saved explains that you are offline", async ({ page, server }) => {
  await openInstalled(page, server.url);
  server.stop();
  await page.goto(`${server.url}/other`);
  await expect(page.getByRole("heading", { name: "You are offline" })).toBeVisible();
  await page.getByRole("link", { name: "Back to your notes" }).click();
  await expect(page.getByRole("heading", { name: "Offline notes" })).toBeVisible();
});

test("[P0] an update waits for the user, then replaces the old version", async ({
  page,
  server,
}) => {
  await openInstalled(page, server.url);
  server.state.version = "2";
  await checkForUpdate(page);
  await expect(updateButton(page)).toBeVisible();
  await expect(page.getByText("Version 1")).toBeVisible();

  await updateButton(page).click();
  await expect(page.getByText("Version 2")).toBeVisible();
  await expect(updateButton(page)).toBeHidden();
  await expect.poll(() => page.evaluate(() => caches.keys())).toEqual(["notes-2"]);
});

test("[P0] a broken update leaves the old version working offline", async ({ page, server }) => {
  await openInstalled(page, server.url);
  server.state.version = "2";
  server.state.broken = "/app.js";
  await checkForUpdate(page).catch(() => {}); // the browser may report the failed install
  await page.waitForFunction(async () => !(await navigator.serviceWorker.ready).installing);
  await expect(updateButton(page)).toBeHidden();

  server.stop();
  await page.reload();
  await expect(page.getByText("Version 1")).toBeVisible();
});

test("no update is offered when nothing changed", async ({ page, server }) => {
  await openInstalled(page, server.url);
  await checkForUpdate(page);
  await expect(updateButton(page)).toBeHidden();
});

test("[P1] the manifest is complete and its icons have the stated size", async ({
  page,
  server,
}) => {
  await page.goto(server.url);
  const href = await page.locator('link[rel="manifest"]').getAttribute("href");
  const response = await page.request.get(server.url + href);
  expect(response.headers()["content-type"]).toContain("application/manifest+json");
  const manifest = await response.json();
  expect(manifest).toMatchObject({ name: expect.stringMatching(/./), display: "standalone" });
  expect((await page.request.get(server.url + manifest.start_url)).status()).toBe(200);

  const actual = await page.evaluate(
    (icons: { src: string }[]) =>
      Promise.all(
        icons.map(async ({ src }) => {
          const image = await createImageBitmap(await (await fetch(src)).blob());
          return `${image.width}x${image.height}`;
        }),
      ),
    manifest.icons,
  );
  expect(actual).toEqual(manifest.icons.map((icon: { sizes: string }) => icon.sizes));
  expect(actual).toEqual(expect.arrayContaining(["192x192", "512x512"]));
});

/** Reasons why Chromium would not offer to install the app. */
async function installProblems(page: Page) {
  const devtools = await page.context().newCDPSession(page);
  const { installabilityErrors } = await devtools.send("Page.getInstallabilityErrors");
  // Every Playwright context is a private window, which can never install apps.
  return installabilityErrors.map((e) => e.errorId).filter((id) => id !== "in-incognito");
}

test("[P1] Chromium finds no reason against installing", async ({ page, server }) => {
  await openInstalled(page, server.url);
  expect(await installProblems(page)).toEqual([]);
});

test("a manifest without icons is reported, so the check above can fail", async ({
  page,
  server,
}) => {
  await page.route("**/manifest.webmanifest", (route) =>
    route.fulfill({ contentType: "application/manifest+json", json: { name: "x" } }),
  );
  await page.goto(server.url);
  expect(await installProblems(page)).not.toEqual([]);
});
