# Full-Stack Project

This directory contains two independently runnable applications:

- `backend/`: Java 21 and Spring Boot REST API.
- `frontend/`: Vue 3 and TypeScript browser application.

The backend API listens on `http://localhost:8080`; its base path is `http://localhost:8080/api/v1`. The frontend development server listens on `http://localhost:5173`.

## Backend

The active local configuration is `project/backend/application.properties`. Spring Boot loads this file when you run the Gradle Wrapper from `project/backend/`:

```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/feature_demo
spring.datasource.username=${DB_USERNAME}
spring.datasource.password=${DB_PASSWORD}
app.cors.allowed-origins=http://localhost:5173
server.servlet.session.cookie.secure=false
```

Set `DB_USERNAME`, `DB_PASSWORD`, `BOOTSTRAP_ADMIN_EMAIL`, and `BOOTSTRAP_ADMIN_PASSWORD_HASH` in the backend process environment before starting the application. The bootstrap hash must be BCrypt and is used only to create the initial ADMIN when that email does not exist; it never overwrites an existing account. The local properties file is ignored by Git. `SESSION_COOKIE_SECURE=false` is for local HTTP only; keep it true in HTTPS deployments. Spring Boot does not load a backend `.env` file automatically. The CORS origin list defaults to empty in `application.yml`; the local properties file explicitly allows the frontend origin.

`BOOTSTRAP_ADMIN_PASSWORD_HASH` must be a BCrypt hash for the password you intend to use. Supply the hash and email through the backend process environment; do not put a raw password or a known demo credential in SQL or tracked files. If either bootstrap variable is absent, startup creates no default account.

Run the Gradle Wrapper from `project/backend/` (`.\gradlew.bat bootRun` on Windows or `./gradlew bootRun` on Linux/macOS).

## Frontend

The active frontend configuration is `project/frontend/.env`, which Vite loads automatically:

```dotenv
VITE_API_BASE_URL=http://localhost:8080/api/v1
```

Run `npm ci` and `npm run dev` from `project/frontend/`. The `.env` file is ignored by Git. `VITE_` values are public browser configuration and must never contain credentials.

## Full-stack E2E

Start PostgreSQL and the backend before running `npm run test:e2e` from `frontend/`. Playwright starts Vite only and uses the real backend and database; it does not install browsers or mock the backend.
