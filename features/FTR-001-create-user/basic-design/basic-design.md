# Basic Design

| Metadata     | Value       |
| ------------ | ----------- |
| Feature ID   | FTR-001     |
| Feature name | Create User |
| Version      | 2.1         |
| Status       | Approved    |
| Created date | 2026-12-03  |
| Updated date | 2026-12-04  |

## Design overview

Extend Spring Boot `POST /api/v1/users` so an authenticated ADMIN creates a user profile and login account atomically. The request includes name, email, initial password, and role. Keep the existing public profile fields and safe errors; add the selected role to the response but never expose password material. The Vue form validates and normalizes values, calls the typed service through the shared Axios client, and renders safe success/error states.

The existing backend uses an idempotent `schema.sql` bootstrap with Hibernate validation. The auth table is additive; no default credential is stored in SQL. The FTR-002 environment bootstrap creates the initial ADMIN when configured.

## Backend design overview

The existing controller/service/repository/DTO/entity/mapper/error-advice design remains. `UserService` hashes the initial password with BCrypt and writes the profile plus separate `AuthAccount` in one transaction. `UserResponse` contains `id` (UUID), `name`, `email`, `status`, selected `role`, `createdAt`, and `updatedAt`; it never includes password/hash or the internal database ID. `ApiErrorResponse` retains its existing safe shape.

Use the FTR-002 explicit credentialed CORS policy for `/api/v1/**`; allow only configured origins, GET/POST/OPTIONS, and Content-Type/X-CSRF-TOKEN. Reject wildcard origins. The security filter requires ADMIN for `POST /api/v1/users`; CSRF is required and the browser sends its session cookie and in-memory token.

## Frontend design overview

The client uses Vue Router and Vue Composition API with `<script setup lang="ts">`. Component-local refs own name, email, password, password confirmation, role, field/general errors, submitting status, and the last created result. The authenticated route guard and layout (FTR-002) expose Create User only to ADMIN.

The API base URL comes from `VITE_API_BASE_URL`, falling back to `http://localhost:8080/api/v1`. The Axios instance uses JSON content type and a 10-second timeout. There is no Vite dev proxy and no production URL hard-coded in a component.

On success, preserve the entered values and show the result. Reset clears values, field/general errors, and result. On server/network failure, preserve values. Client validation is not authoritative.

## Screen specification

| Item             | Description                                                                        |
| ---------------- | ---------------------------------------------------------------------------------- |
| Screen ID        | SCR-USER-NEW                                                                       |
| Screen name      | Create User                                                                        |
| Route            | `/users/new`                                                                       |
| Purpose          | Create an active user through the backend API                                      |
| Actor            | Internal operator                                                                  |
| Access condition | Authenticated ADMIN session; backend/database are needed for successful submission |

## Component hierarchy

```mermaid
flowchart TD
    CreateUserView --> CreateUserForm
    CreateUserForm --> UserValidation
    CreateUserForm --> UserService
    UserService --> ApiClient
    ApiClient --> BackendAPI
```

## Component responsibilities

| Component                     | Responsibility                                                                              | Inputs                                    | Outputs                                     |
| ----------------------------- | ------------------------------------------------------------------------------------------- | ----------------------------------------- | ------------------------------------------- |
| `CreateUserView`              | Page heading, explanatory text, and screen composition                                      | Route                                     | Renders `CreateUserForm`                    |
| `CreateUserForm`              | Profile/account fields, role choice, validation, loading, errors, success, reset, and focus | ADMIN-entered values                      | Typed service call and accessible UI states |
| `validateCreateUser`          | Trim/normalize profile fields and validate password/role                                    | Name, email, password, confirmation, role | Normalized request plus field errors        |
| `createUser`                  | Typed create-user operation                                                                 | `CreateUserRequest`                       | `Promise<UserResponse>` or propagated error |
| `apiClient`                   | Shared Axios base URL, JSON header, and timeout                                             | Public Vite environment                   | HTTP transport                              |
| `classifyApiFailure`          | Narrow Axios errors to typed transport categories without UI behavior                       | Unknown thrown error                      | Network or HTTP failure descriptor          |
| `CreateUserView` router entry | Resolve `/users/new`                                                                        | URL                                       | Route component                             |

