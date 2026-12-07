# Backend Project Structure

All application packages are rooted at `com.example.featuredemo`.

| Package      | Responsibility                                                                                |
| ------------ | --------------------------------------------------------------------------------------------- |
| `controller` | REST routes, HTTP status, input/output binding, and service delegation. No repository access. |
| `service`    | Use-case orchestration, business rules, normalization, and transaction boundaries.            |
| `repository` | Spring Data persistence interfaces and database queries.                                      |
| `entity`     | JPA persistence models; never use directly as API payloads.                                   |
| `dto`        | API request/response models and validation constraints.                                       |
| `mapper`     | Conversion between API models and persistence/domain representations.                         |
| `exception`  | Domain exceptions, error response types, and global exception handling.                       |
| `config`     | Explicit application configuration where component defaults are insufficient.                 |

Tests mirror the production package structure under `project/backend/src/test/java/com/example/featuredemo`.

## Architecture and persistence

Controllers translate HTTP requests/responses and invoke services. Services own use-case rules and transaction boundaries. Repositories provide persistence operations. Entities model persistence and are not API request/response types. DTOs define public contracts; mappers translate between DTO and domain/persistence representations. Centralized advice converts exceptions to stable API errors.

PostgreSQL is the runtime database. `project/backend/src/main/resources/schema.sql` bootstraps new databases and does not upgrade existing schemas. Hibernate validates the schema; it must not create or update production tables automatically. Preserve this behavior unless a separately approved migration plan is adopted. Use normalized email and a named database unique constraint together for case-insensitive uniqueness.

Validate external input, use transactions around writes, return stable error codes and safe messages, and log unexpected server errors without sensitive request content. Browser origins must be explicit; local development uses `CORS_ALLOWED_ORIGINS=http://localhost:5173`, while the default is empty.
