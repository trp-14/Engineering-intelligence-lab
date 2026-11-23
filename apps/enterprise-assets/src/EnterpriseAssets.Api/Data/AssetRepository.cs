using System.Globalization;
using EnterpriseAssets.Api.Domain;
using Microsoft.Data.Sqlite;

namespace EnterpriseAssets.Api.Data;

public sealed class AssetRepository
{
    private const string Columns =
        "id, tag, name, category, location, status, purchase_cost, salvage_value, useful_life_months, purchase_date";

    private readonly AssetDb _db;

    public AssetRepository(AssetDb db)
    {
        _db = db;
    }

    public IReadOnlyList<Asset> All()
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = $"SELECT {Columns} FROM assets ORDER BY tag";
        return ReadAll(command);
    }

    public Asset? Find(int id)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = $"SELECT {Columns} FROM assets WHERE id = @id";
        command.Parameters.AddWithValue("@id", id);
        return ReadAll(command).FirstOrDefault();
    }

    public bool TagExists(string tag)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = "SELECT COUNT(*) FROM assets WHERE tag = @tag";
        command.Parameters.AddWithValue("@tag", tag);
        return Convert.ToInt64(command.ExecuteScalar()) > 0;
    }

    public IReadOnlyList<Asset> Search(string? location, string? category)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = $"""
            SELECT {Columns} FROM assets
            WHERE (@location IS NULL OR location = @location)
              AND (@category IS NULL OR category = @category)
            ORDER BY tag
            """;
        command.Parameters.AddWithValue("@location", (object?)location ?? DBNull.Value);
        command.Parameters.AddWithValue("@category", (object?)category ?? DBNull.Value);
        return ReadAll(command);
    }

    public Asset Insert(CreateAssetRequest r)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = """
            INSERT INTO assets (tag, name, category, location, status, purchase_cost, salvage_value, useful_life_months, purchase_date)
            VALUES (@tag, @name, @category, @location, @status, @cost, @salvage, @life, @date);
            SELECT last_insert_rowid();
            """;
        command.Parameters.AddWithValue("@tag", r.Tag!.Trim());
        command.Parameters.AddWithValue("@name", r.Name!.Trim());
        command.Parameters.AddWithValue("@category", r.Category!);
        command.Parameters.AddWithValue("@location", r.Location!.Trim());
        command.Parameters.AddWithValue("@status", AssetStatus.InService);
        command.Parameters.AddWithValue("@cost", r.PurchaseCost.ToString(CultureInfo.InvariantCulture));
        command.Parameters.AddWithValue("@salvage", r.SalvageValue.ToString(CultureInfo.InvariantCulture));
        command.Parameters.AddWithValue("@life", r.UsefulLifeMonths);
        command.Parameters.AddWithValue("@date", r.PurchaseDate!.Value.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture));
        var id = Convert.ToInt32(command.ExecuteScalar());
        return Find(id)!;
    }

    public void UpdateStatus(int id, string status)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = "UPDATE assets SET status = @status WHERE id = @id";
        command.Parameters.AddWithValue("@status", status);
        command.Parameters.AddWithValue("@id", id);
        command.ExecuteNonQuery();
    }

    public void UpdateLocation(int id, string location)
    {
        using var connection = _db.Open();
        using var command = connection.CreateCommand();
        command.CommandText = "UPDATE assets SET location = @location WHERE id = @id";
        command.Parameters.AddWithValue("@location", location);
        command.Parameters.AddWithValue("@id", id);
        command.ExecuteNonQuery();
    }

    private static IReadOnlyList<Asset> ReadAll(SqliteCommand command)
    {
        var result = new List<Asset>();
        using var reader = command.ExecuteReader();
        while (reader.Read())
        {
            result.Add(new Asset(
                Id: reader.GetInt32(0),
                Tag: reader.GetString(1),
                Name: reader.GetString(2),
                Category: reader.GetString(3),
                Location: reader.GetString(4),
                Status: reader.GetString(5),
                PurchaseCost: decimal.Parse(reader.GetString(6), CultureInfo.InvariantCulture),
                SalvageValue: decimal.Parse(reader.GetString(7), CultureInfo.InvariantCulture),
                UsefulLifeMonths: reader.GetInt32(8),
                PurchaseDate: DateOnly.ParseExact(reader.GetString(9), "yyyy-MM-dd", CultureInfo.InvariantCulture)));
        }

        return result;
    }
}
