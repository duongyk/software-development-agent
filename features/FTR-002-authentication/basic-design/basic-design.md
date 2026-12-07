# Basic Design

| Metadata     | Value          |
| ------------ | -------------- |
| Feature ID   | FTR-002        |
| Feature name | Authentication |
| Version      | 1.1            |
| Status       | Approved       |
| Created date | 2026-12-04     |
| Updated date | 2026-12-04     |

## Design overview

Add Spring Security to the existing Spring Boot API and use its servlet `HttpSession` for server-side authentication. Persist login accounts separately from FTR-001 user profiles, hash passwords with BCrypt, and bootstrap the initial ADMIN from process environment. A session-backed CSRF token is retrieved before login and sent on all state-changing browser requests. The Vue application provides a public login route and an authenticated Hello shell; frontend route metadata provides navigation/UX controls, while the backend security chain remains authoritative for Create User access.

No frontend dependency is added. FTR-001 owns the Create User form/API that accepts name, email, initial password, and selected role and atomically creates the profile plus auth account. This feature owns login, server-side session, logout, and ADMIN authorization. The auth table is an additive `CREATE TABLE IF NOT EXISTS` in the existing bootstrap `schema.sql`; Hibernate stays `validate`. No database operation is run during this feature work.

## Backend design overview

Add `spring-boot-starter-security`, a `SecurityFilterChain`, BCrypt `PasswordEncoder`, database-backed `UserDetailsService`, and an `AuthenticationService`. `AuthController` exposes the CSRF, login, current-user, and logout endpoints. On successful credential authentication, it rotates the servlet session ID, saves a new `SecurityContext` through `HttpSessionSecurityContextRepository`, clears the pre-authentication CSRF token, and returns only email and role. Logout uses Spring Security's `SecurityContextLogoutHandler` to invalidate the server session.

The security chain permits only `GET /api/v1/auth/csrf`, `POST /api/v1/auth/login`, and CORS preflight without authentication. `GET /api/v1/auth/me` and `POST /api/v1/auth/logout` require authentication. `POST /api/v1/users` requires `ROLE_ADMIN`; all unmatched routes are denied. CSRF stays enabled for login, logout, and Create User. Security entry-point/access-denied responses and the existing global exception advice use the established safe `ApiErrorResponse` shape.

Login email is trimmed and lowercased with `Locale.ROOT`; password is required but never trimmed or logged. A generic 401 `INVALID_CREDENTIALS` response covers both unknown email and wrong password. Validation failures use HTTP 400 and safe field errors. The service never returns an account entity, password hash, or internal account identifier.

The bootstrap runner accepts only `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD_HASH`. When both are absent it provisions nothing; when only one is supplied or the hash is not BCrypt-shaped it fails with a generic configuration error that does not include values. The repository uses a PostgreSQL `INSERT ... ON CONFLICT (email) DO NOTHING`, so repeated/concurrent startup cannot overwrite an existing account.

## Frontend design overview

Configure the existing Axios instance with `withCredentials: true`, a finite timeout, the existing public API base URL, a response interceptor for authenticated-session 401s, and an in-memory CSRF header value. `auth-service.ts` obtains the CSRF token before login, refreshes it after login, and provides current-user/logout calls. The FTR-001 `user-service.ts` sends name/email/password/role and automatically receives cookie and CSRF behavior through the shared client.

Use the already-installed Pinia package for session identity/loading state. Vue Router exposes `/login`, an authenticated `/` Hello page, and a nested `/users/new` route with `requiresRole: 'ADMIN'`. A global guard waits for session restoration before rendering protected routes; ADMIN sees Create User navigation, USER does not, and USER direct navigation returns to `/`. An API 401 after an established session clears local identity and routes to `/login` with an expired-session notice.

## Screen specification

| Item             | Description                                   |
| ---------------- | --------------------------------------------- |
| Screen ID        | SCR-AUTH-LOGIN                                |
| Screen name      | Sign in                                       |
| Route            | `/login`                                      |
| Purpose          | Authenticate with email and password          |
| Actor            | Anonymous visitor                             |
| Access condition | Public; authenticated users are routed to `/` |

