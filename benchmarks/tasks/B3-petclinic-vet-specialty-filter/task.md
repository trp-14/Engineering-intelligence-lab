Feature request (ticket VET-42), Spring PetClinic in `apps/external/spring-petclinic`

The front desk app consumes the JSON endpoint `GET /vets` and needs to show only the vets who have a given specialty.

Add an optional `specialty` query parameter to `GET /vets`:
- `GET /vets?specialty=radiology` returns only vets that have that specialty, in the same JSON shape as today (`{"vetList": [...]}`).
- Matching is case-insensitive and ignores leading/trailing spaces.
- A specialty that no vet has returns HTTP 200 with an empty `vetList`.
- Without the parameter, or with a blank value, the endpoint returns all vets exactly as it does today.
- The HTML page `/vets.html` must not change.

Add tests for the new behaviour. Tests that need Docker (`MySqlIntegrationTests`, `PostgresIntegrationTests`) can be skipped locally.
