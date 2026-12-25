import { describe, expect, test } from "vitest";
import { quantityError } from "./quantity";

describe("quantityError", () => {
  // Boundary: the last valid and first invalid value on each side.
  test.each(["1", "2", "98", "99", " 5 "])("[P0] accepts %j", (raw) => {
    expect(quantityError(raw)).toBeNull();
  });

  test.each(["0", "100", "-1"])("[P0] rejects out of range %j", (raw) => {
    expect(quantityError(raw)).toBe("Enter a number from 1 to 99");
  });

  test.each(["", " ", "abc", "1.5", "1e1", "0x10"])("[P1] rejects %j as not whole", (raw) => {
    expect(quantityError(raw)).toBe("Enter a whole number");
  });
});