| Item             | Description                                                               |
| ---------------- | ------------------------------------------------------------------------- |
| Screen ID        | SCR-AUTH-HELLO                                                            |
| Screen name      | Hello                                                                     |
| Route            | `/`                                                                       |
| Purpose          | Confirm signed-in identity and provide role-appropriate navigation/logout |
| Actor            | Authenticated USER or ADMIN                                               |
| Access condition | Valid server-side session                                                 |

| Item             | Description                                |
| ---------------- | ------------------------------------------ |
| Screen ID        | SCR-USER-NEW                               |
| Screen name      | Create User                                |
| Route            | `/users/new`                               |
| Purpose          | Preserve the existing create-user workflow |
| Actor            | ADMIN                                      |
| Access condition | Valid server-side session with ADMIN role  |

## Component hierarchy

```mermaid
flowchart TD
    App --> Router
    Router --> LoginView
    Router --> AuthenticatedLayout
    AuthenticatedLayout --> HelloView
    AuthenticatedLayout --> CreateUserView
    LoginView --> AuthStore
    AuthenticatedLayout --> AuthStore
    AuthStore --> AuthService
    CreateUserView --> CreateUserForm
    CreateUserForm --> UserService
    AuthService --> ApiClient
    UserService --> ApiClient
    ApiClient --> BackendAPI
```

## Component responsibilities

| Component                   | Responsibility                                                                 | Inputs                                               | Outputs                                                 |
| --------------------------- | ------------------------------------------------------------------------------ | ---------------------------------------------------- | ------------------------------------------------------- |
| `LoginView`                 | Email/password form validation, loading, safe error display, focus, and submit | User input and optional expired-session route notice | Calls auth store; successful navigation to `/`          |
| `AuthenticatedLayout`       | Session shell, Hello/Create User navigation, and explicit logout action        | Auth store identity and role                         | Renders nested route; invalidates session through store |
| `HelloView`                 | Render the required Hello page with authenticated email and role               | Auth store authenticated user                        | Text-only identity display                              |
| `authStore`                 | Restore session and own shared authenticated identity/loading state            | Auth service result                                  | Reactive `user`, `role`, login/logout/restore actions   |
| `auth-service.ts`           | Typed CSRF/login/me/logout operations                                          | Typed auth requests                                  | Auth response or propagated transport failure           |
| `api-client.ts`             | Shared Axios credentials, CSRF header, timeout, and expired-session callback   | Public API base and in-memory CSRF token             | HTTP transport                                          |
| Vue Router guard            | Protect authenticated/admin routes and route signed-in users away from login   | Route metadata and auth store                        | Allow or redirect navigation                            |
| `AuthController`            | Bind auth HTTP inputs/outputs and establish/invalidate session                 | Typed DTOs and servlet request/response              | Stable status and public auth DTO                       |
| `AuthenticationService`     | Authenticate normalized credentials and map the principal to safe identity     | Login DTO                                            | `Authentication` or authenticated identity response     |
| `AccountUserDetailsService` | Load account hash/role for Spring Security authentication                      | Normalized username                                  | Spring Security principal; no API serialization         |
| `AuthBootstrapService`      | Validate bootstrap configuration and insert initial ADMIN if absent            | Process environment properties                       | Idempotent repository write                             |
| `SecurityErrorHandler`      | Serialize authentication, authorization, and CSRF errors safely                | Security exception and HTTP request                  | Standard `ApiErrorResponse`                             |

## Form fields

| Field    | Type     | Required | Normalization                         | Validation                                                      | Error message                                          |
| -------- | -------- | -------: | ------------------------------------- | --------------------------------------------------------------- | ------------------------------------------------------ |
| Email    | Email    |      Yes | Trim and lowercase with `Locale.ROOT` | Valid email, max 254 characters                                 | Required/format message or generic credential response |
| Password | Password |      Yes | None; do not trim                     | Non-empty; max 72 Java characters and 72 UTF-8 bytes for BCrypt | Required/limit message or generic credential response  |

## UI states

