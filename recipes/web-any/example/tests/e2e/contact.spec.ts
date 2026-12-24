import { expect, test } from "../support";

const VALID_EMAIL = "tester@example.com";

test.beforeEach(async ({ page }) => {
  await page.goto("/");
});

test("[P0] [prod-safe] the contact form is shown", async ({ page }) => {
  await expect(page.getByRole("heading", { name: "Contact us" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Send message" })).toBeEnabled();
});

test("[P0] a visitor can send a message", async ({ page }) => {
  await page.getByLabel("Email").fill(VALID_EMAIL);
  await page.getByLabel("Message").fill("Please call me back.");
  await page.getByRole("button", { name: "Send message" }).click();

  await expect(page).toHaveURL(/thanks\.html/);
  await expect(page.getByRole("heading", { name: "Thank you" })).toBeVisible();
});

// Negative: bad input must keep the visitor on the form.
for (const { name, email, message, invalid } of [
  { name: "empty email", email: "", message: "Please call me back.", invalid: "Email" },
  { name: "malformed email", email: "tester@", message: "Please call me back.", invalid: "Email" },
  { name: "empty message", email: VALID_EMAIL, message: "", invalid: "Message" },
]) {
  test(`[P1] the form rejects ${name}`, async ({ page }) => {
    await page.getByLabel("Email").fill(email);
    await page.getByLabel("Message").fill(message);
    await page.getByRole("button", { name: "Send message" }).click();

    await expect(page).not.toHaveURL(/thanks/);
    await expect(page.getByLabel(invalid)).toBeFocused();
    await expect(page.locator(":invalid:not(form)")).toHaveCount(1);
  });
}

// Boundary: test both sides of each limit. Real key presses are needed for minlength.
for (const { length, accepted } of [
  { length: 9, accepted: false },
  { length: 10, accepted: true },
  { length: 200, accepted: true },
]) {
  test(`[P1] a ${length} character message is ${accepted ? "accepted" : "rejected"}`, async ({
    page,
  }) => {
    await page.getByLabel("Email").fill(VALID_EMAIL);
    await page.getByLabel("Message").pressSequentially("a".repeat(length));
    await page.getByRole("button", { name: "Send message" }).click();

    if (accepted) await expect(page).toHaveURL(/thanks/);
    else await expect(page.getByLabel("Message")).toBeFocused();
  });
}

test("typing stops at 200 characters", async ({ page }) => {
  const message = page.getByLabel("Message");
  await message.pressSequentially("a".repeat(201));
  await expect(message).toHaveValue("a".repeat(200));
});

test("[P1] an unknown address shows a helpful 404 page", async ({ page }) => {
  const response = await page.goto("/no-such-page");
  expect(response?.status()).toBe(404);
  await page.getByRole("link", { name: "Back to contact page" }).click();
  await expect(page.getByRole("heading", { name: "Contact us" })).toBeVisible();
});

test("the form still works when the stylesheet fails to load", async ({ page }) => {
  await page.route("**/styles.css", (route) => route.abort());
  await page.reload();
  await expect(page.getByRole("button", { name: "Send message" })).toBeVisible();
});
