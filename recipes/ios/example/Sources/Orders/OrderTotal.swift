/// One product on the order.
public struct Line: Sendable {
  public let unitPriceCents: Int
  public let quantity: Int

  public init(_ unitPriceCents: Int, _ quantity: Int) {
    self.unitPriceCents = unitPriceCents
    self.quantity = quantity
  }
}

/// The order breaks a business rule.
public enum OrderError: Error {
  case noLines
  case quantity
  case unitPrice
}

/// Returns the amount to pay. Money is always whole cents (`Int`), never `Double`.
///
/// - Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.
/// - A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.
/// - An empty order, or a value outside those limits, is an error.
public func orderTotal(_ lines: [Line]) throws(OrderError) -> Int {
  if lines.isEmpty { throw .noLines }

  var subtotal = 0
  for line in lines {
    guard (1...999).contains(line.quantity) else { throw .quantity }
    guard (0...10_000_000).contains(line.unitPriceCents) else { throw .unitPrice }
    subtotal += line.unitPriceCents * line.quantity
  }

  if subtotal < 10_000 { return subtotal }
  let discount = (subtotal * 10 + 50) / 100  // +50 rounds half up
  return subtotal - discount
}
