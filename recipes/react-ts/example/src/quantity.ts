export const MIN_QUANTITY = 1;
export const MAX_QUANTITY = 99;

/** Return an error message for the user, or null when the quantity is valid. */
export function quantityError(raw: string): string | null {
  if (!/^-?\d+$/.test(raw.trim())) return "Enter a whole number";
  const quantity = Number(raw);
  if (quantity < MIN_QUANTITY || quantity > MAX_QUANTITY) {
    return `Enter a number from ${MIN_QUANTITY} to ${MAX_QUANTITY}`;
  }
  return null;
}
