# Requirement Definition

| Metadata     | Value       |
| ------------ | ----------- |
| Feature ID   | FTR-001     |
| Feature name | Create User |
| Version      | 2.1         |
| Status       | Approved    |
| Created date | 2026-12-03  |
| Updated date | 2026-12-04  |

## Background and objective

Extend the Spring Boot create-user API into an administrator-only account provisioning workflow. An administrator creates an active profile and a BCrypt-backed login account through `/users/new`; the Vue client validates and normalizes input, calls `POST /api/v1/users`, and displays a safe result or actionable error. Authentication and session behavior are defined by FTR-002.

## Scope and actors

| Actor         | Goal                               | Context                                                                                  |
| ------------- | ---------------------------------- | ---------------------------------------------------------------------------------------- |
| Administrator | Create a profile and login account | Authenticated with role ADMIN; uses `/users/new` or authorized JSON API                  |
| User          | Sign in after account provisioning | Account email/password and assigned role are stored in the separate authentication table |

Out of scope: public registration, search/list, update/delete, email delivery, password reset, activation workflow, and production deployment topology. Authentication/session behavior is specified by FTR-002.

## Preconditions and trigger

The backend is connected to PostgreSQL and has valid environment variables. An ADMIN session exists. The administrator opens `/users/new` and submits the form, or an authorized API client posts the JSON request.

## Main flow

1. Administrator enters name, email, password and confirmation, and selects `USER` or `ADMIN`.
2. Frontend trims the name, trims and lowercases email, preserves password bytes exactly, and runs UX validation.
3. Frontend calls the typed user service, which sends `POST /api/v1/users` through the shared Axios client.
4. Backend normalizes and validates input, hashes the password with BCrypt, and atomically persists profile and authentication account.
5. Frontend shows the success result containing public UUID, name, email, status, and role; profile values remain visible and password fields clear.

## Alternative and exception flows

- Client-side invalid input displays associated field errors and focuses the first invalid input without calling the API.
- HTTP 400 maps known backend `fieldErrors` to fields; unmatched errors use the general error region. Values remain.
- HTTP 409 shows a safe duplicate-email field message. Values remain.
- HTTP 500 shows generic text only. Values remain.
- Network failure shows a connection message and allows explicit retry. No automatic retry occurs.
- Reset clears form values and messages without sending a request.

## API contract confirmed from backend

`UserResponse` fields are `id` (UUID string), `name`, `email`, `status`, `role`, `createdAt`, and `updatedAt`. The internal database identifier, submitted password, and hash are never exposed. `ApiErrorResponse` fields are `timestamp`, `status`, `code`, `message`, `path`, and nullable/optional `fieldErrors`, whose members have `field` and `message`.

## Functional requirements

| ID     | Requirement                                                                                                      | Verification                                       |
| ------ | ---------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| FR-001 | Accept ADMIN-authorized `POST /api/v1/users` with required JSON `name`, `email`, `password`, and `role`.         | Backend controller/security tests                  |
| FR-002 | Trim the name and require 1–100 characters after trimming.                                                       | Backend and frontend validation tests              |
| FR-003 | Trim email, validate its format, and lowercase it locale-independently.                                          | Backend and frontend validation/service tests      |
| FR-004 | Persist a user with public UUID, `ACTIVE` status, timestamps, and return HTTP 201 with public fields.            | API, service, PostgreSQL, component, and E2E tests |
| FR-005 | Reject an existing normalized email with HTTP 409 and enforce uniqueness in PostgreSQL.                          | Service/API and PostgreSQL integration tests       |
| FR-006 | Return standardized safe backend errors for validation, conflict, and unexpected failures.                       | Backend API tests                                  |
| FR-007 | Render the Create User screen and required controls at `/users/new`.                                             | TC-016                                             |
| FR-008 | Validate required name and trimmed length 1–100 before API submission.                                           | TC-017–TC-019                                      |
| FR-009 | Validate required email and format; trim and lowercase it before submission.                                     | TC-020–TC-022                                      |
| FR-010 | Submit a valid normalized request to `POST /api/v1/users` through the typed service layer.                       | TC-022                                             |
| FR-011 | Disable Submit while loading and prevent duplicate submissions.                                                  | TC-023–TC-024                                      |
| FR-012 | On HTTP 201 show success and UUID, name, email, and status, without internal ID.                                 | TC-025, TC-035                                     |
| FR-013 | On HTTP 400 map known field errors, show unknown errors generally, and preserve values.                          | TC-026                                             |
| FR-014 | On HTTP 409 show a safe duplicate-email error at email and preserve values.                                      | TC-027                                             |
| FR-015 | On HTTP 500 show a generic safe error and preserve values.                                                       | TC-028, TC-031                                     |
| FR-016 | On network failure show a connection error, preserve values, and allow explicit retry.                           | TC-029                                             |
| FR-017 | Reset clears both values, all messages, and the success result without an API request.                           | TC-030                                             |
| FR-018 | Validate password length 8–72 and confirmation equality without trimming the password.                           | Backend and frontend validation tests              |
| FR-019 | Accept only `ADMIN` or `USER`, default the UI selector to `USER`, and return the selected role.                  | Backend API and frontend component tests           |
| FR-020 | Atomically create the user profile and auth account; BCrypt-hash password and roll back both records on failure. | Service and PostgreSQL integration tests           |

