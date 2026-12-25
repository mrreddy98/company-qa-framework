#include "order_total.h"

#include <gtest/gtest.h>

#include <vector>

// GoogleTest names allow only letters and digits. CMakeLists.txt turns the suite names
// P0_... and P1_... into the [P0] and [P1] labels that the QA gate reads.

static int64_t total_of(const std::vector<order_line>& lines) {
    int64_t total = -1;
    EXPECT_EQ(order_total(lines.data(), lines.size(), &total), ORDER_OK);
    return total;
}

static order_status status_of(const std::vector<order_line>& lines) {
    int64_t total = -1;
    const order_status status = order_total(lines.data(), lines.size(), &total);
    EXPECT_EQ(total, -1) << "the total must be left unchanged on an error";
    return status;
}

TEST(P0_OrderTotal, AddsUpLines) { EXPECT_EQ(total_of({{1999, 2}, {500, 1}}), 4498); }
TEST(P0_OrderTotal, JustBelowDiscount) { EXPECT_EQ(total_of({{9999, 1}}), 9999); }
TEST(P0_OrderTotal, ExactlyAtDiscount) { EXPECT_EQ(total_of({{10000, 1}}), 9000); }
// 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
TEST(P0_OrderTotal, HalfCentRoundsUp) { EXPECT_EQ(total_of({{10005, 1}}), 9004); }
TEST(OrderTotal, BelowHalfRoundsDown) { EXPECT_EQ(total_of({{10004, 1}}), 9004); }
TEST(OrderTotal, FreeItem) { EXPECT_EQ(total_of({{0, 1}}), 0); }
TEST(OrderTotal, LargestQuantity) { EXPECT_EQ(total_of({{1, 999}}), 999); }
TEST(OrderTotal, LargestPrice) { EXPECT_EQ(total_of({{10000000, 1}}), 9000000); }

TEST(P1_OrderRejects, EmptyOrder) { EXPECT_EQ(status_of({}), ORDER_NO_LINES); }
TEST(P1_OrderRejects, QuantityZero) { EXPECT_EQ(status_of({{100, 0}}), ORDER_BAD_QUANTITY); }
TEST(P1_OrderRejects, PriceNegative) { EXPECT_EQ(status_of({{-1, 1}}), ORDER_BAD_UNIT_PRICE); }
TEST(OrderRejects, QuantityNegative) { EXPECT_EQ(status_of({{100, -1}}), ORDER_BAD_QUANTITY); }
TEST(OrderRejects, QuantityTooLarge) { EXPECT_EQ(status_of({{100, 1000}}), ORDER_BAD_QUANTITY); }
TEST(OrderRejects, PriceTooLarge) {
    EXPECT_EQ(status_of({{10000001, 1}}), ORDER_BAD_UNIT_PRICE);
}
TEST(OrderRejects, SecondLineIsBad) {
    EXPECT_EQ(status_of({{100, 1}, {100, 0}}), ORDER_BAD_QUANTITY);
}
