namespace Orders;

public readonly record struct Line(long UnitPriceCents, int Quantity);

/// <summary>The order breaks a business rule.</summary>
public sealed class OrderException(string message) : Exception(message);

/// <summary>Order total. Money is always whole cents (long), never double.</summary>
/// <remarks>
/// <para>Quantity is 1 to 999 and unit price is 0 to 10,000,000 cents.</para>
/// <para>A subtotal of 10,000 cents or more gets 10% off, rounded half up to a whole cent.</para>
/// <para>An empty order, or a value outside those limits, is an error.</para>
/// </remarks>
public static class OrderTotal
{
    private const long DiscountThresholdCents = 10_000;
    private const long DiscountPercent = 10;
    private const long MaxPriceCents = 10_000_000;
    private const int MaxQuantity = 999;

    /// <summary>Returns the amount to pay, in cents.</summary>
    public static long Of(IReadOnlyCollection<Line> lines)
    {
        if (lines.Count == 0)
        {
            throw new OrderException("order has no lines");
        }

        long subtotal = 0;
        foreach (var line in lines)
        {
            if (line.Quantity is < 1 or > MaxQuantity)
            {
                throw new OrderException("quantity must be 1 to 999");
            }
            if (line.UnitPriceCents is < 0 or > MaxPriceCents)
            {
                throw new OrderException("unit price must be 0 to 10000000 cents");
            }
            subtotal += line.UnitPriceCents * line.Quantity;
        }

        if (subtotal < DiscountThresholdCents)
        {
            return subtotal;
        }
        var discount = (subtotal * DiscountPercent + 50) / 100; // +50 rounds half up
        return subtotal - discount;
    }
}
