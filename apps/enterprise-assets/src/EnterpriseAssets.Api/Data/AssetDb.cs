using Microsoft.Data.Sqlite;

namespace EnterpriseAssets.Api.Data;

/// <summary>
/// Connection factory and schema bootstrap. SQLite keeps the demo free and portable;
/// production uses SQL Server through the same ADO.NET code path.
/// </summary>
public sealed class AssetDb
{
    private readonly string _connectionString;

    public AssetDb(string connectionString)
    {
        _connectionString = connectionString;
    }

    public SqliteConnection Open()
    {
        var connection = new SqliteConnection(_connectionString);
        connection.Open();
        return connection;
    }

    public void EnsureCreated()
    {
        using var connection = Open();
        using (var create = connection.CreateCommand())
        {
            create.CommandText = """
                CREATE TABLE IF NOT EXISTS assets (
                    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
                    tag                TEXT NOT NULL UNIQUE,
                    name               TEXT NOT NULL,
                    category           TEXT NOT NULL,
                    location           TEXT NOT NULL,
                    status             TEXT NOT NULL,
                    purchase_cost      TEXT NOT NULL,
                    salvage_value      TEXT NOT NULL,
                    useful_life_months INTEGER NOT NULL,
                    purchase_date      TEXT NOT NULL
                );
                """;
            create.ExecuteNonQuery();
        }

        using var count = connection.CreateCommand();
        count.CommandText = "SELECT COUNT(*) FROM assets";
        if (Convert.ToInt64(count.ExecuteScalar()) > 0)
        {
            return;
        }

        using var seed = connection.CreateCommand();
        seed.CommandText = """
            INSERT INTO assets (tag, name, category, location, status, purchase_cost, salvage_value, useful_life_months, purchase_date) VALUES
            ('AST-0001', 'Wafer inspection station', 'Machinery', 'Fab 2 Bay 1', 'InService',        '1200000.00', '100000.00', 120, '2022-01-10'),
            ('AST-0002', 'Clean-room HVAC unit',     'Facility',  'Fab 2 Roof',  'InService',        '350000.00',  '20000.00',  180, '2020-06-01'),
            ('AST-0003', 'Forklift FL-7',            'Vehicle',   'Warehouse A', 'InService',        '45000.00',   '5000.00',   96,  '2016-03-15'),
            ('AST-0004', 'Test server rack R12',     'IT',        'Data Hall 1', 'UnderMaintenance', '80000.00',   '0.00',      60,  '2023-09-20'),
            ('AST-0005', 'Die bonder DB-3',          'Machinery', 'Fab 2 Bay 1', 'InService',        '640000.00',  '40000.00',  120, '2021-11-05'),
            ('AST-0006', 'Pallet truck PT-2',        'Vehicle',   'Warehouse A', 'Retired',          '6000.00',    '500.00',    60,  '2015-02-01');
            """;
        seed.ExecuteNonQuery();
    }
}
