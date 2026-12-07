# Project Context

## Identity and purpose

| Property | Value |
|---|---|
| Project name | Feature Demo |
| Purpose | Demonstrate a traceable, AI-assisted full-stack feature lifecycle |
| Backend base package | `com.example.featuredemo` |
| Document language | English |
| Source-code language | English |
| Character encoding | UTF-8 |

## Technology stack

| Component | Version or choice |
|---|---|
| Backend | Java 21, Spring Boot 4.0.2, Gradle 8.14.3 Wrapper, Groovy DSL |
| Backend persistence | Spring Data JPA, PostgreSQL, Jakarta Bean Validation |
| Backend schema | Existing `schema.sql` bootstrap; Hibernate validates |
| Backend tests | Spring Boot Test, JUnit 5, Mockito, Testcontainers PostgreSQL |
| Frontend | Vue 3, TypeScript strict mode, Vite, Vue Router, Pinia available for shared state |
| Frontend API | Axios with typed service boundary |
| Frontend quality | ESLint, Prettier, Vitest, Vue Test Utils, Playwright |
| Frontend package manager | npm with committed `package-lock.json` |

## Repository locations

| Purpose | Path |
|---|---|
| Backend root | `project/backend` |
| Backend source | `project/backend/src/main/java` |
| Backend resources | `project/backend/src/main/resources` |
| Backend tests | `project/backend/src/test/java` |
| Frontend root | `project/frontend` |
| Frontend source | `project/frontend/src` |
| Frontend unit tests | `project/frontend/tests` |
| Frontend E2E tests | `project/frontend/e2e` |
| Feature documents | `features` |
| Knowledge files | `knowledge` |
| Templates | `templates` |
| Agent instructions and workflow | `agent` |
| Verification scripts | `scripts` |

## Commands

### Backend Linux/macOS

```sh
cd project/backend
./gradlew clean build
./gradlew clean test
```

### Backend Windows

```powershell
cd project\backend
gradlew.bat clean build
gradlew.bat clean test
```

### Frontend

```sh
cd project/frontend
npm ci
npm run type-check
npm run lint
npm run format:check
npm run test:unit
npm run build
npm run test:e2e
```

`npm run test:e2e` requires a running PostgreSQL-backed backend at `http://localhost:8080`, an available browser, and explicit local CORS configuration. Playwright starts the frontend only.

## Local URLs

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8080`
- Backend API base path: `http://localhost:8080/api/v1`

## Database and environment

The backend uses PostgreSQL. Configure `DB_URL`, `DB_USERNAME`, and `DB_PASSWORD` only in the backend process environment. Configure `CORS_ALLOWED_ORIGINS=http://localhost:5173` for local browser development; the default is empty and production origins must be explicit. The frontend reads the public `VITE_API_BASE_URL`; its documented local fallback is `http://localhost:8080/api/v1`. Never expose secrets via `VITE_` variables.

`project/backend/src/main/resources/schema.sql` initializes new databases but does not upgrade existing schemas. Do not silently add or rename migrations. PostgreSQL integration tests require Docker or a compatible Testcontainers runtime.

## Naming conventions

- Java packages are lowercase; Java types use `UpperCamelCase`; methods and fields use `lowerCamelCase`.
- Vue components use PascalCase; composables use the `use` prefix.
- Feature directories use an identifier and short kebab-case name, for example `FTR-001-create-user`.
- Existing requirement IDs use `FR-###`, `NFR-###`, and `BR-###`; tasks use `TASK-###`; tests use `TC-###`; quality gates use `QG-###`.
- Database names use lowercase `snake_case`.
- Public user identifiers are UUIDs; internal database identifiers are never returned by the API.
