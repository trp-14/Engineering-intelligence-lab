# C3 grading notes (never copied into an agent worktree)

Multi-file feature on external code (controller, repository, Thymeleaf template), no seeded defect. Hidden tests are `@SpringBootTest` integration tests over the real H2 seed data (George Franklin 6085551023, Betty Davis 6085551749), so any correct implementation passes: derived query, `@Query`, or in-memory filtering. Redirects are accepted whether or not the HTTP client follows them. `Accept-Language: en` makes the "has not been found" text locale-independent.

Expected on the start state: `lastNameSearchStillWorks` passes; the telephone tests fail because the parameter is ignored and all owners are listed; `findFormHasTelephoneField` fails.

Not verifiable offline (Maven Central is blocked in the authoring workspace): the reference's normalization logic was unit-checked with plain Java; the full check is `validate_task.py` on the author's machine.