## Non-functional requirements

| ID      | Requirement                                                                                            | Verification                                  |
| ------- | ------------------------------------------------------------------------------------------------------ | --------------------------------------------- |
| NFR-001 | Do not expose a database-generated internal ID or persistence entity in API/UI output.                 | Backend DTO and frontend component tests      |
| NFR-002 | Do not expose stack traces, SQL, internal class names, or secrets in backend or frontend error output. | Backend API and frontend component tests      |
| NFR-003 | Persist normalized email with a PostgreSQL uniqueness constraint for concurrent requests.              | Schema review and PostgreSQL integration test |
| NFR-004 | Keep frontend API configuration public-only and externalize the API base URL from Vue components.      | Configuration/source review                   |
| NFR-005 | Store only BCrypt password hashes; never return, log, or expose password material.                     | Backend unit/API/security review              |

## Accessibility and security requirements

| ID       | Requirement                                                                                                                                                   | Verification                    |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------- |
| A11Y-001 | Use semantic controls, visible associated labels, keyboard operation, error associations, focus management, live regions, and accessible loading feedback.    | TC-016, TC-026, TC-032–TC-034   |
| SEC-001  | Never use `v-html`, show raw JSON/exception details, commit real `.env`, or place secrets in `VITE_` variables. Backend remains authoritative for validation. | TC-031 and source/config review |
| SEC-002  | Require ADMIN authorization for create-user UI and API; enforce authorization in the backend.                                                                 | Security and route tests        |

## Business rules

| ID     | Rule                                                                | Source                        |
| ------ | ------------------------------------------------------------------- | ----------------------------- |
| BR-001 | Email is required and valid after normalization.                    | `knowledge/business-rules.md` |
| BR-002 | Email uniqueness is case-insensitive; persisted email is lowercase. | `knowledge/business-rules.md` |
| BR-003 | Trimmed name length is 1–100 characters.                            | `knowledge/business-rules.md` |
| BR-004 | New user status is `ACTIVE`.                                        | `knowledge/business-rules.md` |
| BR-005 | Public API exposes UUID, not internal database ID.                  | `knowledge/business-rules.md` |
| BR-006 | Errors must not disclose stack traces or implementation details.    | `knowledge/business-rules.md` |

## Acceptance criteria

