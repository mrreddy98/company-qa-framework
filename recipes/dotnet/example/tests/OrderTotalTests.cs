namespace Orders.Tests;

public class OrderTotalTests
{
    private static TheoryDataRow<Line[], long> Total(string name, long expectedCents, params Line[] lines) =>
        new(lines, expectedCents) { TestDisplayName = name };

    public static TheoryData<Line[], long> Totals =>
    [
        Total("[P0] adds up lines", 4_498, new(1_999, 2), new(500, 1)),
        Total("[P0] just below discount", 9_999, new Line(9_999, 1)),
        Total("[P0] exactly at discount", 9_000, new Line(10_000, 1)),
        // 10% of 10,005 is 1,000.5: half up takes off 1,001, so 9,004 is left.
        Total("[P0] half cent rounds up", 9_004, new Line(10_005, 1)),
        Total("below half rounds down", 9_004, new Line(10_004, 1)),
        Total("free item", 0, new Line(0, 1)),
        Total("largest quantity", 999, new Line(1, 999)),
        Total("largest price", 9_000_000, new Line(10_000_000, 1)),
    ];

    [Theory]
    [MemberData(nameof(Totals))]
    public void Returns_the_total(Line[] lines, long expectedCents) =>
        Assert.Equal(expectedCents, OrderTotal.Of(lines));

    private static TheoryDataRow<Line[], string> Bad(string name, string reason, params Line[] lines) =>
        new(lines, reason) { TestDisplayName = name };

    public static TheoryData<Line[], string> BadOrders =>
    [
        Bad("[P1] empty order", "order has no lines"),
        Bad("[P1] quantity zero", "quantity must be 1 to 999", new Line(100, 0)),
        Bad("[P1] price negative", "unit price must be 0 to 10000000 cents", new Line(-1, 1)),
        Bad("quantity negative", "quantity must be 1 to 999", new Line(100, -1)),
        Bad("quantity too large", "quantity must be 1 to 999", new Line(100, 1_000)),
        Bad("price too large", "unit price must be 0 to 10000000 cents", new Line(10_000_001, 1)),
        Bad("second line is bad", "quantity must be 1 to 999", new(100, 1), new(100, 0)),
    ];

    [Theory]
    [MemberData(nameof(BadOrders))]
    public void Rejects_a_bad_order(Line[] lines, string reason)
    {
        var error = Assert.Throws<OrderException>(() => OrderTotal.Of(lines));

        Assert.Equal(reason, error.Message);
    }
}
