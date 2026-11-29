# C1 grading notes (never copied into an agent worktree)

Feature task, no seeded defect. The ticket gives the business rules and the JSON field names. It deliberately does **not** repeat the API's conventions; the hidden tests check them because they already exist in the repository before v2 was written:

| Convention tested | Where it is documented before v2 |
|---|---|
| Writes need `CanManage` (viewer → 403), reads need `CanView`, anonymous → 401 | `CLAUDE.md` Rules; every existing endpoint |
| Unknown asset → 404 | `GET /{id}`, `transfer`, `retire`, `book-value` |
| Retired asset → 409 for a change | `transfer` and `retire` |
| Validation via `ValidationProblem` with per-field errors (field names checked case-insensitively) | `CLAUDE.md` Rules; `POST /api/assets`, `transfer` |
| Create returns 201 | `POST /api/assets` |

Not tested on purpose: money rounding (documented in `CLAUDE.md`, but the existing asset create does not round, so the convention is ambiguous in code), the exact error text, and the response shape beyond the ticket's field names (read with `JsonDocument`).

Verified offline: reference implementation + hidden tests compile; full validation (`validate_task.py`) runs on the author's machine.
