# Testing Strategy

## Test levels

| Level                 | Scope                                                                               | Typical tools                               |
| --------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------- |
| Unit                  | Service rules, normalization, duplicate handling, and mapper behavior in isolation. | JUnit 5, Mockito                            |
| Controller/API        | HTTP status, JSON shape, validation, and error mapping.                             | Spring MVC MockMvc                          |
| Repository            | JPA mappings, query behavior, and database constraints.                             | Spring Boot Test, Testcontainers PostgreSQL |
| Integration           | Application wiring and behavior against PostgreSQL.                                 | Spring Boot Test, Testcontainers PostgreSQL |
| Frontend unit         | Pure validation and service behavior.                                               | Vitest                                      |
| Frontend component    | User-visible behavior, state, and accessible interactions.                          | Vitest, Vue Test Utils, jsdom               |
| Full-stack end-to-end | Browser-driven UI to a running real backend and PostgreSQL.                         | Playwright                                  |

Name tests as `methodOrBehavior_condition_expectedResult` or a similarly explicit convention. Structure each test using Arrange–Act–Assert. Avoid shared mutable test data; each test owns its fixtures and cleanup.

Every acceptance criterion must have at least one test case. Cover success, boundaries, duplicate/conflict cases, invalid input, and safe unexpected-error responses. Use the same PostgreSQL engine in integration tests as production. If Docker is unavailable, report the integration test as BLOCKED or skipped with evidence; do not invent a result.

Frontend service tests must mock the shared API client and never contact an external service. Component tests mock the feature service. Full-stack Playwright tests must not mock the backend and require the backend, PostgreSQL, and a browser to be available. The Playwright web server starts only the Vite frontend. If any required E2E dependency is unavailable, record the gate as BLOCKED or NOT EXECUTED.

## Test integrity

Run backend tests through the Gradle Wrapper and frontend checks through the locked npm scripts. Record the exact command, working directory, execution date, exit code, test counts, skipped cases, and environment limitations. A skipped test is not a passed test. Do not remove or weaken tests to obtain a green build.