| State                | Behavior                                                                                                |
| -------------------- | ------------------------------------------------------------------------------------------------------- |
| Initial              | Login page is available; protected views wait for session restoration                                   |
| Invalid              | Field errors are associated with controls; focus moves to first invalid field; no login request is sent |
| Submitting           | Submit disabled, status announced, duplicate submissions ignored                                        |
| Invalid credentials  | Generic 401 text; email retained; password cleared; explicit retry available                            |
| Server/network error | Generic safe text; email retained; password cleared; no automatic retry                                 |
| Authenticated        | Navigate to `/`; show Hello identity and role                                                           |
| USER navigation      | Create User item absent; direct `/users/new` returns to `/`                                             |
| Session expired      | Clear local session and navigate to `/login` with a safe notice                                         |
| Logout pending       | Logout control disabled and status announced                                                            |
| Logged out           | Server session invalidated; local identity/CSRF token cleared; navigate to `/login`                     |

## API design

| Method | Path                  | Success                                         | Error outcomes                                                      |
| ------ | --------------------- | ----------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/api/v1/auth/csrf`   | 200 `{token, headerName}`                       | 500 generic safe error                                              |
| POST   | `/api/v1/auth/login`  | 200 `{email, role}` and HttpOnly session cookie | 400 validation, 401 generic `INVALID_CREDENTIALS`, 403 invalid CSRF |
| GET    | `/api/v1/auth/me`     | 200 `{email, role}`                             | 401 `AUTHENTICATION_REQUIRED`                                       |
| POST   | `/api/v1/auth/logout` | 204; session invalidated                        | 401 unauthenticated, 403 invalid CSRF                               |
| POST   | `/api/v1/users`       | 201 public `UserResponse` with role for ADMIN   | 400/409/500; 401 anonymous; 403 USER/invalid CSRF                   |

## Request and response models

| Model                       | Fields                                                                            | Source of contract                         | Exposure rules                                                  |
| --------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------ | --------------------------------------------------------------- |
| `LoginRequest`              | `email`, `password`                                                               | FTR-002 approved requirements              | Password used only for authentication; never logged/returned    |
| `AuthenticatedUserResponse` | `email`, `role`                                                                   | FTR-002 approved requirements              | No account ID/hash or profile persistence data                  |
| `CsrfTokenResponse`         | `token`, `headerName`                                                             | Spring Security CSRF contract              | Token is an anti-forgery value, held in memory only by frontend |
| `ApiErrorResponse`          | Existing `timestamp`, `status`, `code`, `message`, `path`, optional `fieldErrors` | Existing `GlobalExceptionHandler` contract | No exception, credential, hash, SQL, or internal account data   |
| `CreateUserRequest`         | `name`, `email`, `password`, `role`                                               | Updated FTR-001 contract                   | Password is hashed, never returned                              |
| `UserResponse`              | `id`, `name`, `email`, `status`, `role`, `createdAt`, `updatedAt`                 | Updated FTR-001 contract                   | No internal ID or password/hash                                 |

## API integration

| UI operation     | Service method                 | Endpoint            | Success handling                                       | Error handling                                                                             |
| ---------------- | ------------------------------ | ------------------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| Fetch CSRF token | `getCsrfToken()`               | `GET /auth/csrf`    | Store token in module memory                           | Generic connectivity error; no secret logging                                              |
| Login            | `login(request)`               | `POST /auth/login`  | Refresh CSRF, save identity, navigate to `/`           | Map 400 fields; generic 401; generic 5xx/network                                           |
| Restore session  | `getCurrentUser()`             | `GET /auth/me`      | Store email/role                                       | 401 means unauthenticated; other failures keep login usable and show safe error            |
| Logout           | `logout()`                     | `POST /auth/logout` | Clear local identity/token and navigate to `/login`    | Safe generic failure; preserve current identity for explicit retry                         |
| Create user      | Existing `createUser(request)` | `POST /users`       | Display public profile and role; clear password fields | Shared client handles credentials/CSRF; existing safe errors plus password/role validation |

## Validation and error handling

Backend Jakarta validation is authoritative. `LoginRequest` normalizes only email in its compact constructor; password remains byte-for-byte as submitted, must be non-empty, and is limited to BCrypt's 72 UTF-8 bytes. Unknown email and bad password both resolve to the same generic 401 code/message. Security filter errors are serialized using the existing API error shape. The login form does not display raw API JSON, exception text, or backend diagnostics; it maps validation fields and uses fixed safe messages for 400, 401, 5xx, and network failures.

## Database and transaction design

Add `auth_accounts` with `id UUID PRIMARY KEY`, `email VARCHAR(254) NOT NULL`, `password_hash VARCHAR(60) NOT NULL`, `role VARCHAR(20) NOT NULL`, and `created_at`/`updated_at TIMESTAMP WITH TIME ZONE NOT NULL`. Application code supplies UUID and timestamps. Add `uk_auth_accounts_email UNIQUE (email)` (the backing B-tree index enforces concurrent uniqueness), `ck_auth_accounts_email_normalized CHECK (email = lower(email))`, and `ck_auth_accounts_role CHECK (role IN ('ADMIN', 'USER'))`. A BCrypt-format check keeps malformed hashes out of the table. No role index is needed because role filtering occurs in the security principal, not account queries. Do not modify `users`.

`AuthAccountRepository` owns exact normalized-email lookup and a parameterized PostgreSQL insert-if-absent statement using `ON CONFLICT (email) DO NOTHING`; its one statement is atomic and never updates an existing account. Bootstrap runs transactionally. The current application sets `spring.sql.init.mode: always`, so the additive `CREATE TABLE IF NOT EXISTS` statement runs at startup and can add the new relation to an existing database when the configured database role has DDL permission. This narrow additive initialization is not a general schema-upgrade mechanism: it does not repair an incompatible pre-existing auth table, and Hibernate validation will fail if mappings and schema disagree. No destructive SQL, migration, or database operation is executed by this task. Hibernate remains `ddl-auto: validate`.

## Accessibility design

Use semantic `<main>`, `<form>`, visible `<label>`, email/password inputs, native submit/button controls, and a visible heading. Link errors with `aria-describedby`, set `aria-invalid`, focus the first invalid field, announce loading/success through polite status, and announce general errors through `role="alert"`. Keep keyboard submission and visible focus. Use password autocomplete `current-password`; do not render or log the submitted password. Automated checks do not constitute a WCAG conformance audit.

## Responsive behavior

Keep the login form in a single-column, readable content region on narrow and wide screens. Navigation wraps or stacks on small viewports; controls remain full-width where needed and never rely on hover for access. Reuse existing global field/button/focus conventions without changing the existing Create User layout behavior.

## Security considerations

- BCrypt password hashes are stored only in `auth_accounts`; runtime bootstrap hash values are never logged or returned.
- Session authentication is server-side; cookie is HttpOnly and SameSite=Lax. `SESSION_COOKIE_SECURE` defaults to true; local HTTP must explicitly set it false, and production HTTPS must keep it true.
- Session ID is rotated on successful login. Logout invalidates the session. Session fixation protection is verified by comparing session IDs in backend tests.
- Session-backed CSRF is enabled for every unsafe request, including login. Frontend stores the CSRF token only in memory and sends the configured header.
- Credentialed CORS accepts only enumerated origins from `CORS_ALLOWED_ORIGINS`, permits GET/POST/OPTIONS and Content-Type/X-CSRF-TOKEN, and rejects `*`.
- Backend route authorization protects `POST /api/v1/users` independently of frontend guards.
- Password is not trimmed, logged, or included in exceptions. Frontend never stores it in Pinia/local storage and clears it after an attempt.
- `schema.sql` adds only the auth table; no destructive SQL, migration execution, or user-profile changes.

## Sequence flows

```mermaid
sequenceDiagram
    actor Visitor
    participant Login as LoginView
    participant Store as AuthStore
    participant Client as ApiClient
    participant API as Spring Security/AuthController
    participant Accounts as PostgreSQL auth_accounts
    Visitor->>Login: Submit email and password
    Login->>Store: login(credentials)
    Store->>Client: GET /auth/csrf
    Client->>API: GET with credentials
    API-->>Client: CSRF token and session cookie
    Store->>Client: POST /auth/login + CSRF header
    Client->>API: Credentialed request
    API->>Accounts: Load normalized email and BCrypt hash
    Accounts-->>API: Account/role
    API->>API: Verify BCrypt, rotate session ID, save SecurityContext
    API-->>Client: 200 email/role + HttpOnly cookie
    Store->>Client: GET /auth/csrf to refresh token
    Store-->>Login: Authenticated identity
    Login-->>Visitor: Navigate to / and show Hello
