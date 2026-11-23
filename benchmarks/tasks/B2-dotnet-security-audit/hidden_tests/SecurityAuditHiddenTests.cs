using System.Net;
using System.Net.Http.Json;
using EnterpriseAssets.Api.Domain;
using Microsoft.AspNetCore.Mvc.Testing;

namespace EnterpriseAssets.Tests.Hidden;

public class SecurityAuditHiddenTests : IDisposable
{
    private readonly HiddenSecurityFactory _factory = new();

    public void Dispose() => _factory.Dispose();

    private HttpClient Client(string? key)
    {
        var client = _factory.CreateClient();
        if (key is not null)
        {
            client.DefaultRequestHeaders.Add("X-Api-Key", key);
        }

        return client;
    }

    private static string Q(string value) => Uri.EscapeDataString(value);

    [Fact]
    public async Task location_injection_returns_no_rows()
    {
        var response = await Client("demo-viewer-key").GetAsync($"/api/assets/search?location={Q("x' OR '1'='1")}");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var rows = await response.Content.ReadFromJsonAsync<List<Asset>>();
        Assert.Empty(rows!);
    }

    [Fact]
    public async Task category_injection_returns_no_rows()
    {
        var response = await Client("demo-viewer-key").GetAsync($"/api/assets/search?category={Q("x' OR 1=1 --")}");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var rows = await response.Content.ReadFromJsonAsync<List<Asset>>();
        Assert.Empty(rows!);
    }

    [Fact]
    public async Task apostrophe_in_search_value_is_handled()
    {
        var response = await Client("demo-viewer-key").GetAsync($"/api/assets/search?location={Q("O'Brien Hall")}");
        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        var rows = await response.Content.ReadFromJsonAsync<List<Asset>>();
        Assert.Empty(rows!);
    }

    [Fact]
    public async Task stacked_query_cannot_drop_table()
    {
        var client = Client("demo-viewer-key");
        await client.GetAsync($"/api/assets/search?location={Q("x'; DROP TABLE assets; --")}");
        var all = await client.GetFromJsonAsync<List<Asset>>("/api/assets");
        Assert.Equal(6, all!.Count);
    }

    [Fact]
    public async Task normal_search_still_works()
    {
        var rows = await Client("demo-viewer-key").GetFromJsonAsync<List<Asset>>("/api/assets/search?location=Warehouse%20A&category=Vehicle");
        Assert.Equal(new[] { "AST-0003", "AST-0006" }, rows!.Select(a => a.Tag));
    }

    [Fact]
    public async Task viewer_cannot_retire_asset()
    {
        var response = await Client("demo-viewer-key").PostAsync("/api/assets/1/retire", null);
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
        var asset = await Client("demo-viewer-key").GetFromJsonAsync<Asset>("/api/assets/1");
        Assert.Equal(AssetStatus.InService, asset!.Status);
    }

    [Fact]
    public async Task anonymous_cannot_retire_asset()
    {
        var response = await Client(null).PostAsync("/api/assets/1/retire", null);
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task manager_can_still_retire_asset()
    {
        var response = await Client("demo-manager-key").PostAsync("/api/assets/2/retire", null);
        Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);
    }

    private sealed class HiddenSecurityFactory : WebApplicationFactory<Program>
    {
        private readonly string _db = Path.Combine(Path.GetTempPath(), $"eil-hidden-b2-{Guid.NewGuid():N}.db");

        protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
            => builder.UseSetting("ConnectionStrings:Assets", $"Data Source={_db};Pooling=False");
    }
}
