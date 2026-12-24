//! Order total. Money is always whole cents (`i64`), never float.
//!
//! - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
//! - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
//! - An empty order, or a value outside those limits, is an error.

const DISCOUNT_THRESHOLD_CENTS: i64 = 10_000;
const DISCOUNT_PERCENT: i64 = 10;
const MAX_PRICE_CENTS: i64 = 10_000_000;
const MAX_QUANTITY: i64 = 999;

#[derive(Clone, Copy, Debug)]
pub struct Line {
    pub unit_price_cents: i64,
    pub quantity: i64,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum OrderError {
    NoLines,
    Quantity,
    UnitPrice,
}

/// Returns the amount to pay, in cents.
pub fn order_total(lines: &[Line]) -> Result<i64, OrderError> {
    if lines.is_empty() {
        return Err(OrderError::NoLines);
    }

    let mut subtotal = 0;
    for line in lines {
        if !(1..=MAX_QUANTITY).contains(&line.quantity) {
            return Err(OrderError::Quantity);
        }
        if !(0..=MAX_PRICE_CENTS).contains(&line.unit_price_cents) {
            return Err(OrderError::UnitPrice);
        }
        subtotal += line.unit_price_cents * line.quantity;
    }

    if subtotal < DISCOUNT_THRESHOLD_CENTS {
        return Ok(subtotal);
    }
    let discount = (subtotal * DISCOUNT_PERCENT + 50) / 100; // +50 rounds half up
    Ok(subtotal - discount)
}
