# Frontend Architecture

The Vue 3 application is an independently installable and buildable client in `project/frontend/`. It uses TypeScript, Vite, Vue Router, Axios, Vitest, Vue Test Utils, and Playwright. The current create-user screen is intentionally small and does not require shared application state.

## Dependency direction

```text
CreateUserView → CreateUserForm → UserService → ApiClient → Backend API
                       ↓
                  Validation
```

Views compose screens; components own interaction state; validation modules normalize and validate input; typed services call a shared Axios client. Do not create shared Pinia state unless more than one feature genuinely needs it.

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

## API and errors

Components must not call Axios directly. Feature services own endpoint operations and use the shared API client. Models match the public backend contract, never JPA entities. Propagate service errors; the UI maps known categories to safe messages and never renders raw response JSON, exception details, or stack traces. Use the documented public `VITE_API_BASE_URL` and local fallback.

## Test boundaries

- Validation tests exercise pure rules without DOM or network.
- Service tests mock the shared API client.
- Component tests mock the feature service and cover observable behavior, accessibility, focus, loading, success, and errors.
- Full-stack Playwright tests do not mock the backend. The backend and PostgreSQL must be running; Playwright starts only Vite.