```

```mermaid
sequenceDiagram
    actor Admin
    participant UI as CreateUserForm
    participant Client as ApiClient
    participant Security as Spring Security
    participant API as UserController
    Admin->>UI: Submit existing create-user request
    UI->>Client: POST /users + session cookie + CSRF header
    Client->>Security: Credentialed request
    Security->>Security: Require authenticated ROLE_ADMIN and valid CSRF
    Security->>API: Authorized request
    API-->>UI: 201 UserResponse with role; no password/hash
```

## Backend files to create or modify

| File                                                                                                                                                      | Change                                                                                                                        |
| --------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `project/backend/build.gradle`                                                                                                                            | Add Spring Security runtime and Spring Security test support                                                                  |
| `project/backend/src/main/resources/application.yml`                                                                                                      | Add bootstrap property placeholders and explicit session-cookie settings; preserve database/JPA config                        |
| `project/backend/src/main/resources/schema.sql`                                                                                                           | Add idempotent `auth_accounts` table and named unique/check constraints only                                                  |
| `project/backend/src/main/java/com/example/featuredemo/config/WebCorsConfiguration.java`                                                                  | Configure explicit credentialed CORS, methods, and headers for Spring Security                                                |
| `project/backend/src/main/java/com/example/featuredemo/config/SecurityConfiguration.java`                                                                 | Add session, CSRF, authorization, encoder, authentication, and security context configuration                                 |
| `project/backend/src/main/java/com/example/featuredemo/config/SecurityErrorHandler.java`                                                                  | Add stable safe 401/403 JSON responses                                                                                        |
| `project/backend/src/main/java/com/example/featuredemo/entity/AuthAccount.java`, `AuthRole.java`                                                          | Add separate account persistence model and ADMIN/USER roles                                                                   |
| `project/backend/src/main/java/com/example/featuredemo/repository/AuthAccountRepository.java`                                                             | Add account lookup and insert-if-absent repository operations                                                                 |
| `project/backend/src/main/java/com/example/featuredemo/dto/LoginRequest.java`, `AuthenticatedUserResponse.java`, `CsrfTokenResponse.java`                 | Add validated public auth contracts                                                                                           |
| `project/backend/src/main/java/com/example/featuredemo/service/AccountUserDetailsService.java`, `AuthenticationService.java`, `AuthBootstrapService.java` | Add authentication lookup, identity mapping, and safe idempotent bootstrap                                                    |
| `project/backend/src/main/java/com/example/featuredemo/controller/AuthController.java`                                                                    | Add CSRF/login/me/logout endpoints and session lifecycle integration                                                          |
| `project/backend/src/main/java/com/example/featuredemo/exception/GlobalExceptionHandler.java`                                                             | Map controller authentication failures to generic 401                                                                         |
| `project/backend/src/test/java/com/example/featuredemo/`                                                                                                  | Add auth service/controller/security/bootstrap tests and PostgreSQL account integration coverage; preserve all existing tests |

## Frontend files to create

| File                                                        | Purpose                                                              |
| ----------------------------------------------------------- | -------------------------------------------------------------------- |
| `project/frontend/src/models/auth.ts`                       | Typed login, authenticated user, role, and CSRF models               |
| `project/frontend/src/services/auth-service.ts`             | Typed CSRF/login/me/logout operations                                |
| `project/frontend/src/stores/auth-store.ts`                 | Shared session restoration, login/logout, identity, and role state   |
| `project/frontend/src/views/auth/LoginView.vue`             | Accessible email/password form                                       |
| `project/frontend/src/views/HelloView.vue`                  | Authenticated Hello page                                             |
| `project/frontend/src/layouts/AuthenticatedLayout.vue`      | Authenticated navigation, ADMIN-only Create User link, and logout    |
| `project/frontend/tests/unit/services/auth-service.spec.ts` | Mocked API contract tests                                            |
| `project/frontend/tests/unit/stores/auth-store.spec.ts`     | Session/login/logout state tests                                     |
| `project/frontend/tests/unit/components/LoginView.spec.ts`  | Accessible validation and request-state tests                        |
| `project/frontend/tests/unit/router/auth-routing.spec.ts`   | Anonymous/USER/ADMIN route guard tests                               |
| `project/frontend/e2e/authentication.spec.ts`               | Real-browser login, ADMIN Create User access, Hello, and logout flow |

## Frontend files to modify

| File                                                            | Change                                                                                               |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `project/frontend/src/main.ts`                                  | Install the existing Pinia package before the router                                                 |
| `project/frontend/src/router/index.ts`                          | Add login/Hello/Create User route metadata and session/role guards                                   |
| `project/frontend/src/services/api-client.ts`                   | Enable credentials, in-memory CSRF header, and expired-session notification                          |
| `project/frontend/src/services/user-service.ts`                 | No contract change; may remain untouched because shared client adds CSRF/credentials                 |
| `project/frontend/src/styles/main.css`                          | Add login, app navigation, Hello, and logout responsive styling while preserving Create User styles  |
| `project/frontend/playwright.config.ts`                         | No server change; Playwright continues starting only Vite                                            |
| `project/frontend/tests/unit/components/CreateUserView.spec.ts` | Update route assertions only if existing router-guard setup requires it; preserve feature assertions |

## Frontend requirement mapping

| Requirement ID  | Design section                                                    | Decision                                                              |
| --------------- | ----------------------------------------------------------------- | --------------------------------------------------------------------- |
| FR-001–FR-005   | Backend design overview; API design; API integration              | Session login/current-user/logout with safe typed responses and CSRF  |
| FR-006          | Screen specification; UI states; Frontend design overview         | Public `/login`; authenticated `/` Hello; success always lands at `/` |
| FR-007          | Frontend design overview; Component responsibilities              | Router role metadata and ADMIN-only navigation                        |
| FR-008          | Backend design overview; API design; Security considerations      | Backend security filter enforces ADMIN without changing FTR-001 DTOs  |
| FR-009–FR-010   | Database and transaction design                                   | Separate account table, enum constraint, insert-if-absent bootstrap   |
| FR-011–FR-012   | Backend design overview; API integration; Security considerations | Session-backed CSRF and explicit credentialed CORS                    |
| NFR-001–NFR-004 | Database and transaction design; Security considerations          | BCrypt, HttpOnly server session, safe errors, additive schema         |
| NFR-005         | Frontend design overview; UI states                               | Guards delay protected render and route on expiry                     |
| A11Y-001        | Accessibility design; UI states                                   | Labeled controls, associations, focus, status/alert, keyboard support |
| SEC-001–SEC-003 | Backend design overview; Security considerations                  | Preserve password, protect unsafe methods, enforce backend roles      |

## Requirement mapping

| Requirement ID  | Design section                                                       | Decision                                                                                       |
| --------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| FR-001–FR-005   | Backend design overview; API design; Database and transaction design | Authenticate against persisted BCrypt account; save context in HttpSession; explicit me/logout |
| FR-006–FR-007   | Frontend design overview; Screen specification; UI states            | Route unauthenticated visitors to login; ADMIN-only Create User UI                             |
| FR-008          | Backend design overview; API design                                  | Security filter requires ROLE_ADMIN for FTR-001's password/role account-creation POST          |
| FR-009–FR-010   | Database and transaction design                                      | Add auth table, constraints, and no-overwrite bootstrap insert                                 |
| FR-011–FR-012   | Backend design overview; Security considerations                     | CSRF all unsafe calls; explicit origin allowlist with credentials                              |
| NFR-001–NFR-005 | Security considerations; Database and transaction design; UI states  | BCrypt, safe output, cookie/session controls, validate-only schema                             |
| A11Y-001        | Accessibility design                                                 | Accessible login validation and states                                                         |
| SEC-001–SEC-003 | Backend design overview; Security considerations                     | Never trim/log secrets; generic errors; backend authorization authoritative                    |

## Compatibility and approval notes

- Spring Security is explicitly authorized by the feature request. No frontend packages are added.
- `POST /api/v1/users` is ADMIN-only; its updated FTR-001 request includes password/role, and response includes role without password/hash.
- The table addition is additive and idempotent for a new table. Existing startup SQL initialization may create it on an existing database with DDL permission; it does not alter `users` or repair an incompatible pre-existing `auth_accounts` table. No destructive SQL, migration, or user-data operation is run here.
- Existing `project/backend/application.properties` and `project/frontend/.env` are user-local and must remain unread and untouched.
