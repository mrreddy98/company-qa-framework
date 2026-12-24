import { expect, test } from "../support";

// The backend is faked here so the example runs alone. In your app, keep at least one
// [P0] journey that talks to a real test backend.
test("[P0] a customer can place an order", async ({ page }) => {
  await page.route("**/api/orders", (route) => route.fulfill({ status: 201, json: { id: "A-1" } }));
  await page.goto("/");
  await page.getByLabel("Quantity").fill("3");
  await page.getByRole("button", { name: "Place order" }).click();
  await expect(page.getByRole("status")).toHaveText("Order A-1 placed");
});

test("[P0] a server failure is shown to the customer", async ({ page }) => {
  await page.route("**/api/orders", (route) => route.fulfill({ status: 503 }));
  await page.goto("/");
  await page.getByRole("button", { name: "Place order" }).click();
  await expect(page.getByRole("alert")).toContainText("not placed");
});

// Tailwind: jsdom does not load the generated CSS, so check styles in a real browser.
for (const { width, fullWidth } of [
  { width: 639, fullWidth: true },
  { width: 640, fullWidth: false },
]) {
  test(`[P1] at ${width}px the button is ${fullWidth ? "full width" : "compact"}`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/");
    const button = await page.getByRole("button", { name: "Place order" }).boundingBox();
    const input = await page.getByLabel("Quantity").boundingBox();
    expect(button!.width === input!.width).toBe(fullWidth);
  });
}
