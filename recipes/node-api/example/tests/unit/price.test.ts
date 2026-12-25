import { expect, test } from "vitest";
import { totalCents } from "../../src/price.ts";

// Boundary: both sides of the discount limit and of the allowed range.
test.each([
  { quantity: 1, total: 250 },
  { quantity: 9, total: 2250 },
  { quantity: 10, total: 2250 },
  { quantity: 99, total: 22275 },
])("[P0] $quantity items cost $total cents", ({ quantity, total }) => {
  expect(totalCents(quantity, 250)).toBe(total);
});

test("a discount is rounded to a whole cent", () => {
  expect(totalCents(11, 33)).toBe(327); // 326.7
});

test.each([0, -1, 100, 1.5, Number.NaN])("[P1] quantity %d is refused", (quantity) => {
  expect(() => totalCents(quantity, 250)).toThrow(RangeError);
});
