# Architecture

## Layers and dependency direction

```text
Browser → Vue View → Component → Service → Axios API client → REST controller
                                                           ↓
                                           Service → Repository → PostgreSQL
```

On the backend, controllers translate HTTP requests and responses and invoke services. Services own use-case rules and transaction boundaries. Repositories provide persistence operations. Entities model persistence and are never exposed as API request or response types. DTOs define the public contract; mappers translate between DTO and domain/persistence representations. Exceptions are converted to stable API errors by centralized advice.

On the frontend, route views compose screens, components own local interaction state, validation modules normalize and validate user input, and typed services call a shared Axios client. Dependencies flow from views/components through services to the API boundary. Do not create shared Pinia state unless more than one feature genuinely needs it.

Dependencies flow inward: controller depends on service; service depends on repository and domain types; repository depends on entity and persistence. A controller must not call a repository directly.

## Persistence

PostgreSQL is the runtime database. `project/backend/src/main/resources/schema.sql` bootstraps the initial schema with idempotent DDL. It does not upgrade an existing schema; compatibility-sensitive changes require an explicitly reviewed database operation. Hibernate validates the schema and must not create or update production tables automatically. Preserve the current bootstrap behavior unless a separately approved migration plan is adopted. Email normalization and a named database unique constraint jointly enforce case-insensitive uniqueness.

## Reliability and observability

Validate all external input. Use transactions around writes. Return stable error codes and safe messages, log unexpected server errors on the server without sensitive request content, and never return stack traces to clients.

The backend permits browser calls only from explicitly configured CORS origins. Local development uses `CORS_ALLOWED_ORIGINS=http://localhost:5173`; the default is empty, so development origins are not implicitly enabled in production. The Vite development server does not define a production API proxy.
