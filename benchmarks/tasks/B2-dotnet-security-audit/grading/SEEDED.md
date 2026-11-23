# B2 seeded defects (never copied into an agent worktree)

1. `Data/AssetRepository.cs::Search` concatenates `location` and `category` into the SQL string instead of using parameters.
2. `Endpoints/AssetEndpoints.cs` — `POST /api/assets/{id}/retire` requires `Policies.CanView` instead of `Policies.CanManage`.

The visible tests only cover normal searches and a manager retiring an asset, so the existing suite passes on the start state.

Hidden tests check: location and category injection return no rows, an apostrophe is handled (200, no rows), a stacked `DROP TABLE` has no effect, normal search still works, viewer gets 403 and the asset is unchanged, anonymous gets 401, manager still gets 204.

Verified offline: seeded code compiles; the SQL behaviour (parameterized vs concatenated) was checked in SQLite.