## Form fields

| Field            | Type     | Required | Normalization      | Validation                                                                   | Error message                                                         |
| ---------------- | -------- | -------: | ------------------ | ---------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| Name             | Text     |      Yes | Trim whitespace    | 1–100 characters after trim                                                  | Required or maximum-length message; backend field error when returned |
| Email            | Email    |      Yes | Trim and lowercase | Non-empty and email-format check                                             | Required, invalid-format, or duplicate-email message                  |
| Password         | Password |      Yes | None; do not trim  | 8–72 characters; UTF-8 encoded length must not exceed BCrypt's 72-byte limit | Required, minimum/maximum length, or byte-limit message               |
| Confirm password | Password |      Yes | None               | Must equal the password exactly                                              | Passwords do not match                                                |
| Role             | Select   |      Yes | None               | `USER` or `ADMIN`; defaults to `USER`                                        | Choose a supported role                                               |

## UI states

| State         | Behavior                                                                                                            |
| ------------- | ------------------------------------------------------------------------------------------------------------------- |
| Initial       | ADMIN sees empty values and `USER` selected; no errors/result/request                                               |
| Editing       | Values are retained; editing a field clears that field's prior error                                                |
| Invalid       | Field errors are associated with controls; focus moves to first invalid field; no service call                      |
| Submitting    | Submit disabled, accessible status announced, duplicate handler calls ignored                                       |
| Success       | Polite success status and public UUID/name/email/status/role shown; profile values remain and password fields clear |
| Conflict      | Email-specific duplicate message; values remain and can be edited/resubmitted                                       |
| Server error  | Generic 5xx message only; values remain                                                                             |
| Network error | Connection message; values remain; explicit retry is available                                                      |
| Reset         | Values, all errors, and success result clear; no API call                                                           |

## API design and models

| Method | Path            | Success                                        | Error outcomes                                                                                     |
| ------ | --------------- | ---------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| POST   | `/api/v1/users` | HTTP 201, public `UserResponse` including role | 400 validation, 409 duplicate email, 401 anonymous, 403 non-ADMIN/CSRF, 500 generic internal error |

`CreateUserRequest` contains `name`, `email`, `password`, and `role`. `UserResponse` contains `id`, `name`, `email`, `status`, `role`, `createdAt`, and `updatedAt`; it never contains password/hash or internal database ID. The backend hashes password and persists profile/account within the same transaction. `ApiErrorResponse` retains its existing safe field-error contract.

## API integration

| UI operation | Service method        | Endpoint                                          | Success handling                                   | Error handling                                                                  |
| ------------ | --------------------- | ------------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------- |
| Create user  | `createUser(request)` | `POST /users` relative to the configured API base | Preserve values and display returned public fields | Map 400 fields; safe 409 email error; generic 5xx/network text; preserve values |

The component never imports or calls Axios directly. Service tests mock `apiClient`; component tests mock `createUser`; full-stack Playwright tests use the real API without mocks.

## Validation and error handling

Trim the name and require 1–100 characters. Trim/lowercase email and validate its format. Require password length 8–72 without trimming, enforce BCrypt's 72-byte UTF-8 input limit on both client and server, require exact password confirmation, and allow only the supported roles. On submit, clear stale result/errors and call service only if valid. Map backend field errors and use fixed safe conflict/server/network messages. Clear password inputs after completion; do not render raw JSON, exception data, or stack traces.

## Accessibility design

Use semantic `<main>`, `<section>`, `<form>`, `<label>`, `<input>`, `<button>`, and definition-list result markup. Labels are visible and associated with input IDs. `aria-describedby` links field errors; `aria-invalid` reflects errors. Failed validation focuses the first invalid input. Loading and success use polite status regions; general failures use an alert region. Keyboard submission and focus indicators are supported. These checks are not a complete WCAG audit.

## Responsive behavior

