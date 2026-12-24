import { expect, test } from "../support";

for (const { name, width } of [
  { name: "phone", width: 360 },
  { name: "desktop", width: 1280 },
]) {
  test(`contact page looks right on ${name}`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/");
    await expect(page).toHaveScreenshot(`contact-${name}.png`, { fullPage: true });
  });
}

test("the form shows a visible focus ring", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Email").focus();
  // The ring is drawn outside the field, so take the whole form. It is thin: allow few pixels.
  await expect(page.locator("form")).toHaveScreenshot("form-focused.png", { maxDiffPixels: 50 });
});
