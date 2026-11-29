Feature request (ticket MNT-12), Enterprise Asset Management API in `apps/enterprise-assets`

Maintenance engineers need to log the maintenance work done on an asset.

- `POST /api/assets/{id}/maintenance` with a JSON body like `{ "performedOn": "2026-11-02", "description": "Replaced spindle bearings", "cost": 1250.50 }` records a maintenance event and returns it with the fields `id`, `assetId`, `performedOn`, `description`, `cost`.
- `GET /api/assets/{id}/maintenance` returns the maintenance history of that asset, newest first.
- A maintenance event needs a description (at most 500 characters), a cost of zero or more, and a date that is not in the future and not before the asset's purchase date.

Follow the existing conventions of this API. Add tests.
