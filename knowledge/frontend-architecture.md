# Frontend Architecture

## Overview

The Vue 3 application is an independently installable and buildable client in `project/frontend/`. It uses TypeScript, Vite, Vue Router, Axios, Pinia for authenticated identity, Vitest, Vue Test Utils, and Playwright. Create User form values remain component-local; the auth store owns session identity/loading state.

## Dependency direction

```text
LoginView → AuthStore → AuthService → ApiClient → Backend API
CreateUserView → CreateUserForm → UserService → ApiClient → Backend API
                       ↓
                  Validation
```

Dependencies flow toward services and models. A view composes screen structure; it does not own HTTP configuration. Components own local interaction state and call services. Services implement typed use-case operations. The API client owns shared Axios configuration. Models describe the public request, response, and error contracts. Validation modules contain reusable client-side UX rules.

## Folder responsibilities

| Folder               | Responsibility                                                  |
| -------------------- | --------------------------------------------------------------- |
| `src/views/`         | Route-level page layout and screen composition                  |
| `src/components/`    | Reusable UI controls and interaction behavior                   |
| `src/services/`      | Typed use-case operations and shared HTTP client                |
| `src/models/`        | API request, response, and error types                          |
| `src/validation/`    | Pure input normalization and validation functions               |
| `src/router/`        | Route definitions and navigation                                |
| `src/styles/`        | Global visual and responsive rules                              |
| `tests/unit/`        | Validation, service, and component behavior tests               |
| `tests/integration/` | UI integration tests with an explicitly controlled API boundary |
| `e2e/`               | Browser tests against a running frontend and real backend       |

## State management

Use component-local Vue refs for form values and results. The Pinia auth store owns only session identity, role, and restoration/loading state; passwords stay in component state and are cleared after attempts.

## API integration boundary

Components must not call Axios directly. `user-service.ts` owns endpoint-specific operations and uses the shared `api-client.ts`. `api-error.ts` narrows transport failures to typed network/HTTP categories without adding UI behavior. The base URL is read from `VITE_API_BASE_URL`, with a documented localhost development fallback. Backend JPA entities are never copied into frontend models.

## Authentication and authorization

The browser sends the HttpOnly server-session cookie using `withCredentials`. The auth service obtains a CSRF token and the shared client adds it to unsafe requests. The auth store restores only email/role from the current-session endpoint. Router guards protect authenticated and ADMIN-only routes; backend authorization remains authoritative.

## Error handling

The user service propagates transport errors. The API-error helper identifies transport categories without swallowing failures. The component translates known HTTP status and `fieldErrors` into safe user-facing messages. Field errors are associated with their inputs; unmapped validation errors use the general error region. Network and server errors use generic text. Raw response JSON, exception details, and stack traces are never rendered.

## Test boundaries

- Validation tests exercise pure normalization and rules without DOM or network.
- Service tests mock the shared Axios client and assert endpoint, request, response, and rejection behavior.
- Component tests mock the service and exercise user-observable behavior, accessible attributes, focus, loading, success, and error states.
- Full-stack Playwright tests do not mock the backend. The backend and PostgreSQL must be running; Playwright starts only the Vite frontend.
