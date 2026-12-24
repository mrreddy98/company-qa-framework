/// One product on the order.
class Line {
  const Line(this.unitPriceCents, this.quantity);

  final int unitPriceCents;
  final int quantity;
}

/// The order breaks a business rule.
class OrderException implements Exception {
  const OrderException(this.message);

  final String message;
}

/// Returns the amount to pay. Money is always whole cents (`int`), never `double`.
///
/// - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
/// - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
/// - An empty order, or a value outside those limits, is an error.
int orderTotal(List<Line> lines) {
  if (lines.isEmpty) throw const OrderException('order has no lines');

  var subtotal = 0;
  for (final line in lines) {
    if (line.quantity < 1 || line.quantity > 999) {
      throw const OrderException('quantity must be 1 to 999');
    }
    if (line.unitPriceCents < 0 || line.unitPriceCents > 10000000) {
      throw const OrderException('unit price must be 0 to 10000000 cents');
    }
    subtotal += line.unitPriceCents * line.quantity;
  }

  if (subtotal < 10000) return subtotal;
  final discount = (subtotal * 10 + 50) ~/ 100; // +50 rounds half up
  return subtotal - discount;
}
