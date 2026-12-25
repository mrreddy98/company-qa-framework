export const MAX_QUANTITY = 99;
const DISCOUNT_FROM = 10;

/** Total in cents. Whole cents avoid the rounding errors of decimal numbers. */
export function totalCents(quantity: number, unitCents: number): number {
  if (!Number.isInteger(quantity) || quantity < 1 || quantity > MAX_QUANTITY) {
    throw new RangeError(`quantity must be a whole number from 1 to ${MAX_QUANTITY}`);
  }
  const full = quantity * unitCents;
  return quantity >= DISCOUNT_FROM ? Math.round(full * 0.9) : full;
}
