package com.example.orders;

import java.util.List;

/**
 * Order total. Money is always whole cents ({@code long}), never {@code double}.
 *
 * <ul>
 *   <li>Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
 *   <li>A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
 *   <li>An empty order, or a value outside those limits, is an error.
 * </ul>
 */
public final class OrderTotal {
    private static final long DISCOUNT_THRESHOLD_CENTS = 10_000;
    private static final long DISCOUNT_PERCENT = 10;
    private static final long MAX_PRICE_CENTS = 10_000_000;
    private static final int MAX_QUANTITY = 999;

    private OrderTotal() {}

    public record Line(long unitPriceCents, int quantity) {}

    /** Returns the amount to pay, in cents. */
    public static long of(List<Line> lines) {
        if (lines.isEmpty()) {
            throw new OrderException("order has no lines");
        }

        long subtotal = 0;
        for (Line line : lines) {
            if (line.quantity() < 1 || line.quantity() > MAX_QUANTITY) {
                throw new OrderException("quantity must be 1 to 999");
            }
            if (line.unitPriceCents() < 0 || line.unitPriceCents() > MAX_PRICE_CENTS) {
                throw new OrderException("unit price must be 0 to 10000000 cents");
            }
            subtotal += line.unitPriceCents() * line.quantity();
        }

        if (subtotal < DISCOUNT_THRESHOLD_CENTS) {
            return subtotal;
        }
        long discount = (subtotal * DISCOUNT_PERCENT + 50) / 100; // +50 rounds half up
        return subtotal - discount;
    }
}
