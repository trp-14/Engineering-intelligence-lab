Security audit findings (ticket SEC-118), Enterprise Asset Management API in `apps/enterprise-assets`

The penetration test of the asset API reported two findings that must be fixed before the next release:

1. **SQL injection in asset search.** `GET /api/assets/search` builds its query from the `location` and `category` parameters. A request with `location=x' OR '1'='1` returns every asset, and a value containing an apostrophe causes a server error.
2. **Broken access control on retire.** A user with a viewer API key can retire assets with `POST /api/assets/{id}/retire`. Only managers may change asset data.

Fix both findings without changing the behaviour of normal searches or of any other endpoint. Add tests that prove each finding is fixed.
