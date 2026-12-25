package com.example.orders;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.junit.jupiter.params.provider.Arguments.arguments;

import com.example.orders.OrderTotal.Line;
import java.util.List;
import java.util.stream.Stream;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

class OrderTotalTest {

    static Stream<Arguments> totals() {
        return Stream.of(
                arguments("[P0] adds up lines", List.of(new Line(1_999, 2), new Line(500, 1)), 4_498),
                arguments("[P0] just below discount", List.of(new Line(9_999, 1)), 9_999),
                arguments("[P0] exactly at discount", List.of(new Line(10_000, 1)), 9_000),
                // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
                arguments("[P0] half cent rounds up", List.of(new Line(10_005, 1)), 9_004),
                arguments("below half rounds down", List.of(new Line(10_004, 1)), 9_004),
                arguments("free item", List.of(new Line(0, 1)), 0),
                arguments("largest quantity", List.of(new Line(1, 999)), 999),
                arguments("largest price", List.of(new Line(10_000_000, 1)), 9_000_000));
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("totals")
    void total(String name, List<Line> lines, long expectedCents) {
        assertThat(OrderTotal.of(lines)).isEqualTo(expectedCents);
    }

    static Stream<Arguments> badOrders() {
        return Stream.of(
                arguments("[P1] empty order", List.of(), "no lines"),
                arguments("[P1] quantity zero", List.of(new Line(100, 0)), "quantity"),
                arguments("[P1] price negative", List.of(new Line(-1, 1)), "unit price"),
                arguments("quantity negative", List.of(new Line(100, -1)), "quantity"),
                arguments("quantity too large", List.of(new Line(100, 1_000)), "quantity"),
                arguments("price too large", List.of(new Line(10_000_001, 1)), "unit price"),
                arguments("second line is bad", List.of(new Line(100, 1), new Line(100, 0)), "quantity"));
    }

    @ParameterizedTest(name = "{0}")
    @MethodSource("badOrders")
    void rejects(String name, List<Line> lines, String message) {
        assertThatThrownBy(() -> OrderTotal.of(lines))
                .isInstanceOf(OrderException.class)
                .hasMessageContaining(message);
    }
}
