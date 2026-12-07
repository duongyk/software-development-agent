# Requirement Definition

| Metadata | Value |
|---|---|
| Document title | Requirement Definition |
| Feature ID | FTR-003 |
| Feature name | View My Profile |
| Version | 1.0 |
| Status | Draft for design |
| Created date | 2026-12-05 |
| Updated date | 2026-12-05 |

## Background

FTR-001 provisions user profiles and login accounts, and FTR-002 authenticates users with server-side sessions. Authenticated users currently see their email and role but do not have a dedicated view of their own profile details.

## Objective

Allow an authenticated user to view, without editing, the profile associated with their current authenticated session.

## Scope

- Add a `/profile` screen for authenticated `USER` and `ADMIN` accounts.
- Add the approved, read-only `GET /api/v1/users/me` endpoint.
- Display the current user's public UUID, name, normalized email, status, and role.
- Provide loading, failure, and explicit retry states.

## Out of scope

- Profile editing, password changes, user search/listing, or role changes.
- Accepting a user-supplied profile ID or other identity selector.
- Database schema changes or migrations.
- Changes to existing endpoint contracts or session, CSRF, safe-error, and role-authorization behavior.

## Actors

| Actor | Goal | Permissions or context |
|---|---|---|
| Authenticated USER | View their own profile | Authenticated by the existing server-side session |
| Authenticated ADMIN | View their own profile | Authenticated by the existing server-side session |
| Anonymous visitor | Sign in before viewing a profile | Must not access the protected profile screen or profile data |

## Preconditions

- The backend is connected to the existing PostgreSQL user-profile and auth-account records.
- The requester has an authenticated session corresponding to a user account.

## Trigger

An authenticated user opens `/profile`.

## Main flow

1. The frontend permits an authenticated `USER` or `ADMIN` to open `/profile`.
2. The frontend requests `GET /api/v1/users/me` through the shared API client, sending the existing session cookie.
3. The backend identifies the account from the authenticated session and loads only that account's profile.
4. The backend returns the current user's public UUID, name, normalized email, status, and role.
5. The frontend displays those fields as read-only profile information.

## Alternative flows

- While the request is pending, the screen exposes an accessible loading state.
- If the request fails, the screen displays a safe error and an explicit retry action. Retry sends a new request only after the user activates it.
- If the current session is no longer authenticated, the endpoint responds with the existing safe HTTP 401 error behavior and the frontend follows the existing authentication flow.

## Exception flows

- An unauthenticated direct API request receives HTTP 401 with the existing safe error response; no profile data is returned.
- Network or unexpected server failures are presented without raw response bodies, exception details, or other internal implementation information.
- Handling an authenticated account with no corresponding profile is unresolved; see OQ-001.

## Functional requirements

| ID | Requirement | Verification |
|---|---|---|
| FR-001 | Permit authenticated `USER` and `ADMIN` accounts to access `/profile`; require an anonymous visitor to sign in before viewing the profile. | Frontend route tests and real-browser authorization test; TC-001, TC-002, TC-004 |
| FR-002 | Request the current profile through `GET /api/v1/users/me` using the shared API client and existing session cookie, without sending a user ID or other identity selector. | Frontend service test and backend API test; TC-003 |
| FR-003 | Resolve the profile only from the authenticated session and return the current user's public UUID, name, normalized email, status, and role. | Backend service/API and PostgreSQL integration tests; TC-001, TC-002, TC-003 |
| FR-004 | Return HTTP 401 with the existing safe error response when `GET /api/v1/users/me` is requested without an authenticated session. | Backend security/API test; TC-005 |
| FR-005 | Display the returned profile fields as read-only information in a labeled, semantic structure. | Frontend component and accessibility tests; TC-006 |
| FR-006 | Expose an accessible loading state while the profile request is pending. | Frontend component test; TC-006 |
| FR-007 | On a request failure, display a safe error and provide an explicit retry action that issues another request only when activated. | Frontend service/component and error-state tests; TC-007, TC-008 |

## Non-functional requirements

| ID | Quality attribute and measurable requirement | Verification |
|---|---|---|
| NFR-001 | The profile response and rendered profile view expose only the specified public UUID, name, normalized email, status, and role; they do not expose an internal database ID, persistence entity, password, or password hash. | Backend response and frontend rendering tests; TC-009 |
| NFR-002 | Profile errors do not display stack traces, SQL, internal class names, raw exception details, or secrets. | Backend safe-error and frontend error-rendering tests; TC-005, TC-008 |
| NFR-003 | Profile identity is derived from the authenticated session; the endpoint does not accept a caller-selected user ID or profile identifier. | API contract/security review and backend API test; TC-003 |

