Feature request (ticket OWN-77), Spring PetClinic in `apps/external/spring-petclinic`

The front desk often only has the caller's phone number. Add telephone search to the "Find Owners" feature:

- The Find Owners form gets a telephone field next to the last name field.
- `GET /owners?telephone=...` searches owners by telephone. People type numbers in many ways, so ignore spaces, dashes, dots and parentheses, and accept a leading `+1` or `1` country code (owners' numbers are stored as 10 digits).
- One match opens that owner's details page, several matches show the owners list, no match shows the Find Owners page with the same "has not been found" message as the last-name search. Input that cannot be a phone number counts as no match, not as an error.
- If both a last name and a telephone are given, the telephone search wins.
- The existing last-name search must keep working exactly as today.

Add tests for the new behaviour. Tests that need Docker (`MySqlIntegrationTests`, `PostgresIntegrationTests`) can be skipped locally.
