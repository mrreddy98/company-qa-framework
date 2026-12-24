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

export class OrderError extends Error {}

/**
 * Returns the amount to pay, in cents.
 *
 * @param {{ unitPriceCents: number, quantity: number }[]} lines
 */
export function orderTotal(lines) {
  if (lines.length === 0) {
    throw new OrderError('order has no lines');
  }

  let subtotal = 0;
  for (const { unitPriceCents, quantity } of lines) {
    if (!Number.isSafeInteger(quantity) || quantity < 1 || quantity > MAX_QUANTITY) {
      throw new OrderError('quantity must be 1 to 999');
    }
    if (!Number.isSafeInteger(unitPriceCents) || unitPriceCents < 0 || unitPriceCents > MAX_PRICE_CENTS) {
      throw new OrderError('unit price must be 0 to 10000000 cents');
    }
    subtotal += unitPriceCents * quantity;
  }

  if (subtotal < DISCOUNT_THRESHOLD_CENTS) {
    return subtotal;
  }
  const discount = Math.floor((subtotal * DISCOUNT_PERCENT + 50) / 100); // +50 rounds half up
  return subtotal - discount;
}
