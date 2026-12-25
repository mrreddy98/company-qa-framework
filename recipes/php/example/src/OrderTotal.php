<?php

declare(strict_types=1);

namespace Orders;

/**
 * Order total. Money is always whole cents (int), never float.
 *
 * - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
 * - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
 * - An empty order, or a value outside those limits, is an error.
 */
final class OrderTotal
{
    private const int DISCOUNT_THRESHOLD_CENTS = 10_000;
    private const int DISCOUNT_PERCENT = 10;
    private const int MAX_PRICE_CENTS = 10_000_000;
    private const int MAX_QUANTITY = 999;

    /**
     * Returns the amount to pay, in cents.
     *
     * @param list<Line> $lines
     */
    public static function of(array $lines): int
    {
        if ($lines === []) {
            throw new OrderException('order has no lines');
        }

        $subtotal = 0;
        foreach ($lines as $line) {
            if ($line->quantity < 1 || $line->quantity > self::MAX_QUANTITY) {
                throw new OrderException('quantity must be 1 to 999');
            }
            if ($line->unitPriceCents < 0 || $line->unitPriceCents > self::MAX_PRICE_CENTS) {
                throw new OrderException('unit price must be 0 to 10000000 cents');
            }
            $subtotal += $line->unitPriceCents * $line->quantity;
        }

        if ($subtotal < self::DISCOUNT_THRESHOLD_CENTS) {
            return $subtotal;
        }
        $discount = intdiv($subtotal * self::DISCOUNT_PERCENT + 50, 100); // +50 rounds half up

        return $subtotal - $discount;
    }
}
