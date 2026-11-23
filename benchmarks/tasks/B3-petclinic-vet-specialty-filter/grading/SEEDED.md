# B3 grading notes (never copied into an agent worktree)

Feature task on external code (Spring PetClinic, unmodified upstream snapshot). Start state = the snapshot as committed; no defect is seeded.

`reference.patch` filters in `VetController` over the cached `findAll()`. Hidden tests are `@SpringBootTest` integration tests over the real H2 seed data and check behaviour only, so a repository-query or service-layer implementation passes too.

Expected on the start state: `noFilterReturnsAllVets`, `blankFilterReturnsAllVets` and `htmlVetListStillWorks` pass (the parameter is ignored), the four filter tests fail.

Not verifiable offline (Maven Central is not reachable from the authoring workspace): run `python3 benchmarks/runner/validate_task.py B3-petclinic-vet-specialty-filter` with JDK 17+ and Maven before the first benchmark run.
