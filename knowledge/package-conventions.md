# Package Conventions

All application packages are rooted at `com.example.featuredemo`.

| Package | Responsibility |
|---|---|
| `controller` | REST routes, HTTP status, input/output binding, and service delegation. No repository access. |
| `service` | Use-case orchestration, business rules, normalization, and transaction boundaries. |
| `repository` | Spring Data persistence interfaces and database queries. |
| `entity` | JPA persistence models; never use directly as API payloads. |
| `dto` | API request/response models and validation constraints. |
| `mapper` | Conversion between API models and persistence/domain representations. |
| `exception` | Domain exceptions, error response types, and global exception handling. |
| `config` | Explicit application configuration where component defaults are insufficient. |

Tests mirror the production package structure under `project/backend/src/test/java/com/example/featuredemo`.

The frontend is organized by responsibility under `project/frontend/src/`: `views`, `components`, `services`, `models`, `validation`, `router`, and `styles`. Frontend tests live under `project/frontend/tests/`, while browser-based full-stack tests live under `project/frontend/e2e/`.
