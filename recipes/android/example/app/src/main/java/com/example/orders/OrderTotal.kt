package com.example.orders

/**
 * Order total. Money is always whole cents (Long), never Double.
 *
 * - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
 * - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
 * - An empty order, or a value outside those limits, is an error.
 */
private const val DISCOUNT_THRESHOLD_CENTS = 10_000L
private const val DISCOUNT_PERCENT = 10L
private val PRICE_RANGE = 0L..10_000_000L
private val QUANTITY_RANGE = 1..999

data class Line(val unitPriceCents: Long, val quantity: Int)

/** The order breaks a business rule. */
class OrderException(override val message: String) : RuntimeException(message)

/** Returns the amount to pay, in cents. */
fun orderTotal(lines: List<Line>): Long {
    if (lines.isEmpty()) throw OrderException("order has no lines")

    val subtotal = lines.sumOf { line ->
        if (line.quantity !in QUANTITY_RANGE) throw OrderException("quantity must be 1 to 999")
        if (line.unitPriceCents !in PRICE_RANGE) {
            throw OrderException("unit price must be 0 to 10000000 cents")
        }
        line.unitPriceCents * line.quantity
    }

    if (subtotal < DISCOUNT_THRESHOLD_CENTS) return subtotal
    val discount = (subtotal * DISCOUNT_PERCENT + 50) / 100 // +50 rounds half up
    return subtotal - discount
}
