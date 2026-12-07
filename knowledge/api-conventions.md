# API Conventions

- Use JSON and versioned routes rooted at `/api/v1`.
- Return the HTTP status that corresponds to the outcome. Successful creation returns `201 Created`; invalid input returns `400 Bad Request`; a duplicate email returns `409 Conflict`; an unexpected failure returns `500 Internal Server Error`.
- Return a stable error object containing `timestamp`, `status`, `code`, `message`, and `path`; include `fieldErrors` when field validation fails.
- Do not return stack traces, internal class names, SQL, internal database IDs, or secrets.
- Validate all request input. Do not bind API input directly to a persistence entity.
- Return the public UUID, not an internal database key.
- Use consistent response field naming and document API changes in the feature design and delivery report.
- Configure browser access through explicit backend CORS origins. Do not rely on Vite's development server proxy in production.
- The frontend must use one shared Axios client and typed feature services; keep endpoint paths out of Vue components.
- Authentication uses `GET /api/v1/auth/csrf`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`, and CSRF-protected `POST /api/v1/auth/logout`; the session cookie is HttpOnly.
- `POST /api/v1/users` requires an authenticated `ADMIN` role. Its create-account request contains `name`, `email`, `password`, and `role`; success returns public profile fields and role but never a password/hash.

## Create-user example

`POST /api/v1/users` accepts `name`, `email`, `password`, and `role` from an authenticated ADMIN. Name is trimmed to 1–100 characters; email is normalized lowercase; password is 8–72 characters, never trimmed, and BCrypt-compatible; role is `ADMIN` or `USER` and defaults to `USER` in the UI. On success it returns `201 Created` with a user UUID, trimmed name, lowercase email, `ACTIVE` status, role, and timestamps. It never returns the internal ID, password, or password hash.
