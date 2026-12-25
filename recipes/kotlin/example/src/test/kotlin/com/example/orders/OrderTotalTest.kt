package com.example.orders

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertThrows
import org.junit.jupiter.api.DynamicTest.dynamicTest
import org.junit.jupiter.api.TestFactory

// Each case is a dynamic test, because a Kotlin function name cannot contain [ or ].
class OrderTotalTest {
    private fun total(name: String, expectedCents: Long, vararg lines: Line) =
        dynamicTest(name) { assertEquals(expectedCents, orderTotal(lines.toList())) }

    private fun rejects(name: String, reason: String, vararg lines: Line) =
        dynamicTest(name) {
            val error = assertThrows(OrderException::class.java) { orderTotal(lines.toList()) }
            assertEquals(reason, error.message)
        }

    @TestFactory
    fun totals() = listOf(
        total("[P0] adds up lines", 4_498, Line(1_999, 2), Line(500, 1)),
        total("[P0] just below discount", 9_999, Line(9_999, 1)),
        total("[P0] exactly at discount", 9_000, Line(10_000, 1)),
        // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        total("[P0] half cent rounds up", 9_004, Line(10_005, 1)),
        total("below half rounds down", 9_004, Line(10_004, 1)),
        total("free item", 0, Line(0, 1)),
        total("largest quantity", 999, Line(1, 999)),
        total("largest price", 9_000_000, Line(10_000_000, 1)),
    )

    @TestFactory
    fun badOrders() = listOf(
        rejects("[P1] empty order", "order has no lines"),
        rejects("[P1] quantity zero", "quantity must be 1 to 999", Line(100, 0)),
        rejects("[P1] price negative", "unit price must be 0 to 10000000 cents", Line(-1, 1)),
        rejects("quantity negative", "quantity must be 1 to 999", Line(100, -1)),
        rejects("quantity too large", "quantity must be 1 to 999", Line(100, 1_000)),
        rejects("price too large", "unit price must be 0 to 10000000 cents", Line(10_000_001, 1)),
        rejects("second line is bad", "quantity must be 1 to 999", Line(100, 1), Line(100, 0)),
    )
}
