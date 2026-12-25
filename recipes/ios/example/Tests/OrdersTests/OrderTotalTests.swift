import Orders
import Testing

// The JUnit report uses the function name, not a display name. Backticks let that name hold [P0].

@Suite struct OrderTotalTests {
  @Test func `[P0] adds up lines`() throws {
    #expect(try orderTotal([Line(1_999, 2), Line(500, 1)]) == 4_498)
  }

  @Test func `[P0] just below discount`() throws {
    #expect(try orderTotal([Line(9_999, 1)]) == 9_999)
  }

  @Test func `[P0] exactly at discount`() throws {
    #expect(try orderTotal([Line(10_000, 1)]) == 9_000)
  }

  @Test func `[P0] half cent rounds up`() throws {
    // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
    #expect(try orderTotal([Line(10_005, 1)]) == 9_004)
  }

  @Test(arguments: [
    (10_004, 1, 9_004),  // below half rounds down
    (0, 1, 0),  // free item
    (1, 999, 999),  // largest quantity
    (10_000_000, 1, 9_000_000),  // largest price
  ])
  func `other valid orders`(price: Int, quantity: Int, expected: Int) throws {
    #expect(try orderTotal([Line(price, quantity)]) == expected)
  }

  @Test func `[P1] empty order`() {
    #expect(throws: OrderError.noLines) { try orderTotal([]) }
  }

  @Test(arguments: [0, -1, 1_000])
  func `[P1] quantity outside 1 to 999`(quantity: Int) {
    #expect(throws: OrderError.quantity) { try orderTotal([Line(100, quantity)]) }
  }

  @Test(arguments: [-1, 10_000_001])
  func `[P1] price outside the limits`(price: Int) {
    #expect(throws: OrderError.unitPrice) { try orderTotal([Line(price, 1)]) }
  }

  @Test func `second line is bad`() {
    #expect(throws: OrderError.quantity) { try orderTotal([Line(100, 1), Line(100, 0)]) }
  }
}
