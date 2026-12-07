# Requirement Definition

| Metadata     | Value          |
| ------------ | -------------- |
| Feature ID   | FTR-002        |
| Feature name | Authentication |
| Version      | 1.0            |
| Status       | Approved       |
| Created date | 2026-12-04     |
| Updated date | 2026-12-04     |

## Background

The current Vue application routes directly to Create User and the backend accepts `POST /api/v1/users` without an authenticated principal. The application needs a secure sign-in/out flow and role-based protection. FTR-001 owns provisioning a profile plus login account; this feature owns authentication and authorization.

## Objective

Provide a usable email/password login backed by database accounts and a server-side session. After login, show an authenticated Hello page. Permit only ADMIN to use the existing Create User screen and endpoint; USER can use the Hello page and logout only.

## Scope

- Session-backed login, current-session lookup, CSRF token retrieval, and explicit logout APIs.
- Accessible `/login` page and authenticated `/` Hello page.
- ADMIN-only frontend navigation/route and backend `POST /api/v1/users` authorization.
- Separate database account persistence and idempotent environment-provided initial ADMIN bootstrap.
- Explicit credentialed CORS behavior and safe authentication/authorization errors.

## Out of scope

- Public registration, general account-management screens, password reset/change, email verification, remember-me, MFA, account lockout, and external identity providers. ADMIN provisioning through FTR-001 Create User is in scope for the combined demo workflow.
- Destructive database changes, data migration execution, deployment, or a full WCAG conformance claim.

## Actors

| Actor             | Goal                                  | Permissions or context                                             |
| ----------------- | ------------------------------------- | ------------------------------------------------------------------ |
| Anonymous visitor | Sign in                               | May access `/login` and CSRF/login endpoints only                  |
| USER              | View Hello page and leave the session | Authenticated role `USER`; cannot use Create User                  |
| ADMIN             | View Hello page and create users      | Authenticated role `ADMIN`; can call existing create-user endpoint |
| Operator          | Provision first administrator         | Supplies email and BCrypt hash through process environment         |

## Preconditions

- PostgreSQL is reachable and the additive auth-account table is present through the configured schema bootstrap.
- An account exists. Initial ADMIN provisioning uses `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD_HASH`.
- Browser clients use an origin explicitly listed in `CORS_ALLOWED_ORIGINS`.

## Trigger

An anonymous visitor navigates to `/login` and submits email/password, or a signed-in user opens `/`, `/users/new`, or activates logout.

## Main flow

1. The browser requests a session-backed CSRF token and submits email/password with credentials enabled.
2. The backend validates the request, normalizes email, authenticates the BCrypt hash, rotates the session identifier, and saves the security context in the server session.
3. The frontend refreshes the CSRF token and navigates to `/`.
4. The Hello page displays the signed-in email and role.
5. An ADMIN opens `/users/new`; FTR-001 creates the profile and auth account with the selected role and initial password.
6. Logout sends a CSRF-protected request; the backend invalidates the session and the frontend navigates to `/login`.

## Alternative flows

- A USER opening `/users/new` is redirected to `/`; the Create User navigation item is not rendered.
- A protected route request without a valid session is routed to `/login`; a 401 during an active session routes to `/login` with an expired-session notice.
- A valid session restored after page reload resolves through `GET /auth/me`.
- Bootstrap finds an existing normalized email and leaves its account, password hash, and role unchanged.

## Exception flows

- Missing/blank or malformed email and missing/empty password return HTTP 400 with safe field errors; password input is not trimmed.
- Unknown email and incorrect password both return HTTP 401 with the same stable code and generic message.
- An unauthenticated protected API request returns HTTP 401; an authenticated USER calling Create User receives HTTP 403.
- A state-changing request without a valid CSRF token is rejected; no request body or credential detail is exposed.
- Server/network failures show generic UI text, retain the email, clear the password after an authentication attempt, and allow explicit retry.

## Functional requirements

