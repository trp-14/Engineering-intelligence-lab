namespace EnterpriseAssets.Api.Domain;

public static class AssetStatus
{
    public const string InService = "InService";
    public const string UnderMaintenance = "UnderMaintenance";
    public const string Retired = "Retired";
}

public static class AssetCategories
{
    public static readonly string[] All = { "Machinery", "Vehicle", "IT", "Facility" };
}

public sealed record Asset(
    int Id,
    string Tag,
    string Name,
    string Category,
    string Location,
    string Status,
    decimal PurchaseCost,
    decimal SalvageValue,
    int UsefulLifeMonths,
    DateOnly PurchaseDate);

public sealed record CreateAssetRequest(
    string? Tag,
    string? Name,
    string? Category,
    string? Location,
    decimal PurchaseCost,
    decimal SalvageValue,
    int UsefulLifeMonths,
    DateOnly? PurchaseDate);

public sealed record TransferRequest(string? Location);

public sealed record BookValueResponse(int AssetId, string Tag, DateOnly AsOf, decimal BookValue);
