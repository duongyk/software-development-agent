# Feature Request: Create User

| Metadata     | Value                                       |
| ------------ | ------------------------------------------- |
| Feature ID   | FTR-001                                     |
| Feature name | Create User                                 |
| Status       | Approved for full-stack demo implementation |
| Created date | 2026-12-03                                  |

## Background and objective

An administrator needs to create application users through a versioned REST API and browser screen. Each created user has a profile and a database-backed login account with an explicitly selected role. Authentication/session behavior is specified by FTR-002.

The full workflow is:

```text
ADMIN opens Create User → enters name, email and password → selects role
→ frontend validates → POST /api/v1/users → backend validates and atomically persists profile and account
→ frontend displays the created user or a safe error
```

## Actor and preconditions

- **Actor:** An authenticated administrator.
- **Trigger:** The administrator opens `/users/new`, enters profile and login details, chooses `ADMIN` or `USER`, and submits; an authorized API client may send `POST /api/v1/users`.
- **Preconditions:** The administrator has a valid session; frontend/backend are running; PostgreSQL is reachable and configured.

## Existing backend API contract

Request:

```json
{
  "name": "Nguyen Van A",
  "email": "user@example.com",
  "password": "<initial-password>",
  "role": "USER"
}
```

On HTTP `201 Created`, the backend returns `id` (public UUID), `name`, `email`, `status`, `role`, `createdAt`, and `updatedAt`. It does not expose the internal database ID, submitted password, or password hash. The `id` field is the user UUID used by the frontend success result.

The standard error response contains `timestamp`, `status`, `code`, `message`, `path`, and optional `fieldErrors` entries of `{ "field": "...", "message": "..." }`.

## Backend behavior and acceptance criteria

`name`, `email`, `password`, and `role` are required. The name is trimmed and must contain 1–100 characters. The email is trimmed, validated, and normalized to lowercase using locale-independent rules; normalized emails are unique. Password is 8–72 characters, is never trimmed, and is stored only as a BCrypt hash. The selected role is `ADMIN` or `USER`. Profile and login account are persisted atomically; the profile retains UUID and `ACTIVE` status.

1. A valid request creates and persists a user and returns HTTP 201 with a UUID and `ACTIVE` status.
2. Leading/trailing whitespace is removed from the name.
3. Email is trimmed and normalized to lowercase using locale-independent rules.
4. Missing or blank name, name longer than 100 characters after trimming, missing email, and malformed email return HTTP 400 with a safe validation error.
5. A repeated normalized email returns HTTP 409, including case-only variations.
6. PostgreSQL enforces normalized email uniqueness for concurrent requests.
7. Error responses never include a stack trace or persistence detail.
8. Password and role validation failures return HTTP 400 without persisting either profile or account.
9. A valid request creates the profile and BCrypt-backed account in one transaction and returns the selected role without returning password material.

## Frontend route and screen

Route: `/users/new`, rendering the `CreateUserView`.

The screen includes:

- Page title `Create User`.
- Name, email, password, password confirmation, and role controls with visible, associated labels.
- Role selector contains only `USER` and `ADMIN` and defaults to `USER`.
- Submit and Reset buttons.
- Field-level validation areas and a general error area.
- A success result showing public UUID, name, email, status, and selected role; never show an internal database ID or password/hash.

## Frontend behavior

1. An authenticated ADMIN enters name, email, initial password and confirmation, and selects `USER` or `ADMIN`; the client trims the name and trims/lowercases the email, but never trims the password.
2. The client validates required values, trimmed name length 1–100, email format, matching password fields, password length 8–72 and BCrypt's 72-byte limit, and supported role; backend validation remains authoritative.
3. A valid submit sends name/email/password/role to `POST /api/v1/users` through the service layer and disables Submit while in flight.
4. Repeated submission is prevented while a request is running.
5. HTTP 201 shows a success message and the returned UUID, name, email, status, and role. Profile values remain in the form; password and confirmation fields clear.
6. HTTP 400 maps known `fieldErrors` next to fields and sends unmapped errors to the general area; entered values remain.
7. HTTP 409 displays a clear duplicate-email message at the email field and preserves values.
8. HTTP 500 displays a generic server message; no exception detail or stack trace is shown; values remain.
9. A network failure displays a connection message, preserves values, and permits explicit retry without automatic resubmission.
10. Reset clears name, email, password, confirmation, errors, success result, and resets role to `USER` without sending a request.

## Accessibility

- Use semantic form and button elements with visible labels.
- Support keyboard operation, including submission with Enter.
- Associate field errors with inputs using `aria-describedby` and `aria-invalid`.
- Focus the first invalid field after client/server validation failure.
- Announce loading and success through a polite status region and general errors through an alert region.
- Do not use color as the only error indicator.

## Constraints and out of scope

- FTR-001 explicitly changes the create-user request to include password and role; FTR-002 supplies authentication and authorization behavior.
- Backend resides in `project/backend/`; frontend resides in `project/frontend/`.
- No public registration, user search, update, delete, email delivery, or activation workflow is introduced.
- Do not claim full WCAG conformance without a complete audit.