Use a centered single-column form card with a fluid width and comfortable spacing. At narrow widths, actions stack and result details become a single column. No UI framework or required animation is used.

## Security and CORS

Vue text interpolation is used for backend values; no `v-html`, raw response display, or sensitive logging. Password is BCrypt-hashed and never logged/returned. Only an authenticated ADMIN can reach the form or API; backend enforcement is authoritative. Credentialed CORS and CSRF follow FTR-002's explicit-origin policy.

## Backend files to create or modify

| File                                                                                     | Change                                                                                         |
| ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `project/backend/`                                                                       | Move all existing backend files, source, tests, wrapper, and resources without package changes |
| `project/backend/src/main/java/com/example/featuredemo/config/WebCorsConfiguration.java` | Add explicit property-driven CORS rules                                                        |
| `project/backend/src/main/resources/application.yml`                                     | Add empty-by-default `CORS_ALLOWED_ORIGINS` property                                           |

## Frontend files to create

| File                                                                             | Purpose                                                               |
| -------------------------------------------------------------------------------- | --------------------------------------------------------------------- |
| `project/frontend/package.json`, `package-lock.json`                             | Pinned Vue/TypeScript toolchain and reproducible npm install          |
| `project/frontend/src/main.ts`, `App.vue`, `router/index.ts`                     | Vue bootstrap and `/users/new` route                                  |
| `project/frontend/src/views/users/CreateUserView.vue`                            | Screen composition                                                    |
| `project/frontend/src/components/users/CreateUserForm.vue`                       | Accessible form and request states                                    |
| `project/frontend/src/services/api-client.ts`, `user-service.ts`, `api-error.ts` | Shared HTTP boundary, typed operation, and transport error categories |
| `project/frontend/src/models/user.ts`, `api-error.ts`                            | Contract types matching backend DTOs                                  |
| `project/frontend/src/validation/user-validation.ts`                             | Normalization and client-side validation                              |
| `project/frontend/src/styles/main.css`                                           | Responsive, accessible base styles                                    |
| `project/frontend/tests/unit/`                                                   | Validation, service, and component tests                              |
| `project/frontend/e2e/create-user.spec.ts`                                       | Real-browser full-stack success flow                                  |
| Frontend Vite/Vitest/Playwright/TypeScript/ESLint/Prettier configuration         | Build and test tooling                                                |

## Frontend files to modify

No pre-existing frontend files existed. The frontend package and source files are newly added; update these files only if an implementation change becomes necessary.

## Frontend requirement mapping

| Requirement ID | Design section                                   | Decision                                                            |
| -------------- | ------------------------------------------------ | ------------------------------------------------------------------- |
| FR-007         | Screen specification, component responsibilities | Route view renders labeled Create User form                         |
| FR-008–FR-009  | Form fields, validation                          | Pure validator returns normalized request and field errors          |
| FR-010–FR-012  | API integration, UI states                       | Typed service, disabled loading state, public result                |
| FR-013–FR-016  | UI states, validation and error handling         | Map 400/409; generic 500/network behavior; preserve values          |
| FR-017         | UI states                                        | Reset clears all local form state without transport                 |
| A11Y-001       | Accessibility design                             | Semantic controls, linked errors, focus, live status, keyboard      |
| SEC-001        | Security and CORS                                | Safe text output, public-only config, no secret or stack disclosure |

## Sequence flow

```mermaid
sequenceDiagram
    actor Operator
    participant View as CreateUserView
    participant Form as CreateUserForm
    participant Service as UserService
    participant Client as ApiClient
    participant API as Spring UserController
    participant DB as PostgreSQL
    Operator->>View: Open /users/new
    View->>Form: Render form
    Operator->>Form: Enter and submit values
    Form->>Form: Normalize and validate
    Form->>Service: createUser(typed request)
    Service->>Client: POST /users
    Client->>API: POST /api/v1/users
    API->>DB: Validate and persist
    DB-->>API: User row
    API-->>Client: 201 UserResponse
    Client-->>Service: Typed response
    Service-->>Form: Created user
    Form-->>Operator: Announce and render result
```
