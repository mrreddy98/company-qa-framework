// Package pricing works out what an order costs. Money is always whole cents, never float.
//
//   - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
//   - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
//   - An empty order, or a value outside those limits, is an error.
package pricing

import "errors"

const (
	discountThresholdCents = 10_000
	discountPercent        = 10
	maxPriceCents          = 10_000_000
	maxQuantity            = 999
)

var (
	ErrNoLines   = errors.New("order has no lines")
	ErrQuantity  = errors.New("quantity must be 1 to 999")
	ErrUnitPrice = errors.New("unit price must be 0 to 10000000 cents")
)

// Line is one product on the order.
type Line struct {
	UnitPriceCents int64
	Quantity       int64
}

// OrderTotal returns the amount to pay, in cents.
func OrderTotal(lines []Line) (int64, error) {
	if len(lines) == 0 {
		return 0, ErrNoLines
	}

	var subtotal int64
	for _, line := range lines {
		if line.Quantity < 1 || line.Quantity > maxQuantity {
			return 0, ErrQuantity
		}
		if line.UnitPriceCents < 0 || line.UnitPriceCents > maxPriceCents {
			return 0, ErrUnitPrice
		}
		subtotal += line.UnitPriceCents * line.Quantity
	}

	if subtotal < discountThresholdCents {
		return subtotal, nil
	}
	discount := (subtotal*discountPercent + 50) / 100 // +50 rounds half up
	return subtotal - discount, nil
}
