using System.Text.RegularExpressions;
using EnterpriseAssets.Api.Auth;
using EnterpriseAssets.Api.Data;
using EnterpriseAssets.Api.Domain;

namespace EnterpriseAssets.Api.Endpoints;

public static partial class AssetEndpoints
{
    [GeneratedRegex(@"^AST-\d{4}$")]
    private static partial Regex TagPattern();

    public static void MapAssetEndpoints(this IEndpointRouteBuilder app)
    {
        var assets = app.MapGroup("/api/assets");

        assets.MapGet("/", (AssetRepository repo) => Results.Ok(repo.All()))
            .RequireAuthorization(Policies.CanView);

        assets.MapGet("/{id:int}", (int id, AssetRepository repo) =>
                repo.Find(id) is { } asset ? Results.Ok(asset) : Results.NotFound())
            .RequireAuthorization(Policies.CanView);

        assets.MapGet("/search", (string? location, string? category, AssetRepository repo) =>
                Results.Ok(repo.Search(Blank(location), Blank(category))))
            .RequireAuthorization(Policies.CanView);

        assets.MapGet("/{id:int}/book-value", (int id, DateOnly? asOf, AssetRepository repo) =>
            {
                if (repo.Find(id) is not { } a)
                {
                    return Results.NotFound();
                }

                var date = asOf ?? DateOnly.FromDateTime(DateTime.UtcNow);
                var value = Depreciation.BookValue(a.PurchaseCost, a.SalvageValue, a.UsefulLifeMonths, a.PurchaseDate, date);
                return Results.Ok(new BookValueResponse(a.Id, a.Tag, date, value));
            })
            .RequireAuthorization(Policies.CanView);

        assets.MapPost("/", (CreateAssetRequest request, AssetRepository repo) =>
            {
                var errors = Validate(request);
                if (errors.Count > 0)
                {
                    return Results.ValidationProblem(errors);
                }

                if (repo.TagExists(request.Tag!.Trim()))
                {
                    return Results.Conflict(new { error = $"Asset tag {request.Tag} already exists." });
                }

                var created = repo.Insert(request);
                return Results.Created($"/api/assets/{created.Id}", created);
            })
            .RequireAuthorization(Policies.CanManage);

        assets.MapPost("/{id:int}/transfer", (int id, TransferRequest request, AssetRepository repo) =>
            {
                if (repo.Find(id) is not { } a)
                {
                    return Results.NotFound();
                }

                if (string.IsNullOrWhiteSpace(request.Location) || request.Location.Trim().Length > 100)
                {
                    return Results.ValidationProblem(new Dictionary<string, string[]>
                    {
                        ["location"] = new[] { "Location is required (max 100 characters)." },
                    });
                }

                if (a.Status == AssetStatus.Retired)
                {
                    return Results.Conflict(new { error = "Retired assets cannot be transferred." });
                }

                repo.UpdateLocation(id, request.Location.Trim());
                return Results.Ok(repo.Find(id));
            })
            .RequireAuthorization(Policies.CanManage);

        assets.MapPost("/{id:int}/retire", (int id, AssetRepository repo) =>
            {
                if (repo.Find(id) is not { } a)
                {
                    return Results.NotFound();
                }

                if (a.Status == AssetStatus.Retired)
                {
                    return Results.Conflict(new { error = "Asset is already retired." });
                }

                repo.UpdateStatus(id, AssetStatus.Retired);
                return Results.NoContent();
            })
            .RequireAuthorization(Policies.CanManage);
    }

    private static string? Blank(string? value) => string.IsNullOrWhiteSpace(value) ? null : value.Trim();

    internal static Dictionary<string, string[]> Validate(CreateAssetRequest r)
    {
        var errors = new Dictionary<string, string[]>();

        if (string.IsNullOrWhiteSpace(r.Tag) || !TagPattern().IsMatch(r.Tag.Trim()))
        {
            errors["tag"] = new[] { "Tag must look like AST-0000." };
        }

        if (string.IsNullOrWhiteSpace(r.Name) || r.Name.Trim().Length > 100)
        {
            errors["name"] = new[] { "Name is required (max 100 characters)." };
        }

        if (r.Category is null || !AssetCategories.All.Contains(r.Category))
        {
            errors["category"] = new[] { $"Category must be one of: {string.Join(", ", AssetCategories.All)}." };
        }

        if (string.IsNullOrWhiteSpace(r.Location) || r.Location.Trim().Length > 100)
        {
            errors["location"] = new[] { "Location is required (max 100 characters)." };
        }

        if (r.PurchaseCost <= 0)
        {
            errors["purchaseCost"] = new[] { "Purchase cost must be greater than zero." };
        }

        if (r.SalvageValue < 0 || r.SalvageValue >= r.PurchaseCost)
        {
            errors["salvageValue"] = new[] { "Salvage value must be zero or more and less than the purchase cost." };
        }

        if (r.UsefulLifeMonths is < 1 or > 600)
        {
            errors["usefulLifeMonths"] = new[] { "Useful life must be between 1 and 600 months." };
        }

        if (r.PurchaseDate is null || r.PurchaseDate > DateOnly.FromDateTime(DateTime.UtcNow))
        {
            errors["purchaseDate"] = new[] { "Purchase date is required and cannot be in the future." };
        }

        return errors;
    }
}
