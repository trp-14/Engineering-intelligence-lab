Bug report from Finance (ticket FIN-305)

The asset register shows a negative book value for old equipment. Example: asset AST-0003 (Forklift FL-7, bought 2016-03-15 for 45,000.00, salvage value 5,000.00, useful life 96 months) returns a book value of -8,333.33 from `GET /api/assets/3/book-value?asOf=2026-11-23`. Finance policy FIN-POL-04 says the book value of an asset never goes below its salvage value.

Please fix this in the Enterprise Asset Management API in `apps/enterprise-assets`. Book values for assets that are still within their useful life must not change. Add tests for the fix.
