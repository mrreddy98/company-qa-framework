package com.example.orders

import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.ParameterizedRobolectricTestRunner
import org.robolectric.ParameterizedRobolectricTestRunner.Parameters
import org.robolectric.annotation.Config

/** Runs the real screen on the JVM through Robolectric, so no emulator is needed. */
@RunWith(ParameterizedRobolectricTestRunner::class)
@Config(sdk = [35])
class OrderSummaryTest(
    @Suppress("unused") private val name: String,
    private val lines: List<Line>,
    private val text: String,
    private val paidCents: List<Long>,
) {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun shows() {
        val paid = mutableListOf<Long>()
        compose.setContent { OrderSummary(lines, onPay = paid::add) }

        compose.onNodeWithText(text).assertIsDisplayed()
        compose.onAllNodesWithText("Pay").assertCountEquals(paidCents.size)
        if (paidCents.isNotEmpty()) compose.onNodeWithText("Pay").performClick()
        assertEquals(paidCents, paid)
    }

    companion object {
        @JvmStatic
        @Parameters(name = "{0}")
        fun cases() = listOf(
            arrayOf("[P0] pays the discounted total", listOf(Line(10_005, 1)), "Total: 9004 cents", listOf(9_004L)),
            arrayOf("[P1] explains a bad order", emptyList<Line>(), "order has no lines", emptyList<Long>()),
        )
    }
}
