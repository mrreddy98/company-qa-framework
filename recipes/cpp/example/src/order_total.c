#include "order_total.h"

enum {
    DISCOUNT_THRESHOLD_CENTS = 10000,
    DISCOUNT_PERCENT = 10,
    MAX_PRICE_CENTS = 10000000,
    MAX_QUANTITY = 999
};

order_status order_total(const order_line *lines, size_t count, int64_t *total_cents) {
    if (count == 0) {
        return ORDER_NO_LINES;
    }

    int64_t subtotal = 0;
    for (size_t i = 0; i < count; i++) {
        if (lines[i].quantity < 1 || lines[i].quantity > MAX_QUANTITY) {
            return ORDER_BAD_QUANTITY;
        }
        if (lines[i].unit_price_cents < 0 || lines[i].unit_price_cents > MAX_PRICE_CENTS) {
            return ORDER_BAD_UNIT_PRICE;
        }
        subtotal += lines[i].unit_price_cents * lines[i].quantity;
    }

    int64_t discount = 0;
    if (subtotal >= DISCOUNT_THRESHOLD_CENTS) {
        discount = (subtotal * DISCOUNT_PERCENT + 50) / 100; /* +50 rounds half up */
    }
    *total_cents = subtotal - discount;
    return ORDER_OK;
}
