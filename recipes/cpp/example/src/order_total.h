/*
 * Order total. Money is always whole cents (int64_t), never float.
 *
 * - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
 * - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
 * - An empty order, or a value outside those limits, is an error.
 */
#ifndef ORDER_TOTAL_H
#define ORDER_TOTAL_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" { /* lets C++ code, such as the tests, call this C function */
#endif

typedef struct {
    int64_t unit_price_cents;
    int64_t quantity;
} order_line;

typedef enum {
    ORDER_OK = 0,
    ORDER_NO_LINES,
    ORDER_BAD_QUANTITY,
    ORDER_BAD_UNIT_PRICE
} order_status;

/* Writes the amount to pay, in cents, to *total_cents. On an error it is left unchanged. */
order_status order_total(const order_line *lines, size_t count, int64_t *total_cents);

#ifdef __cplusplus
}
#endif

#endif
