# Basic Design

| Metadata | Value |
|---|---|
| Feature ID | FTR-003 |
| Feature name | View My Profile |
| Version | 1.0 |
| Status | Draft for implementation planning |
| Created date | 2026-12-05 |
| Updated date | 2026-12-05 |

OQ-001 was resolved by user input on 2026-12-05: an authenticated account without a matching profile receives `404 Not Found` with the safe `USER_PROFILE_NOT_FOUND` error.

## Design overview

Add a protected `/profile` page and an authenticated, read-only `GET /api/v1/users/me` endpoint. The backend derives the profile identity from the current session principal and returns only the public UUID, name, normalized email, status, and role. The frontend calls the endpoint through the existing typed user service and shared Axios client, and renders the result as read-only labeled information.

The change is additive: it introduces no database schema change, migration, dependency, or change to existing API contracts. The existing session, CSRF, safe-error, and explicit CORS behavior remains in force. A missing profile is reported as a safe 404 response.

## Backend design overview

`UserController` adds `GET /me` beneath `/api/v1/users`. It accepts Spring Security's current `Authentication` and delegates the use case to `UserService`; it accepts no request body, user ID, query parameter, or other identity selector. Add an explicit authenticated GET matcher for `/api/v1/users/me` in `SecurityConfiguration`; the current catch-all denies unmatched routes. Both `USER` and `ADMIN` are authorized.

`UserService` uses `Authentication.getName()` as the account email and obtains the role from its authenticated `ROLE_USER` or `ROLE_ADMIN` authority. `AccountUserDetailsService` builds the principal name from the stored account email, and user creation stores normalized lowercase emails. The service loads the matching profile through the existing `UserRepository.findByEmailIgnoreCase` query and maps it to a new profile-specific response DTO. If no profile matches, throw a dedicated profile-not-found exception and map it to HTTP 404 with code `USER_PROFILE_NOT_FOUND` and a safe message. Do not reuse `UserResponse`, because it also exposes creation and update timestamps outside this feature's response contract.

Keep the controller thin and the lookup/mapping in the service. Run the lookup in a read-only transaction. Do not log profile values or credentials. When the repository returns no profile, map the dedicated exception to the resolved safe 404 response.

## Frontend design overview

Add a `/profile` child route beneath the existing authenticated layout, without a role restriction, so authenticated `USER` and `ADMIN` accounts can use it. Add a profile navigation link for authenticated users. `ProfileView` owns local loading, result, and error state; it calls a typed `getMyProfile` operation in the existing user service. The service uses the shared API client, which already sends the HttpOnly session cookie with credentials.

Keep the response model separate from account/session identity in the auth store. The route guard remains the access-control UX; backend authentication remains authoritative. Do not add a dependency, API proxy, or shared global profile store.

## Screen specification

| Item | Description |
|---|---|
| Screen ID | SCR-003 |
| Screen name | My Profile |
| Route | `/profile` |
| Purpose | View the profile associated with the current authenticated session |
| Actor | Authenticated `USER` or `ADMIN` |
| Access condition | Existing authenticated route guard; anonymous visitors are redirected to the existing sign-in flow |

## Component hierarchy

```mermaid
flowchart TD
    AuthenticatedLayout --> ProfileView
    ProfileView --> UserService
    UserService --> ApiClient
    ApiClient --> UsersMeEndpoint
    UsersMeEndpoint --> UserController
    UserController --> UserServiceBackend
    UserServiceBackend --> UserRepository
```

## Component responsibilities

| Component | Responsibility | Inputs | Outputs |
|---|---|---|---|
| `AuthenticatedLayout` | Expose the profile navigation link within the signed-in shell | Auth store user | Navigation to `/profile` |
| `ProfileView` | Load and display profile state; initiate retries only on user action | None | Accessible loading, success, or safe failure UI |
| `user-service.ts` | Call the profile endpoint through the shared client | No caller-selected identity | Typed profile response or propagated transport failure |
| `UserController` | Enforce the HTTP boundary and delegate the authenticated principal | `Authentication` | `MyProfileResponse` |
| `UserService` | Resolve the profile from the principal and map the public response | Principal email and role authority | Profile DTO or profile-not-found exception |
| `UserRepository` | Retrieve the matching profile using the existing email lookup | Normalized principal email | Optional user profile |

## Form fields

This screen is read-only and has no form fields or edit controls.

## UI states

| State | Behavior |
|---|---|
| Loading | On route entry and while an explicitly requested retry is pending, show an accessible status message. Disable the retry action while the request is in flight. |
| Success | Render the five response fields in a semantic definition list below the page heading. Do not render edit controls. |
| Failure | Show a safe general error in an alert region and a visible retry button. Do not retry automatically; a new request occurs only after the user activates retry. |
| Session expired | Preserve the shared API client's existing 401 handling, which clears the session and navigates to the sign-in flow. |
| Authenticated profile missing | Show a safe not-found message and retry action; the API returns `404 USER_PROFILE_NOT_FOUND`. |

## API design

