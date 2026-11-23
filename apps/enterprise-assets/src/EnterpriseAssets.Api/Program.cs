using EnterpriseAssets.Api.Auth;
using EnterpriseAssets.Api.Data;
using EnterpriseAssets.Api.Endpoints;
using Microsoft.AspNetCore.Authentication;

var builder = WebApplication.CreateBuilder(args);

// Resolved lazily so test hosts (WebApplicationFactory) can override the connection string.
builder.Services.AddSingleton(sp => new AssetDb(
    sp.GetRequiredService<IConfiguration>().GetConnectionString("Assets") ?? "Data Source=assets.db"));
builder.Services.AddScoped<AssetRepository>();

builder.Services
    .AddAuthentication(ApiKeyAuthHandler.SchemeName)
    .AddScheme<AuthenticationSchemeOptions, ApiKeyAuthHandler>(ApiKeyAuthHandler.SchemeName, _ => { });

builder.Services.AddAuthorization(options =>
{
    options.AddPolicy(Policies.CanView, p => p.RequireRole(Roles.Viewer, Roles.Manager));
    options.AddPolicy(Policies.CanManage, p => p.RequireRole(Roles.Manager));
});

var app = builder.Build();

app.Services.GetRequiredService<AssetDb>().EnsureCreated();

app.UseAuthentication();
app.UseAuthorization();

app.MapGet("/health", () => Results.Ok(new { status = "ok" }));
app.MapAssetEndpoints();

app.Run();

public partial class Program { }
