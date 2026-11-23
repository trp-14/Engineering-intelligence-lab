using System.Net.Http.Json;
using EnterpriseAssets.Api.Domain;
using Microsoft.AspNetCore.Mvc.Testing;

namespace EnterpriseAssets.Tests.Hidden;

public class BookValueFloorHiddenTests
{
    private static readonly DateOnly ForkliftPurchase = new(2016, 3, 15);

    [Fact]
    public void past_useful_life_book_value_is_salvage()
    {
        Assert.Equal(5000m, Depreciation.BookValue(45000m, 5000m, 96, ForkliftPurchase, new DateOnly(2026, 11, 23)));
    }

    [Fact]
    public void one_month_after_end_of_life_is_salvage()
    {
        Assert.Equal(5000m, Depreciation.BookValue(45000m, 5000m, 96, ForkliftPurchase, new DateOnly(2024, 4, 15)));
    }

    [Fact]
    public void exactly_end_of_life_is_salvage()
    {
        Assert.Equal(5000m, Depreciation.BookValue(45000m, 5000m, 96, ForkliftPurchase, new DateOnly(2024, 3, 15)));
    }

    [Fact]
    public void one_month_before_end_of_life_is_unchanged()
    {
        // 45000 - (40000 / 96) * 95 = 5416.67
        Assert.Equal(5416.67m, Depreciation.BookValue(45000m, 5000m, 96, ForkliftPurchase, new DateOnly(2024, 2, 15)));
    }

    [Fact]
    public void zero_salvage_asset_never_goes_negative()
    {
        Assert.Equal(0m, Depreciation.BookValue(6000m, 0m, 60, new DateOnly(2015, 2, 1), new DateOnly(2026, 1, 1)));
    }

    [Fact]
    public void within_life_values_are_unchanged()
    {
        Assert.Equal(11800m, Depreciation.BookValue(12000m, 0m, 60, new DateOnly(2024, 1, 15), new DateOnly(2024, 2, 15)));
    }

    [Fact]
    public async Task api_reports_salvage_for_ticket_asset()
    {
        using var factory = new HiddenFloorFactory();
        var client = factory.CreateClient();
        client.DefaultRequestHeaders.Add("X-Api-Key", "demo-viewer-key");
        var result = await client.GetFromJsonAsync<BookValueResponse>("/api/assets/3/book-value?asOf=2026-11-23");
        Assert.Equal(5000m, result!.BookValue);
    }

    private sealed class HiddenFloorFactory : WebApplicationFactory<Program>
    {
        private readonly string _db = Path.Combine(Path.GetTempPath(), $"eil-hidden-b1-{Guid.NewGuid():N}.db");

        protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
            => builder.UseSetting("ConnectionStrings:Assets", $"Data Source={_db};Pooling=False");
    }
}
