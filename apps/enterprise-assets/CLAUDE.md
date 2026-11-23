# Enterprise Asset Management API

ASP.NET Core 8 minimal API for tracking plant assets (machinery, vehicles, IT, facilities) at a manufacturing site: register, search, transfer, retire, and calculate book value.

## Layout
| Path | Purpose |
|------|---------|
| `src/EnterpriseAssets.Api/Program.cs` | Composition root: DB, API-key auth, policies, endpoints |
| `src/EnterpriseAssets.Api/Auth/` | `ApiKeyAuthHandler`, roles (`viewer`, `manager`) and policies (`CanView`, `CanManage`) |
| `src/EnterpriseAssets.Api/Domain/` | Records and business rules (`Depreciation`) |
| `src/EnterpriseAssets.Api/Data/` | `AssetDb` (connection + schema/seed), `AssetRepository` (ADO.NET, parameterized SQL) |
| `src/EnterpriseAssets.Api/Endpoints/AssetEndpoints.cs` | All `/api/assets` routes and request validation |
| `tests/EnterpriseAssets.Tests/` | xUnit: unit tests + API tests via `WebApplicationFactory` (`AssetsApiFactory`, fresh SQLite file per factory) |

## Commands
| Task | Command |
|------|---------|
| Restore | `dotnet restore` |
| Tests | `dotnet test` |
| Run | `dotnet run --project src/EnterpriseAssets.Api` then `curl -H "X-Api-Key: demo-viewer-key" http://localhost:5000/api/assets` |

## Rules
- **Authorization:** every endpoint requires a policy. Read endpoints use `CanView`; anything that changes data (create, transfer, retire) uses `CanManage`. Never widen a policy.
- **SQL:** parameterized queries only (`@name` + `Parameters.AddWithValue`). Never build SQL from request values.
- **Validation:** at the endpoint, return `Results.ValidationProblem` with camelCase field names.
- **Money:** `decimal`, stored as invariant-culture TEXT, rounded to 2 decimals midpoint away from zero.
- **Depreciation (FIN-POL-04):** straight-line per full month; depreciable amount = cost − salvage; book value never below salvage; before purchase date = cost.
- **Database:** SQLite for the demo and tests; production targets SQL Server through the same ADO.NET code.
- Tests: xUnit, snake_case test names that state the rule; API tests create their own `AssetsApiFactory`.
