# Feature Request: Authentication

| Metadata     | Value                                  |
| ------------ | -------------------------------------- |
| Feature ID   | FTR-002                                |
| Feature name | Authentication                         |
| Status       | Approved for full-stack implementation |
| Created date | 2026-12-04                             |

## Background and objective

The application currently exposes the Create User screen and API without authentication. Add database-backed email/password authentication with server-side sessions, a login page, an authenticated Hello page, explicit logout, and ADMIN-only access to the existing Create User workflow.

## Actors and preconditions

- **Anonymous visitor:** Opens `/login` and submits email/password.
- **Authenticated USER:** Sees the Hello page and can log out, but cannot access Create User.
- **Authenticated ADMIN:** Sees the Hello page and can access Create User and `POST /api/v1/users`.
- **Operator:** Supplies the initial ADMIN email and BCrypt password hash through process environment variables.
- The backend has PostgreSQL access and the frontend uses an explicitly configured allowed origin.

## Main flow

1. An anonymous visitor opens `/login` and submits email/password.
2. The frontend obtains a CSRF token and submits credentials with the session cookie enabled.
3. The backend validates and normalizes email, authenticates the BCrypt password, and establishes a server-side session.
4. The frontend refreshes its CSRF token and navigates to `/`, which shows the signed-in email and role.
5. An ADMIN may navigate to `/users/new` and create a profile plus login account with an initial password and selected role, as specified by FTR-001.
6. Either authenticated role can explicitly log out; the server invalidates the session and the frontend returns to `/login`.

## API contract

- `GET /api/v1/auth/csrf` returns the CSRF token and header name needed by the browser client.
- `POST /api/v1/auth/login` accepts `{ "email": "...", "password": "..." }`, returns the authenticated email and role on success, and sets an HttpOnly session cookie.
- `GET /api/v1/auth/me` returns the authenticated email and role or HTTP 401.
- `POST /api/v1/auth/logout` requires authentication and CSRF validation, invalidates the server session, and returns HTTP 204.
- `POST /api/v1/users` requires ADMIN; FTR-001 defines its request (`name`, `email`, `password`, `role`) and safe response (public profile fields plus role, no password/hash). Anonymous requests receive HTTP 401 and USER requests receive HTTP 403.
- API errors use the existing safe error response shape. Invalid credentials use the same generic HTTP 401 response for unknown email and incorrect password.

## Data and bootstrap

Authentication accounts use a separate `auth_accounts` table rather than adding credential or role fields to FTR-001's public user-profile table. The table stores normalized unique email, BCrypt password hash, role (`ADMIN` or `USER`), and timestamps. Startup provisioning inserts an ADMIN only when the normalized configured email does not already exist. It never updates an existing account or password. Bootstrap inputs are `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD_HASH`; credential values must not be logged, committed, returned, or placed in frontend configuration.

The schema addition is additive and idempotent for the account table. `schema.sql` remains the bootstrap mechanism and Hibernate remains in validation mode. No destructive SQL, data migration, or database operation is part of this feature.

## Scope and constraints

- Roles are `ADMIN` and `USER`; only ADMIN can see or call Create User.
- No public registration, general account-management screen, password reset, remember-me, or in-app role editing flow is included; ADMIN account creation is handled by FTR-001.
- Passwords are required but never trimmed, logged, or returned. Email is required, validated, trimmed, and lowercased using locale-independent rules.
- Session cookies are HttpOnly. State-changing requests use session-backed CSRF tokens. Credentialed CORS accepts only explicitly configured origins.
- Preserve FTR-001 implementation while updating its approved request/response and UI to include role/password account provisioning. FTR-001 owns that create flow; FTR-002 owns authentication, sessions, and authorization.
- Do not apply database migrations or run the application against user data as part of implementation verification.
