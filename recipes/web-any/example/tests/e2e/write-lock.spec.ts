import { blockWrites, expect, test } from "../support";

// Proves the production lock works before anyone relies on it.
test("[P0] the production lock blocks writes and allows reads", async ({ page, context }) => {
  await blockWrites(context);
  await page.goto("/");
  const send = (method: string) =>
    page.evaluate(
      (m) =>
        fetch("/", { method: m }).then(
          () => "sent",
          () => "blocked",
        ),
      method,
    );
  expect(await send("GET")).toBe("sent");
  for (const method of ["POST", "PUT", "PATCH", "DELETE"]) {
    expect(await send(method), method).toBe("blocked");
  }
});
