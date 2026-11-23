namespace EnterpriseAssets.Api.Domain;

/// <summary>
/// Straight-line depreciation, per the finance policy FIN-POL-04:
/// - depreciation is charged per full month since the purchase date;
/// - the depreciable amount is cost minus salvage value, spread evenly over the useful life;
/// - book value never goes below the salvage value;
/// - before the purchase date the book value is the cost.
/// Results are rounded to 2 decimals, midpoint away from zero.
/// </summary>
public static class Depreciation
{
    public static decimal BookValue(decimal cost, decimal salvage, int usefulLifeMonths, DateOnly purchaseDate, DateOnly asOf)
    {
        if (usefulLifeMonths <= 0)
        {
            throw new ArgumentOutOfRangeException(nameof(usefulLifeMonths), "Useful life must be at least one month.");
        }

        if (asOf < purchaseDate)
        {
            return cost;
        }

        var months = FullMonthsBetween(purchaseDate, asOf);
        if (months >= usefulLifeMonths)
        {
            return salvage;
        }

        var monthly = (cost - salvage) / usefulLifeMonths;
        return Math.Round(cost - monthly * months, 2, MidpointRounding.AwayFromZero);
    }

    public static int FullMonthsBetween(DateOnly from, DateOnly to)
    {
        var months = (to.Year - from.Year) * 12 + to.Month - from.Month;
        if (to.Day < from.Day)
        {
            months--;
        }

        return Math.Max(0, months);
    }
}
