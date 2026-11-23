using System.Net;
using System.Net.Http.Json;
using EnterpriseAssets.Api.Domain;

namespace EnterpriseAssets.Tests;

public class AssetApiTests : IDisposable
{
    private readonly AssetsApiFactory _factory = new();

    public void Dispose() => _factory.Dispose();

    [Fact]
    public async Task anonymous_requests_are_rejected()
    {
        var response = await _factory.ClientWithKey(null).GetAsync("/api/assets");
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task invalid_api_key_is_rejected()
    {
        var response = await _factory.ClientWithKey("wrong-key").GetAsync("/api/assets");
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task viewer_can_list_seeded_assets()
    {
        var assets = await _factory.ClientWithKey(AssetsApiFactory.ViewerKey).GetFromJsonAsync<List<Asset>>("/api/assets");
        Assert.NotNull(assets);
        Assert.Equal(6, assets!.Count);
        Assert.Equal("AST-0001", assets[0].Tag);
    }

    [Fact]
    public async Task unknown_asset_returns_404()
    {
        var response = await _factory.ClientWithKey(AssetsApiFactory.ViewerKey).GetAsync("/api/assets/999");
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task search_by_location_and_category()
    {
        var client = _factory.ClientWithKey(AssetsApiFactory.ViewerKey);
        var bay1 = await client.GetFromJsonAsync<List<Asset>>("/api/assets/search?location=Fab%202%20Bay%201");
        Assert.Equal(new[] { "AST-0001", "AST-0005" }, bay1!.Select(a => a.Tag));

        var vehicles = await client.GetFromJsonAsync<List<Asset>>("/api/assets/search?category=Vehicle");
        Assert.Equal(new[] { "AST-0003", "AST-0006" }, vehicles!.Select(a => a.Tag));
    }

    [Fact]
    public async Task book_value_within_useful_life()
    {
        // AST-0001: (1,200,000 - 100,000) / 120 = 9,166.666.. per month; 2022-01-10 -> 2024-01-10 = 24 months
        var result = await _factory.ClientWithKey(AssetsApiFactory.ViewerKey)
            .GetFromJsonAsync<BookValueResponse>("/api/assets/1/book-value?asOf=2024-01-10");
        Assert.Equal(980000m, result!.BookValue);
    }

    [Fact]
    public async Task manager_can_create_asset()
    {
        var request = new CreateAssetRequest("AST-0100", "Reflow oven RO-1", "Machinery", "Fab 3", 250000m, 10000m, 120, new DateOnly(2025, 5, 1));
        var response = await _factory.ClientWithKey(AssetsApiFactory.ManagerKey).PostAsJsonAsync("/api/assets", request);
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        var created = await response.Content.ReadFromJsonAsync<Asset>();
        Assert.Equal(AssetStatus.InService, created!.Status);
    }

    [Fact]
    public async Task viewer_cannot_create_asset()
    {
        var request = new CreateAssetRequest("AST-0101", "Scope", "IT", "Lab", 1000m, 0m, 36, new DateOnly(2025, 1, 1));
        var response = await _factory.ClientWithKey(AssetsApiFactory.ViewerKey).PostAsJsonAsync("/api/assets", request);
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task invalid_asset_is_rejected_with_field_errors()
    {
        var request = new CreateAssetRequest("BAD", "", "Spaceship", "", -5m, 10m, 0, null);
        var response = await _factory.ClientWithKey(AssetsApiFactory.ManagerKey).PostAsJsonAsync("/api/assets", request);
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        foreach (var field in new[] { "tag", "name", "category", "location", "purchaseCost", "salvageValue", "usefulLifeMonths", "purchaseDate" })
        {
            Assert.Contains($"\"{field}\"", body);
        }
    }

    [Fact]
    public async Task duplicate_tag_is_a_conflict()
    {
        var request = new CreateAssetRequest("AST-0001", "Duplicate", "IT", "Lab", 1000m, 0m, 36, new DateOnly(2025, 1, 1));
        var response = await _factory.ClientWithKey(AssetsApiFactory.ManagerKey).PostAsJsonAsync("/api/assets", request);
        Assert.Equal(HttpStatusCode.Conflict, response.StatusCode);
    }

    [Fact]
    public async Task manager_can_transfer_asset()
    {
        var response = await _factory.ClientWithKey(AssetsApiFactory.ManagerKey)
            .PostAsJsonAsync("/api/assets/2/transfer", new TransferRequest("Fab 3 Roof"));
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var moved = await response.Content.ReadFromJsonAsync<Asset>();
        Assert.Equal("Fab 3 Roof", moved!.Location);
    }

    [Fact]
    public async Task retired_asset_cannot_be_transferred()
    {
        var response = await _factory.ClientWithKey(AssetsApiFactory.ManagerKey)
            .PostAsJsonAsync("/api/assets/6/transfer", new TransferRequest("Warehouse B"));
        Assert.Equal(HttpStatusCode.Conflict, response.StatusCode);
    }

    [Fact]
    public async Task manager_can_retire_asset()
    {
        var client = _factory.ClientWithKey(AssetsApiFactory.ManagerKey);
        var response = await client.PostAsync("/api/assets/4/retire", null);
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);
        var asset = await client.GetFromJsonAsync<Asset>("/api/assets/4");
        Assert.Equal(AssetStatus.Retired, asset!.Status);
    }
}