## Accessibility and security requirements

| ID | Requirement | Verification |
|---|---|---|
| A11Y-001 | Use a semantic heading and a definition list or equivalent labeled structure for profile fields; make loading, failure, and retry states available to keyboard and assistive-technology users. | Frontend component/accessibility tests; TC-006, TC-007 |
| SEC-001 | Require authentication for the profile endpoint and return only the profile associated with the authenticated principal. | Backend security and PostgreSQL integration tests; TC-001, TC-003, TC-005 |
| SEC-002 | Do not render profile values as HTML or reveal internal identifiers or credential material in the UI. | Frontend rendering and source review; TC-009 |

## Business rules

| ID | Rule | Source |
|---|---|---|
| BR-006 | Public API identifiers use UUIDs and must not expose internal database IDs. | `knowledge/business-rules.md` |
| BR-007 | API errors must not disclose stack traces, SQL, internal class names, or other implementation details. | `knowledge/business-rules.md` |
| BR-009 | Authentication email is trimmed and lowercased with locale-independent rules before account lookup and persistence. | `knowledge/business-rules.md` |
| BR-010 | Account roles are exactly `ADMIN` and `USER`. | `knowledge/business-rules.md` |

## Validation rules

| Input | Rule | Rejection behavior |
|---|---|---|
| `GET /api/v1/users/me` identity | No user ID or other identity selector is accepted; identity comes from the authenticated session. | Do not resolve or return a profile selected by caller input. |
| Authentication session | A valid authenticated session is required. | Return HTTP 401 using the existing safe error response. |

## Acceptance criteria

| ID | Given | When | Then | Test case |
|---|---|---|---|---|
| AC-001 | A `USER` has a valid authenticated session and an existing profile | They open `/profile` | Their public UUID, name, normalized email, status, and role are loaded and displayed read-only | TC-001 |
| AC-002 | An `ADMIN` has a valid authenticated session and an existing profile | They open `/profile` | Their own profile fields are loaded and displayed, not another user's profile | TC-002 |
| AC-003 | A user is authenticated | The frontend requests the profile | It calls `GET /api/v1/users/me` through the shared API client with the session cookie and no caller-selected identity | TC-003 |
| AC-004 | A visitor has no authenticated session | They open `/profile` | The existing authentication flow requires sign-in before profile information can be viewed | TC-004 |
| AC-005 | A request to `GET /api/v1/users/me` has no authenticated session | The endpoint handles the request | It returns HTTP 401 with the existing safe error response and no profile data | TC-005 |
| AC-006 | An authenticated user's profile request is pending or succeeds | The screen updates | Loading is accessible; on success, the specified fields appear under a semantic heading and labeled structure without edit controls | TC-006 |
| AC-007 | An authenticated user's profile request fails | The screen displays the failure | A safe, accessible error and retry action appear; another request occurs only after retry is activated | TC-007, TC-008 |
| AC-008 | The profile API response is rendered | The user inspects the response and screen | Neither internal database IDs nor password material nor unsafe HTML/raw exception details are exposed | TC-008, TC-009 |

## Assumptions

- The existing session and route-guard behavior can be reused for `/profile`.
- FTR-001's atomic profile/account creation means an authenticated account ordinarily has a corresponding profile; the exceptional missing-profile case still requires a product/API decision.
- The shared API client is configured to send the existing session cookie as described by the feature request.
- No response-time or availability target was specified; none is added here.

## Dependencies

- FTR-001's user profile and auth-account records.
- FTR-002's server-side session authentication and frontend authentication flow.
- Approved additive public API contract: `GET /api/v1/users/me`, approved 2026-12-05.
- PostgreSQL-backed backend and the existing shared frontend API client.

## Constraints

- Preserve existing endpoint contracts, session, CSRF, safe-error, and role-authorization behavior.
- Do not change the database schema or introduce a migration.
- Keep backend source/tests under `project/backend/` and frontend source/tests under `project/frontend/`.
- The endpoint is read-only and must not accept a caller-supplied identity selector.

## Open questions

| ID | Question | Impact | Owner / resolution |
|---|---|---|---|
| OQ-001 | What HTTP status and safe response should `GET /api/v1/users/me` return if an authenticated account has no corresponding profile? | Determines the backend exception contract and frontend behavior for inconsistent legacy data. | Product/API owner; resolve during basic design before backend implementation. |

