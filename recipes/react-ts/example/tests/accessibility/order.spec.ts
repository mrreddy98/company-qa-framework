import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "../support";

const WCAG_22_AA = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

// Check every state. Error colours are where contrast usually breaks.
for (const { state, quantity } of [
  { state: "initial", quantity: null },
  { state: "error", quantity: "100" },
]) {
  test(`[P1] the ${state} state has no automatic WCAG 2.2 AA violations`, async ({ page }) => {
    await page.goto("/");
    if (quantity) {
      await page.getByLabel("Quantity").fill(quantity);
      await page.getByRole("button", { name: "Place order" }).click();
      await expect(page.getByText("Enter a number from 1 to 99")).toBeVisible();
    }
    const { violations } = await new AxeBuilder({ page }).withTags(WCAG_22_AA).analyze();
    expect(violations.map((v) => `${v.id}: ${v.nodes[0]?.html}`)).toEqual([]);
  });
}
