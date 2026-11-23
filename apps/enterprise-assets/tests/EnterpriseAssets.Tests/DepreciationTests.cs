using EnterpriseAssets.Api.Domain;

namespace EnterpriseAssets.Tests;

public class DepreciationTests
{
    private static readonly DateOnly Purchase = new(2024, 1, 15);

    [Fact]
    public void book_value_equals_cost_on_purchase_date()
    {
        Assert.Equal(12000m, Depreciation.BookValue(12000m, 0m, 60, Purchase, Purchase));
    }

    [Fact]
    public void book_value_equals_cost_before_purchase_date()
    {
        Assert.Equal(12000m, Depreciation.BookValue(12000m, 0m, 60, Purchase, new DateOnly(2023, 12, 31)));
    }

    [Fact]
    public void straight_line_charges_one_month_per_full_month()
    {
        // (12000 - 0) / 60 = 200 per month
        Assert.Equal(11800m, Depreciation.BookValue(12000m, 0m, 60, Purchase, new DateOnly(2024, 2, 15)));
        Assert.Equal(9600m, Depreciation.BookValue(12000m, 0m, 60, Purchase, new DateOnly(2025, 1, 15)));
    }

    [Fact]
    public void partial_month_is_not_charged()
    {
        Assert.Equal(12000m, Depreciation.BookValue(12000m, 0m, 60, Purchase, new DateOnly(2024, 2, 14)));
    }

    [Fact]
    public void salvage_value_is_excluded_from_depreciable_amount()
    {
        // (10000 - 1000) / 36 = 250 per month; 12 months
        Assert.Equal(7000m, Depreciation.BookValue(10000m, 1000m, 36, Purchase, new DateOnly(2025, 1, 15)));
    }

    [Fact]
    public void result_is_rounded_to_two_decimals()
    {
        // 1000 / 3 per month = 333.333..., after 1 month 666.67
        Assert.Equal(666.67m, Depreciation.BookValue(1000m, 0m, 3, Purchase, new DateOnly(2024, 2, 15)));
    }

    [Theory]
    [InlineData(0)]
    [InlineData(-1)]
    public void useful_life_must_be_positive(int life)
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => Depreciation.BookValue(1000m, 0m, life, Purchase, Purchase));
    }

    [Theory]
    [InlineData("2024-01-15", "2024-03-14", 1)]
    [InlineData("2024-01-15", "2024-03-15", 2)]
    [InlineData("2024-01-31", "2024-02-29", 0)]
    [InlineData("2024-05-01", "2024-04-01", 0)]
    public void full_months_between(string from, string to, int expected)
    {
        Assert.Equal(expected, Depreciation.FullMonthsBetween(DateOnly.Parse(from), DateOnly.Parse(to)));
    }
}
