package com.example.orders

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import org.junit.runner.RunWith
import org.junit.runners.Parameterized
import org.junit.runners.Parameterized.Parameters

// Kotlin function names cannot contain [ or ], so the [P0] label is part of the parameter name.

@RunWith(Parameterized::class)
class OrderTotalTest(
    @Suppress("unused") private val name: String,
    private val lines: List<Line>,
    private val expectedCents: Long,
) {
    @Test
    fun total() = assertEquals(expectedCents, orderTotal(lines))

    companion object {
        @JvmStatic
        @Parameters(name = "{0}")
        fun cases() = listOf(
            arrayOf("[P0] adds up lines", listOf(Line(1_999, 2), Line(500, 1)), 4_498L),
            arrayOf("[P0] just below discount", listOf(Line(9_999, 1)), 9_999L),
            arrayOf("[P0] exactly at discount", listOf(Line(10_000, 1)), 9_000L),
            // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
            arrayOf("[P0] half cent rounds up", listOf(Line(10_005, 1)), 9_004L),
            arrayOf("below half rounds down", listOf(Line(10_004, 1)), 9_004L),
            arrayOf("free item", listOf(Line(0, 1)), 0L),
            arrayOf("largest quantity", listOf(Line(1, 999)), 999L),
            arrayOf("largest price", listOf(Line(10_000_000, 1)), 9_000_000L),
        )
    }
}

@RunWith(Parameterized::class)
class BadOrderTest(
    @Suppress("unused") private val name: String,
    private val lines: List<Line>,
    private val reason: String,
) {
    @Test
    fun rejects() {
        val error = assertThrows(OrderException::class.java) { orderTotal(lines) }
        assertEquals(reason, error.message)
    }

    companion object {
        private const val BAD_QUANTITY = "quantity must be 1 to 999"
        private const val BAD_PRICE = "unit price must be 0 to 10000000 cents"

        @JvmStatic
        @Parameters(name = "{0}")
        fun cases() = listOf(
            arrayOf("[P1] empty order", emptyList<Line>(), "order has no lines"),
            arrayOf("[P1] quantity zero", listOf(Line(100, 0)), BAD_QUANTITY),
            arrayOf("[P1] price negative", listOf(Line(-1, 1)), BAD_PRICE),
            arrayOf("quantity negative", listOf(Line(100, -1)), BAD_QUANTITY),
            arrayOf("quantity too large", listOf(Line(100, 1_000)), BAD_QUANTITY),
            arrayOf("price too large", listOf(Line(10_000_001, 1)), BAD_PRICE),
            arrayOf("second line is bad", listOf(Line(100, 1), Line(100, 0)), BAD_QUANTITY),
        )
    }
}