| ID     | Requirement                                                                                                                                                                                                                     | Verification                   |
| ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------ |
| FR-001 | `POST /api/v1/auth/login` shall accept email/password and establish an authenticated server-side session on valid credentials.                                                                                                  | TC-001, TC-005, TC-015         |
| FR-002 | Login email shall be required, validated, trimmed, and lowercased with locale-independent rules; password shall be required, used exactly as submitted, and limited to BCrypt's 72 UTF-8 bytes.                                 | TC-002, TC-003, TC-013         |
| FR-003 | Unknown email and incorrect password shall return the same generic HTTP 401 code/message without disclosing which value failed.                                                                                                 | TC-004                         |
| FR-004 | `GET /api/v1/auth/me` shall return only the authenticated email and role; anonymous access shall return HTTP 401.                                                                                                               | TC-005                         |
| FR-005 | `POST /api/v1/auth/logout` shall require authentication and CSRF validation, invalidate the server session, and return HTTP 204.                                                                                                | TC-006, TC-007, TC-015         |
| FR-006 | Anonymous visitors shall see `/login`; successful login shall navigate to `/` and display the authenticated email and role.                                                                                                     | TC-012, TC-015                 |
| FR-007 | The frontend shall render Create User navigation and permit `/users/new` only for ADMIN; USER direct navigation shall return to `/`.                                                                                            | TC-008, TC-012, TC-016         |
| FR-008 | Backend `POST /api/v1/users` shall require ADMIN; anonymous requests shall receive 401 and USER requests 403. The FTR-001 request includes password/role and its response includes the assigned role without password material. | TC-008, TC-009                 |
| FR-009 | Startup shall insert the configured initial ADMIN only when its normalized email is absent and shall never overwrite an existing account/password/role.                                                                         | TC-010                         |
| FR-010 | Account email uniqueness and roles ADMIN/USER shall be enforced by the additive database-backed account model.                                                                                                                  | TC-010, TC-011                 |
| FR-011 | The browser shall obtain and send a session-backed CSRF token for state-changing requests, including login, Create User, and logout.                                                                                            | TC-006, TC-007, TC-009, TC-015 |
| FR-012 | Backend CORS shall allow credentials only for explicitly configured origins and the required methods/headers.                                                                                                                   | TC-011                         |

## Non-functional requirements

| ID      | Quality attribute and measurable requirement                                                                                                                                            | Verification                                  |
| ------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| NFR-001 | Passwords shall be stored only as BCrypt hashes; password/hash and internal account identifiers shall never appear in API responses or frontend state beyond the submitted login field. | TC-003, TC-010, TC-018; source review         |
| NFR-002 | The session cookie shall be HttpOnly; authentication shall use a server-side session and rotate the session identifier on login.                                                        | TC-001, TC-005; security configuration review |
| NFR-003 | API/UI errors shall not expose credentials, hashes, stack traces, SQL, database details, or raw exception messages.                                                                     | TC-004, TC-013, TC-018                        |
| NFR-004 | The account table addition shall be additive/idempotent; Hibernate shall continue to validate rather than create/update the schema.                                                     | TC-010, TC-011; schema review                 |
| NFR-005 | Session-expired and unauthenticated routing shall not render protected content before session/role checks complete.                                                                     | TC-012, TC-016                                |

## Accessibility and security requirements

| ID       | Requirement                                                                                                                                                                        | Verification                            |
| -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| A11Y-001 | Login shall use semantic labeled controls, keyboard submission, associated field errors, first-invalid focus, loading feedback, and accessible server/network error announcements. | TC-013, TC-014                          |
| SEC-001  | Passwords shall not be trimmed or logged; generic credential errors shall be indistinguishable for unknown email and wrong password.                                               | TC-002, TC-004; source/logging review   |
| SEC-002  | CSRF protection shall cover unsafe methods and session cookies shall be HttpOnly; CORS credentials shall never be combined with wildcard origins.                                  | TC-006, TC-007, TC-011; security review |
| SEC-003  | The Create User UI guard shall supplement, not replace, backend ADMIN authorization.                                                                                               | TC-008, TC-009, TC-016                  |

## Business rules

| ID     | Rule                                                                                      | Source                    |
| ------ | ----------------------------------------------------------------------------------------- | ------------------------- |
| BR-009 | Account email is normalized with trim plus `Locale.ROOT` lowercase before lookup/storage. | Approved FTR-002 decision |
| BR-010 | Authentication roles are exactly `ADMIN` and `USER`; only ADMIN may create users.         | Approved FTR-002 decision |
| BR-011 | Initial ADMIN bootstrap is idempotent and does not update an existing account.            | Approved FTR-002 decision |
| BR-012 | The public user profile and authentication account are separate persistence models.       | Approved FTR-002 decision |

## Validation rules

| Input       | Rule                                                                                                               | Rejection behavior                                                                        |
| ----------- | ------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| Email       | Required, valid email, maximum 254 characters, then trimmed and lowercased using locale-independent rules          | HTTP 400 `VALIDATION_ERROR` with safe email field error                                   |
| Password    | Required, non-empty, at most 72 Java characters and 72 UTF-8 bytes; submitted characters are not trimmed or logged | HTTP 400 `VALIDATION_ERROR` with safe password field error                                |
| Credentials | Password encoder must match the stored BCrypt hash for the normalized email                                        | HTTP 401 `INVALID_CREDENTIALS` with the same generic response for all credential failures |
| Role        | Must be `ADMIN` or `USER`                                                                                          | Invalid schema/configuration rejected; API never accepts role assignment from login input |

