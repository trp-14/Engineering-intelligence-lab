using System.Net.Http.Headers;
using Microsoft.AspNetCore.Mvc.Testing;

namespace EnterpriseAssets.Tests;

/// <summary>Boots the API against a fresh SQLite file per factory instance.</summary>
public sealed class AssetsApiFactory : WebApplicationFactory<Program>
{
    public const string ViewerKey = "demo-viewer-key";
    public const string ManagerKey = "demo-manager-key";

    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"eil-assets-{Guid.NewGuid():N}.db");

    protected override void ConfigureWebHost(Microsoft.AspNetCore.Hosting.IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:Assets", $"Data Source={_dbPath};Pooling=False");
    }

    public HttpClient ClientWithKey(string? key)
    {
        var client = CreateClient();
        if (key is not null)
        {
            client.DefaultRequestHeaders.Add("X-Api-Key", key);
        }

        client.DefaultRequestHeaders.Accept.Add(new MediaTypeWithQualityHeaderValue("application/json"));
        return client;
    }

    protected override void Dispose(bool disposing)
    {
        base.Dispose(disposing);
        try
        {
            File.Delete(_dbPath);
        }
        catch (IOException)
        {
            // best effort
        }
    }
}
