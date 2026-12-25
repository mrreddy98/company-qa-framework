/**
 * Order total. Money is always whole cents, never a fraction.
 *
 * - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
 * - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
 * - An empty order, or a value outside those limits, is an error.
 */
const DISCOUNT_THRESHOLD_CENTS = 10_000;
const DISCOUNT_PERCENT = 10;
const MAX_PRICE_CENTS = 10_000_000;
const MAX_QUANTITY = 999;

export interface Line {
  unitPriceCents: number;
  quantity: number;
}

export class OrderError extends Error {}

/** A JavaScript number can hold 10.5 or NaN, so check for a whole number as well as the range. */
function isWholeNumberBetween(value: number, min: number, max: number): boolean {
  return Number.isSafeInteger(value) && value >= min && value <= max;
}

/** Returns the amount to pay, in cents. */
export function orderTotal(lines: readonly Line[]): number {
  if (lines.length === 0) {
    throw new OrderError('order has no lines');
  }

  let subtotal = 0;
  for (const line of lines) {
    if (!isWholeNumberBetween(line.quantity, 1, MAX_QUANTITY)) {
      throw new OrderError('quantity must be 1 to 999');
    }
    if (!isWholeNumberBetween(line.unitPriceCents, 0, MAX_PRICE_CENTS)) {
      throw new OrderError('unit price must be 0 to 10000000 cents');
    }
    subtotal += line.unitPriceCents * line.quantity;
  }

  if (subtotal < DISCOUNT_THRESHOLD_CENTS) {
    return subtotal;
  }
  const discount = Math.floor((subtotal * DISCOUNT_PERCENT + 50) / 100); // +50 rounds half up
  return subtotal - discount;
}

/** 9004 becomes "90.04", using text only so that no fraction is ever calculated. */
export function formatCents(cents: number): string {
  const digits = String(cents).padStart(3, '0');
  return `${digits.slice(0, -2)}.${digits.slice(-2)}`;
}