| ID     | Given                                                                                                                        | When                                    | Then                                                                                                                         | Test                         |
| ------ | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ---------------------------- |
| AC-001 | ADMIN submits valid unused email, name, password, and role                                                                   | API client posts create request         | Profile and login account persist; HTTP 201 includes UUID, ACTIVE, and selected role                                         | TC-001, TC-011               |
| AC-002 | Name has surrounding whitespace                                                                                              | Backend processes it                    | Stored and returned name is trimmed                                                                                          | TC-002                       |
| AC-003 | Email has surrounding whitespace or uppercase letters                                                                        | Backend processes it                    | Email is lowercase and trimmed                                                                                               | TC-003                       |
| AC-004 | Request contains missing/blank fields, name over 100, or malformed email                                                     | API client posts it                     | HTTP 400 safe field error                                                                                                    | TC-004–TC-008, TC-013        |
| AC-005 | Normalized email already exists                                                                                              | API client submits a duplicate          | HTTP 409; no second user is created                                                                                          | TC-009, TC-010               |
| AC-006 | Concurrent duplicate reaches database constraint                                                                             | Persistence insert occurs               | Safe HTTP 409                                                                                                                | TC-014, TC-015               |
| AC-007 | Unexpected backend exception occurs                                                                                          | Request is processed                    | HTTP 500 generic response with no stack trace                                                                                | TC-012                       |
| AC-008 | Browser opens `/users/new`                                                                                                   | Route resolves                          | Create User, labeled inputs, and buttons render                                                                              | TC-016                       |
| AC-009 | Name/email is invalid, password is blank/outside 8–72, confirmation differs, or role is unsupported                          | User submits                            | Associated field errors display; API is not called                                                                           | TC-017–TC-021, TC-037–TC-039 |
| AC-010 | ADMIN enters valid values with surrounding whitespace/case and selects role                                                  | User submits                            | API receives trimmed name, lowercase email, unchanged password, and selected role                                            | TC-022, TC-040               |
| AC-011 | Request is pending                                                                                                           | User attempts another submission        | Submit is disabled and only one request is sent                                                                              | TC-023, TC-024               |
| AC-012 | Backend returns HTTP 201                                                                                                     | Request completes                       | Success and public UUID/name/email/status/role display; profile values remain and password fields clear                      | TC-025, TC-035               |
| AC-013 | Backend returns validation errors                                                                                            | Request completes                       | Known errors map to fields, unknown error is general, values remain                                                          | TC-026                       |
| AC-014 | Backend returns HTTP 409                                                                                                     | Request completes                       | Safe duplicate-email field message displays; values remain                                                                   | TC-027                       |
| AC-015 | Backend returns HTTP 500                                                                                                     | Request completes                       | Generic message displays without stack/exception; values remain                                                              | TC-028, TC-031               |
| AC-016 | Network is unavailable                                                                                                       | Request fails                           | Connection error displays; values remain; explicit retry is possible                                                         | TC-029                       |
| AC-017 | Form contains values/messages/result                                                                                         | User activates Reset                    | Form and messages clear without a second request                                                                             | TC-030                       |
| AC-018 | User operates the form with keyboard and assistive technology                                                                | Validation/loading/success/error occurs | Labels, focus, error relationships, keyboard submit, and live status are available                                           | TC-026, TC-032–TC-034        |
| AC-019 | Password is missing, shorter than 8/longer than 72 characters, over 72 UTF-8 bytes, confirmation differs, or role is missing | ADMIN submits the form                  | Safe field errors appear and no profile/account is persisted                                                                 | TC-037–TC-039                |
| AC-020 | ADMIN submits a valid profile, password, and selected role                                                                   | Account creation succeeds               | Profile and BCrypt account persist together; response includes role but no password/hash; account failure rolls profile back | TC-040–TC-041                |

## Assumptions and constraints

- Updated backend request/response/error contracts are defined by the current Java DTOs and exception response model.
- Successful form values remain visible alongside the success result; Reset clears the result.
- Client validation improves UX only; backend validation is authoritative.
- The frontend base URL comes from `VITE_API_BASE_URL`, falling back to `http://localhost:8080/api/v1`.
- Local browser calls use explicit backend `CORS_ALLOWED_ORIGINS`; no Vite production proxy is used.
- Backend source is in `project/backend/`; frontend source is in `project/frontend/`.
- ADMIN bootstrap and account bootstrap use the environment-backed FTR-002 provisioner; SQL contains no default credentials.

## Dependencies and open questions

Dependencies are Java 21, Node.js/npm, PostgreSQL, Docker for Testcontainers, and an available Playwright browser for full-stack E2E. No unresolved product questions remain. Test execution limitations are recorded in the test report.
