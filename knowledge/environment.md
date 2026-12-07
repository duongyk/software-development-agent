# Environment

## Runtime and build

- Install a Java 21 JDK and use the repository's Gradle Wrapper; a separate Gradle installation is not required.
- Backend build and test commands run from `project/backend/`.
- Frontend install, build, and test commands run from `project/frontend/`.
- The normal application runtime needs a reachable PostgreSQL database. Spring SQL initialization runs the idempotent `schema.sql` bootstrap script at startup; Hibernate validates the resulting schema.
- PostgreSQL integration tests use Testcontainers and therefore require Docker or a compatible container runtime.

## Environment variables

| Variable                        | Required for                   | Description                                                                                                               |
| ------------------------------- | ------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| `DB_URL`                        | Application runtime            | PostgreSQL JDBC URL, such as `jdbc:postgresql://localhost:5432/feature_demo`                                              |
| `DB_USERNAME`                   | Application runtime            | Database account with only the permissions required by the service                                                        |
| `DB_PASSWORD`                   | Application runtime            | Locally managed database credential                                                                                       |
| `CORS_ALLOWED_ORIGINS`          | Backend runtime                | Comma-separated explicit browser origins; set to `http://localhost:5173` for local development. Empty by default.         |
| `BOOTSTRAP_ADMIN_EMAIL`         | Optional first-admin bootstrap | Email for the initial ADMIN account; must be supplied with a BCrypt password hash. Existing accounts are not overwritten. |
| `BOOTSTRAP_ADMIN_PASSWORD_HASH` | Optional first-admin bootstrap | BCrypt hash for the initial ADMIN password; never store the raw password in source or SQL.                                |
| `SESSION_COOKIE_SECURE`         | Backend runtime                | Defaults to `true`; set to `false` only for local HTTP development. Keep `true` with production HTTPS.                    |
| `VITE_API_BASE_URL`             | Frontend build/runtime         | Public API base URL. Example: `http://localhost:8080/api/v1`; local fallback is the same URL.                             |
| `E2E_ADMIN_EMAIL`               | Authenticated E2E only         | Provisioned ADMIN email supplied to the Playwright process; never printed or retained as evidence.                        |
| `E2E_ADMIN_PASSWORD`            | Authenticated E2E only         | Matching ADMIN password supplied to the Playwright process; never printed or retained as evidence.                        |

Configure values in the local shell or an untracked secret manager. Never commit actual credentials.

Only public values may be exposed through `VITE_` variables. Never place passwords, tokens, or database credentials in frontend configuration. The backend reads `CORS_ALLOWED_ORIGINS`; local development should configure it explicitly rather than enabling a development origin globally.

## Local development and tests

Set database and optional bootstrap variables before running `bootRun` from `project/backend/`. Start PostgreSQL separately and create an application database/user with least privilege. If bootstrap email/hash are omitted, no initial administrator is created. Tests requiring a database launch PostgreSQL with Testcontainers; they must not depend on developer-specific local data. Do not use production credentials or data in development or tests.

Run the frontend from `project/frontend/` with `npm ci` followed by `npm run dev`. The browser UI is available at `http://localhost:5173`; the backend API base is `http://localhost:8080/api/v1`. For full-stack Playwright tests, start PostgreSQL and the backend separately with CORS configured before running `npm run test:e2e`. The Playwright configuration starts only Vite.