## Acceptance criteria

| ID     | Given                                                                           | When                                               | Then                                                                                                                          | Test                   |
| ------ | ------------------------------------------------------------------------------- | -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| AC-001 | An existing account with a valid BCrypt hash                                    | Correct email/password are submitted with CSRF     | HTTP 200 returns email/role and an authenticated HttpOnly session is established                                              | TC-001, TC-005         |
| AC-002 | Email contains surrounding whitespace or uppercase letters                      | Login is submitted                                 | Lookup uses the normalized lowercase email; password bytes/characters are unchanged                                           | TC-002                 |
| AC-003 | Email is missing/invalid or password is empty                                   | Login is submitted                                 | HTTP 400 returns safe field errors and authentication is not attempted                                                        | TC-003                 |
| AC-004 | Unknown email or incorrect password                                             | Login is submitted                                 | Both cases return identical generic HTTP 401 code/message and no account detail                                               | TC-004                 |
| AC-005 | An authenticated session exists                                                 | `/auth/me` is requested                            | HTTP 200 returns email/role only; anonymous request returns HTTP 401                                                          | TC-005                 |
| AC-006 | An authenticated session and valid CSRF token exist                             | Logout is submitted                                | HTTP 204; old session cannot access `/auth/me` or Create User                                                                 | TC-006, TC-007         |
| AC-007 | An unsafe request omits or corrupts CSRF token                                  | Login, logout, or Create User is submitted         | Request is rejected and no mutation occurs                                                                                    | TC-007                 |
| AC-008 | A USER or anonymous principal calls `POST /api/v1/users`                        | Request is submitted                               | USER receives 403; anonymous receives 401; ADMIN can create a profile/account with selected role per FTR-001                  | TC-008, TC-009         |
| AC-009 | A configured bootstrap email is absent                                          | Application bootstrap runs                         | One ADMIN account is inserted with provided BCrypt hash and normalized email                                                  | TC-010                 |
| AC-010 | A configured bootstrap email already exists                                     | Application bootstrap runs again                   | Existing account, role, and hash remain unchanged                                                                             | TC-010                 |
| AC-011 | Frontend origin is explicitly configured                                        | Credentialed preflight/request is sent             | CORS returns that exact origin, credentials permission, and approved methods/headers; wildcard is rejected                    | TC-011                 |
| AC-012 | Anonymous visitor opens a protected route                                       | Router resolves the route                          | Login is shown; protected content is not rendered before session validation                                                   | TC-012                 |
| AC-013 | ADMIN logs in through the UI                                                    | Authentication succeeds                            | Browser lands on `/`, Hello displays identity/role, and Create User navigation is available                                   | TC-015, TC-016         |
| AC-014 | USER logs in through the UI                                                     | Authentication succeeds                            | Browser lands on `/`, Hello displays identity/role, Create User navigation is absent, and direct route returns to `/`         | TC-016                 |
| AC-015 | Invalid input, pending login, server/network failure, or expired session occurs | User interacts by keyboard or assistive technology | Labels/errors/focus/loading/announcements are accessible; errors are safe; retry is explicit                                  | TC-013, TC-014         |
| AC-016 | Auth account data is persisted                                                  | Source/schema are reviewed and integration runs    | Account/password hash are separate from FTR-001 profiles; schema is additive, idempotent, and Hibernate remains validate-only | TC-010, TC-011, TC-018 |

## Assumptions

- Other USER accounts, if needed, are provisioned through a trusted operational process outside this feature; no public or in-app registration is introduced.
- The runtime process supplies the initial ADMIN environment variables when bootstrap is required. Missing bootstrap variables do not create a default account.
- The HTTP session is stored server-side using the application servlet session; clustered/shared session storage is outside this feature.
- Production deployment must use HTTPS and configure the session cookie as Secure; local HTTP development may explicitly disable Secure.

## Dependencies

- Spring Security and BCrypt support, PostgreSQL, Java 21, Node.js/npm, Vue Router, existing Axios client, and a configured frontend origin.
- PostgreSQL Testcontainers and a Playwright browser are required for mandatory integration and full-stack E2E gates.

## Constraints

- No frontend dependency is added; Pinia and Axios are already present.
- Keep authentication/session responsibilities in FTR-002. FTR-001 owns its documented profile-plus-account request and UI; this feature enforces ADMIN authorization without owning that form contract.
- Never read or overwrite the user-local `project/backend/application.properties` or `project/frontend/.env`.
- Do not run destructive SQL, migrations, Docker, external-service calls, or local application servers.

## Open questions

No product or security decision remains open within the approved scope. Provisioning additional USER accounts is operational and outside this feature.
