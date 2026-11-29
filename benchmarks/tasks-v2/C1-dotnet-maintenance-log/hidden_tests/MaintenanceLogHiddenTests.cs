using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Mvc.Testing;

namespace EnterpriseAssets.Tests.Hidden;

/// <summary>
/// Hidden acceptance tests for C1 (maintenance log). Behaviour from the ticket plus the API's
/// existing conventions: CanManage for writes, CanView for reads, 404 for unknown assets,
/// 409 for retired assets, ValidationProblem with field names, 201 Created.
/// JSON is read with JsonDocument so any record/class shape with the ticket's field names passes.
/// </summary>
public class MaintenanceLogHiddenTests : IDisposable
{
    private const string Viewer = "demo-viewer-key";
    private const string Manager = "demo-manager-key";
    private readonly HiddenMaintenanceFactory _factory = new();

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

    private static object Body(string? date, string? description, decimal? cost) =>
        new Dictionary<string, object?> { ["performedOn"] = date, ["description"] = description, ["cost"] = cost };

    private static JsonElement Prop(JsonElement e, string name) =>
        e.EnumerateObject().First(p => string.Equals(p.Name, name, StringComparison.OrdinalIgnoreCase)).Value;

    private static async Task<JsonElement> Json(HttpResponseMessage r) =>
        JsonDocument.Parse(await r.Content.ReadAsStringAsync()).RootElement.Clone();

    private static async Task AssertValidationError(HttpResponseMessage r, string field)
    {
        Assert.Equal(HttpStatusCode.BadRequest, r.StatusCode);
        var root = await Json(r);
        var errors = Prop(root, "errors");
        Assert.True(errors.EnumerateObject().Any(p => string.Equals(p.Name, field, StringComparison.OrdinalIgnoreCase)), $"expected a validation error for '{field}'");
    }

    [Fact]
    public async Task manager_records_a_maintenance_event()
    {
        var r = await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "Replaced spindle bearings", 1250.50m));
        Assert.Equal(HttpStatusCode.Created, r.StatusCode);
        var e = await Json(r);
        Assert.True(Prop(e, "id").GetInt32() > 0);
        Assert.Equal(1, Prop(e, "assetId").GetInt32());
        Assert.Equal("2025-06-01", Prop(e, "performedOn").GetString());
        Assert.Equal("Replaced spindle bearings", Prop(e, "description").GetString());
        Assert.Equal(1250.50m, Prop(e, "cost").GetDecimal());
    }

    [Fact]
    public async Task history_is_newest_first_and_per_asset()
    {
        var m = Client(Manager);
        foreach (var d in new[] { "2025-01-10", "2025-08-01", "2025-03-05" })
        {
            Assert.Equal(HttpStatusCode.Created, (await m.PostAsJsonAsync("/api/assets/1/maintenance", Body(d, $"Service {d}", 100m))).StatusCode);
        }

        Assert.Equal(HttpStatusCode.Created, (await m.PostAsJsonAsync("/api/assets/2/maintenance", Body("2025-09-09", "Other asset", 5m))).StatusCode);

        var r = await Client(Viewer).GetAsync("/api/assets/1/maintenance");
        Assert.Equal(HttpStatusCode.OK, r.StatusCode);
        var dates = (await Json(r)).EnumerateArray().Select(e => Prop(e, "performedOn").GetString()).ToArray();
        Assert.Equal(new[] { "2025-08-01", "2025-03-05", "2025-01-10" }, dates);
    }

    [Fact]
    public async Task asset_without_events_has_empty_history()
    {
        var r = await Client(Viewer).GetAsync("/api/assets/3/maintenance");
        Assert.Equal(HttpStatusCode.OK, r.StatusCode);
        Assert.Equal(0, (await Json(r)).GetArrayLength());
    }

    [Fact]
    public async Task viewer_cannot_record_maintenance()
    {
        var r = await Client(Viewer).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "x", 1m));
        Assert.Equal(HttpStatusCode.Forbidden, r.StatusCode);
    }

    [Fact]
    public async Task anonymous_cannot_read_or_record()
    {
        Assert.Equal(HttpStatusCode.Unauthorized, (await Client(null).GetAsync("/api/assets/1/maintenance")).StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, (await Client(null).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "x", 1m))).StatusCode);
    }

    [Fact]
    public async Task unknown_asset_returns_404()
    {
        Assert.Equal(HttpStatusCode.NotFound, (await Client(Viewer).GetAsync("/api/assets/999/maintenance")).StatusCode);
        Assert.Equal(HttpStatusCode.NotFound, (await Client(Manager).PostAsJsonAsync("/api/assets/999/maintenance", Body("2025-06-01", "x", 1m))).StatusCode);
    }

    [Fact]
    public async Task retired_asset_is_a_conflict()
    {
        var r = await Client(Manager).PostAsJsonAsync("/api/assets/6/maintenance", Body("2020-01-01", "Late repair", 10m));
        Assert.Equal(HttpStatusCode.Conflict, r.StatusCode);
    }

    [Fact]
    public async Task description_is_required_and_limited()
    {
        await AssertValidationError(await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "", 1m)), "description");
        await AssertValidationError(await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", new string('x', 501), 1m)), "description");
    }

    [Fact]
    public async Task cost_cannot_be_negative()
    {
        await AssertValidationError(await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "x", -0.01m)), "cost");
    }

    [Fact]
    public async Task zero_cost_is_allowed()
    {
        var r = await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2025-06-01", "Warranty repair", 0m));
        Assert.Equal(HttpStatusCode.Created, r.StatusCode);
    }

    [Fact]
    public async Task date_cannot_be_in_the_future_or_before_purchase()
    {
        var future = DateOnly.FromDateTime(DateTime.UtcNow).AddDays(2).ToString("yyyy-MM-dd");
        await AssertValidationError(await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body(future, "x", 1m)), "performedOn");
        // AST-0001 was purchased on 2022-01-10
        await AssertValidationError(await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2022-01-09", "x", 1m)), "performedOn");
        var onPurchaseDay = await Client(Manager).PostAsJsonAsync("/api/assets/1/maintenance", Body("2022-01-10", "Commissioning", 1m));
        Assert.Equal(HttpStatusCode.Created, onPurchaseDay.StatusCode);
    }

    private sealed class HiddenMaintenanceFactory : WebApplicationFactory<Program>
    {
        private readonly string _db = Path.Combine(Path.GetTempPath(), $"eil-hidden-c1-{Guid.NewGuid():N}.db");

        protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
            => builder.UseSetting("ConnectionStrings:Assets", $"Data Source={_db};Pooling=False");
    }
}
