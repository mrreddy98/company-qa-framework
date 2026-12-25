import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "../support";

const WCAG_22_AA = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

for (const path of ["/", "/thanks.html", "/404.html"]) {
  test(`[P1] ${path} has no automatic WCAG 2.2 AA violations`, async ({ page }) => {
    await page.goto(path);
    const { violations } = await new AxeBuilder({ page }).withTags(WCAG_22_AA).analyze();
    expect(violations.map((v) => `${v.id}: ${v.nodes[0]?.html}`)).toEqual([]);
  });
}

test("axe reports a missing label, so the checks above can fail", async ({ page }) => {
  await page.goto("/");
  await page.locator('label[for="email"]').evaluate((label) => label.remove());
  const { violations } = await new AxeBuilder({ page }).withTags(WCAG_22_AA).analyze();
  expect(violations.map((v) => v.id)).toContain("label");
});

test("[P0] the form can be completed with the keyboard only", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Email").focus();
  await page.keyboard.type("tester@example.com");
  await page.keyboard.press("Tab");
  await page.keyboard.type("Please call me back.");
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button", { name: "Send message" })).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/thanks/);
});
