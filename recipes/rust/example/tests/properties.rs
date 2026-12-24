//! Property test: proptest invents the orders, we state what must always be true.

use orders::{Line, order_total};
use proptest::prelude::*;

proptest! {
    #[test]
    fn total_is_never_negative_or_above_the_subtotal(
        price in 0_i64..=10_000_000,
        quantity in 1_i64..=999,
    ) {
        let total = order_total(&[Line { unit_price_cents: price, quantity }]).unwrap();
        prop_assert!((0..=price * quantity).contains(&total));
    }
}
