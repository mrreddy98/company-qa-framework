import { expect, test } from "../support";

// 320 px is the WCAG reflow limit; 640 and 641 are the two sides of the CSS breakpoint.
for (const { width, columns } of [
  { width: 320, columns: 1 },
  { width: 640, columns: 1 },
  { width: 641, columns: 2 },
  { width: 1920, columns: 2 },
]) {
  test(`[P1] at ${width}px the page has ${columns} column(s) and no sideways scroll`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 800 });
    await page.goto("/");

    const overflow = await page.evaluate(
      () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
    );
    expect(overflow).toBe(0);

    const form = await page.getByRole("button", { name: "Send message" }).boundingBox();
    const hours = await page.getByRole("heading", { name: "Opening hours" }).boundingBox();
    const sideBySide = hours!.y < form!.y;
    expect(sideBySide ? 2 : 1).toBe(columns);
  });
}