| Method | Path | Request | Success | Error outcomes |
|---|---|---|---|---|
| `GET` | `/api/v1/users/me` | No body or identity selector; session cookie only | `200 OK` with `MyProfileResponse` | Anonymous request: existing `401` safe error (`AUTHENTICATION_REQUIRED`). Authenticated account without a profile: `404` safe error (`USER_PROFILE_NOT_FOUND`). Unexpected failure: existing generic `500` safe error. |

Add an explicit authenticated matcher for this GET route because `SecurityConfiguration` currently denies all other unmatched requests. The endpoint must not accept a path ID, query ID, or caller-selected email.

## Request and response models

| Model | Fields | Source of contract | Exposure rules |
|---|---|---|---|
| Request | No body, query parameters, or path parameters | Approved requirement and session-authentication design | Identity comes only from the authenticated principal |
| `MyProfileResponse` | `id: UUID`, `name: String`, `email: String`, `status: UserStatus`, `role: AuthRole` | New response DTO; field names/types align with existing public user conventions | `id` is the public UUID; omit internal database ID, timestamps, entity fields, passwords, and password hashes |
| API error | Existing `timestamp`, `status`, `code`, `message`, and `path` fields | `ApiErrorResponse` and existing security/global handlers | Preserve safe 401 and generic 500 behavior; map profile absence to safe 404 `USER_PROFILE_NOT_FOUND` |

## API integration

| UI operation | Service method | Endpoint | Success handling | Error handling |
|---|---|---|---|---|
| Load or retry profile | `getMyProfile()` | `GET /users/me` through `apiClient` | Return typed profile data to the view | Propagate transport errors; the view displays generic safe text. Existing 401 handling redirects an expired session through the auth flow. |

## Validation and error handling

There is no caller-supplied identity input to validate. Backend authentication is required, and profile lookup uses only the principal email. Do not turn a missing profile into an empty success response: return HTTP 404 with code `USER_PROFILE_NOT_FOUND` and message “The profile for the authenticated account was not found.” Other unexpected backend failures use the existing generic 500 response. The frontend must not display raw response bodies, exception details, or stack traces.

## Database and transaction design

No schema, constraint, index, migration, or seed change is required. Reuse the `users` and `auth_accounts` records created by the existing flows. Resolve the profile with `UserRepository.findByEmailIgnoreCase`; derive role from the authenticated security authority rather than exposing or querying an internal database identifier. Execute the read in a read-only service transaction. `schema.sql` remains a bootstrap definition and Hibernate continues to validate the schema.

## Accessibility design

Use one visible `h1` and a `dl` with `dt`/`dd` pairs for profile labels and values. Announce loading with a `role="status"` region. Expose failures through an assertive alert region. The retry button must be a native keyboard-operable button with visible focus and a clear label; disable it while loading. Do not use color as the only status indicator.

## Responsive behavior

Use the existing application card and responsive layout. Keep labels and values readable on narrow screens; allow long email values to wrap without horizontal page scrolling. No new breakpoint or UI framework is required.

## Security considerations

The backend is authoritative for authentication and profile ownership. The only identity source is the authenticated session; the endpoint accepts no user selector. Permit both existing roles and no others. Serialize only the five specified public fields, and render them using normal Vue text interpolation. Preserve HttpOnly session cookies, CSRF behavior for unsafe requests, explicit CORS configuration, and safe error handling. Do not log profile values, tokens, or credentials.

## Sequence flows

```mermaid
sequenceDiagram
    actor User
    participant Browser
    participant Router
    participant UserService as Frontend user-service
    participant API as Shared API client
    participant Controller as UserController
    participant BackendService as UserService
    participant Repository as UserRepository

    User->>Browser: Open /profile
    Browser->>Router: Resolve protected route
    Router->>Router: Restore authenticated session
    Router-->>Browser: Render ProfileView
    Browser->>UserService: getMyProfile()
    UserService->>API: GET /users/me (session cookie)
    API->>Controller: GET /api/v1/users/me
    Controller->>BackendService: Resolve from Authentication
    BackendService->>Repository: findByEmailIgnoreCase(principal email)
    Repository-->>BackendService: Matching profile
    BackendService-->>Controller: MyProfileResponse
    Controller-->>Browser: 200 JSON with five public fields
    Browser-->>User: Read-only labeled profile
```

## Backend files to create or modify

