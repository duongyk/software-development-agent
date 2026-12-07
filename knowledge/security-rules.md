# Security Rules

- Validate every external input and reject invalid values before persistence.
- Never hard-code, print, commit, or expose passwords, tokens, or other secrets.
- Never log passwords, tokens, or sensitive request bodies.
- Return safe, stable error messages; do not expose stack traces, SQL, internal class names, or configuration.
- Control mass assignment by binding to dedicated request DTOs, not entities.
- Use Spring Data/JPA parameterized query mechanisms; do not concatenate untrusted input into SQL.
- Apply least privilege to database users and runtime permissions.
- Keep secrets out of tests, screenshots, test reports, and evidence.
- Treat duplicate checks as advisory and enforce uniqueness in the database to handle concurrent requests.
- Restrict browser access using explicit configurable CORS origins. Do not combine wildcard origins with credentials or enable local development origins by default in production.
- Authentication uses server-side sessions with HttpOnly, SameSite cookies; rotate session identifiers at login and invalidate sessions at logout.
- Require session-backed CSRF tokens for every unsafe browser request, including login, account creation, and logout.
- Enforce `ADMIN` authorization in the backend for account creation; frontend route/navigation guards are usability controls only.
- Store only BCrypt password hashes. Provision the initial ADMIN from environment-supplied email and BCrypt hash using insert-if-absent behavior; never seed a known password/hash in SQL.
- Frontend code must not contain secrets, render API data with `v-html`, or expose raw exception details.
- Stop and report any security risk that cannot be resolved safely within the approved scope.
