package com.example.orders

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { OrderSummary(listOf(Line(10_005, 1)), onPay = {}) }
    }
}

/** Shows the total and a Pay button, or the reason why the order cannot be paid. */
@Composable
fun OrderSummary(lines: List<Line>, onPay: (Long) -> Unit) {
    val total = runCatching { orderTotal(lines) }
        .getOrElse { error ->
            if (error !is OrderException) throw error
            Text(error.message)
            return
        }
    Column {
        Text("Total: $total cents")
        Button(onClick = { onPay(total) }) { Text("Pay") }
    }
}