| File | Change |
|---|---|
| `project/backend/src/main/java/com/example/featuredemo/controller/UserController.java` | Add authenticated `GET /me` handler using the current `Authentication` |
| `project/backend/src/main/java/com/example/featuredemo/service/UserService.java` | Add read-only principal-scoped lookup and response mapping; throw profile-not-found exception when no profile matches |
| `project/backend/src/main/java/com/example/featuredemo/dto/MyProfileResponse.java` | Add a response DTO with only the five approved public fields |
| `project/backend/src/main/java/com/example/featuredemo/exception/ProfileNotFoundException.java` | Add a specific exception for a missing profile |
| `project/backend/src/main/java/com/example/featuredemo/exception/GlobalExceptionHandler.java` | Map profile absence to the stable safe 404 error |
| `project/backend/src/main/java/com/example/featuredemo/config/SecurityConfiguration.java` | Explicitly authorize authenticated GET `/api/v1/users/me` for existing authenticated roles |
| `project/backend/src/test/java/com/example/featuredemo/controller/UserControllerTest.java` | Verify endpoint method, response, and no caller-selected identity |
| `project/backend/src/test/java/com/example/featuredemo/controller/UserControllerSecurityTest.java` | Verify anonymous 401 and authenticated access for `USER` and `ADMIN` |
| `project/backend/src/test/java/com/example/featuredemo/service/UserServiceTest.java` | Verify principal-scoped lookup, public-field mapping, and profile-not-found exception |
| `project/backend/src/test/java/com/example/featuredemo/exception/GlobalExceptionHandlerTest.java` | Verify the safe 404 response and stable error code |
| `project/backend/src/test/java/com/example/featuredemo/repository/UserRepositoryIntegrationTest.java` | Verify the existing normalized-email lookup against PostgreSQL if additional coverage is needed |

## Frontend files to create

| File | Purpose |
|---|---|
| `project/frontend/src/views/profile/ProfileView.vue` | Read-only profile screen with loading, safe failure, and explicit retry states |
| `project/frontend/tests/unit/components/ProfileView.spec.ts` | Verify semantic display and accessible loading/error/retry behavior |
| `project/frontend/e2e/profile.spec.ts` | Verify real authenticated profile flow when full-stack E2E prerequisites are available |

## Frontend files to modify

| File | Change |
|---|---|
| `project/frontend/src/router/index.ts` | Add the authenticated `/profile` route |
| `project/frontend/src/layouts/AuthenticatedLayout.vue` | Add a profile link for authenticated users |
| `project/frontend/src/services/user-service.ts` | Add typed `getMyProfile()` calling `/users/me` through `apiClient` |
| `project/frontend/src/models/user.ts` | Add the five-field profile response type |
| `project/frontend/tests/unit/services/user-service.spec.ts` | Verify endpoint and response mapping |
| `project/frontend/tests/unit/router/auth-routing.spec.ts` | Verify anonymous and authenticated route behavior |
| `project/frontend/tests/unit/components/AuthenticatedLayout.spec.ts` | Verify profile navigation visibility |

## Frontend requirement mapping

| Requirement ID | Design section | Decision |
|---|---|---|
| FR-001 | Screen specification; Frontend design overview | Add a child route under the existing authenticated layout; allow both roles |
| FR-005 | UI states; Accessibility design | Display response fields read-only in a labeled definition list |
| FR-006 | UI states; Accessibility design | Announce loading with a status region |
| FR-007 | UI states; API integration | Show safe failure and retry only on explicit user action |
| SEC-002 | Security considerations | Use normal Vue text interpolation; exclude internal and credential data |

## Requirement mapping

| Requirement ID | Design section | Decision |
|---|---|---|
| FR-001 | Screen specification; Security considerations | Protected `/profile` route for authenticated `USER` and `ADMIN` |
| FR-002 | API design; API integration | Shared client calls `GET /users/me` with session cookie and no identity selector |
| FR-003 | Backend design overview; API design; Request and response models; Sequence flows | Resolve identity from the current principal, return only the five approved fields, and return the resolved safe 404 when no profile exists |
| FR-004 | API design; Validation and error handling | Preserve existing safe 401 response for anonymous requests |
| FR-005 | Screen specification; Component responsibilities; Accessibility design | Render read-only semantic profile information |
| FR-006 | UI states; Accessibility design | Provide an accessible loading status |
| FR-007 | UI states; API integration; Validation and error handling | Show safe failure and require explicit retry activation |
| NFR-001 | Request and response models; Security considerations | Use a dedicated DTO containing only public fields |
| NFR-002 | Validation and error handling; Security considerations | Preserve sanitized API errors and generic UI error text |
| NFR-003 | API design; Backend design overview; Security considerations | Accept no identity selector; use the authenticated principal |
| A11Y-001 | Accessibility design; UI states | Use semantic labels and accessible status/error/retry controls |
| SEC-001 | Backend design overview; API design; Security considerations | Require authentication and resolve only the principal's profile |
| SEC-002 | Security considerations; Request and response models | Exclude internal IDs/credentials and render values as text |

## Compatibility and approval notes

The `GET /api/v1/users/me` additive contract is approved in [feature.md](../feature.md). No existing endpoint, database schema, session, CSRF, or dependency change is approved or required. OQ-001 is resolved by user input: the missing-profile response is HTTP 404 with code `USER_PROFILE_NOT_FOUND` and a safe message.

## Open questions

| ID | Question | Impact | Owner / resolution |
|---|---|---|---|
| OQ-001 | What HTTP status and safe response should `GET /api/v1/users/me` return if an authenticated account has no corresponding profile? | Determines the backend exception contract and frontend behavior for inconsistent legacy data. | Decision provided by user on 2026-12-05: HTTP 404, code `USER_PROFILE_NOT_FOUND`, safe message “The profile for the authenticated account was not found.” |
