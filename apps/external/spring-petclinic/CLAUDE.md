# Spring PetClinic (external snapshot)

Spring Boot 4 / Java 17 reference app: owners, pets, visits, vets. Server-rendered Thymeleaf pages plus one JSON endpoint (`GET /vets`). Upstream details in `UPSTREAM.md`.

## Layout
| Path | Purpose |
|------|---------|
| `src/main/java/.../owner/` | Owners, pets, visits: entities, `OwnerRepository`, controllers, `PetValidator` |
| `src/main/java/.../vet/` | `Vet`, `Specialty`, `Vets` (JSON/XML wrapper), `VetRepository` (cached `findAll`), `VetController` (`/vets.html` paginated page, `/vets` JSON) |
| `src/main/java/.../system/` | Cache, web config, welcome and error pages |
| `src/main/resources/db/h2/` | Default in-memory schema and seed data (6 vets, specialties radiology/surgery/dentistry) |
| `src/test/java/...` | `@WebMvcTest` controller tests (mocked repositories), `@SpringBootTest` integration tests on H2 |

## Commands
| Task | Command |
|------|---------|
| Tests (no Docker) | `mvn -B test -Dspring-javaformat.skip=true -Dcheckstyle.skip=true "-Dtest=!MySqlIntegrationTests,!PostgresIntegrationTests" -Dsurefire.failIfNoSpecifiedTests=false` |
| One test class | `mvn -B test -Dspring-javaformat.skip=true -Dcheckstyle.skip=true -Dtest=VetControllerTests` |
| Run | `mvn spring-boot:run` → http://localhost:8080 |

`MySqlIntegrationTests` and `PostgresIntegrationTests` need Docker; skip them locally.

## Conventions
- Controllers are package-private `@Controller` classes using constructor injection.
- Repositories are Spring Data interfaces; `VetRepository.findAll()` is `@Cacheable("vets")`.
- Tabs for indentation (spring-javaformat style), Javadoc author tags on classes.
- Controller tests: `@WebMvcTest` + `MockMvc` + `@MockitoBean` repositories. Integration tests: `@SpringBootTest(webEnvironment = RANDOM_PORT)`.
- Keep the HTML pages and existing JSON shape (`{"vetList": [...]}`) backward compatible.
