# Feature Request: View My Profile

| Metadata | Value |
|---|---|
| Feature ID | FTR-003 |
| Feature name | View My Profile |
| Status | Approved for requirements and implementation planning |
| Created date | 2026-12-05 |

## Background and objective

FTR-001 provisions a user profile and login account, and FTR-002 authenticates users with server-side sessions. Authenticated users currently see their email and role, but do not have a dedicated view of their own profile details. Add a read-only profile page that shows the profile belonging to the current authenticated session.

## Actors and preconditions

- **Authenticated USER or ADMIN:** Opens `/profile` to view their own profile.
- **Anonymous visitor:** Must sign in before accessing the profile page or API.
- The backend has access to the existing PostgreSQL user profile and auth account records.

## Main flow

1. An authenticated user opens `/profile`.
2. The frontend calls `GET /api/v1/users/me` through the shared API client with the existing session cookie.
3. The backend identifies the account from the authenticated session, loads only the corresponding profile, and returns its public profile details and role.
4. The frontend displays the profile details without allowing edits.

## API contract addition

Add the authenticated, read-only endpoint `GET /api/v1/users/me`. It accepts no user ID or other identity selector. On success it returns the current user's public UUID, name, normalized email, status, and role. It never returns the internal database ID, password, password hash, or another user's data. An unauthenticated request returns HTTP 401 using the existing safe error response.

The requester approved this additive public API contract on 2026-12-05. No existing endpoint contract is changed.

## Scope and constraints

- Add a `/profile` screen for authenticated `USER` and `ADMIN` roles.
- Show the current user's name, email, status, and role, with loading, error, and retry states.
- Identify the profile only from the authenticated session; do not accept a user-supplied profile ID.
- Keep the feature read-only; profile editing, password changes, user search, and role changes are out of scope.
- Reuse the existing profile and auth-account records; no database schema change or migration is requested.
- Preserve the existing session, CSRF, safe-error, and role-authorization behavior.
- Keep backend source/tests under `project/backend/` and frontend source/tests under `project/frontend/`.

## Security and accessibility

- The backend requires authentication for the endpoint and returns only the profile associated with the current principal.
- The frontend must not render untrusted values as HTML or reveal internal identifiers or credential material.
- Use semantic headings and a definition list or equivalent labeled structure for profile fields.
- Make loading, failure, and retry states available to keyboard and assistive-technology users.

## Approval

The user explicitly approved adding `GET /api/v1/users/me` to support this feature. This approval is limited to the read-only, session-scoped endpoint and does not approve unrelated API or schema changes.
