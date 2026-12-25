# frozen_string_literal: true

# Order total. Money is always whole cents (Integer), never Float.
#
# - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
# - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
# - An empty order, or a value outside those limits, is an error.
module OrderTotal
  DISCOUNT_THRESHOLD_CENTS = 10_000
  DISCOUNT_PERCENT = 10
  PRICE_RANGE = (0..10_000_000)
  QUANTITY_RANGE = (1..999)

  # The order breaks a business rule.
  class OrderError < StandardError; end

  Line = Struct.new(:unit_price_cents, :quantity)

  # Returns the amount to pay, in cents.
  def self.call(lines)
    raise OrderError, "order has no lines" if lines.empty?

    subtotal = lines.sum { |line| line_total(line) }
    return subtotal if subtotal < DISCOUNT_THRESHOLD_CENTS

    discount = ((subtotal * DISCOUNT_PERCENT) + 50) / 100 # +50 rounds half up
    subtotal - discount
  end

  def self.line_total(line)
    # Ruby would accept 10.5 here, so the type is checked as well as the range.
    raise OrderError, "money and quantity must be whole numbers" unless line.to_a.all?(Integer)
    raise OrderError, "quantity must be 1 to 999" unless QUANTITY_RANGE.cover?(line.quantity)
    raise OrderError, "unit price must be 0 to 10000000 cents" unless PRICE_RANGE.cover?(line.unit_price_cents)

    line.unit_price_cents * line.quantity
  end
  private_class_method :line_total
end
