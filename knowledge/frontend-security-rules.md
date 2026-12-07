# Frontend Security Rules

- Render backend-provided values through normal Vue text interpolation. Never use `v-html` for API data or user input.
- Keep secrets, passwords, database credentials, and private tokens out of frontend source, `.env` files, build output, and browser-visible variables.
- Only use `VITE_` variables for values explicitly safe to expose to browsers, such as a public API base URL.
- Do not store secrets, passwords, session identifiers, or CSRF tokens in localStorage or sessionStorage. Authentication uses an HttpOnly server-session cookie; keep the CSRF token in memory only.
- Send cookies only through the shared Axios client with credentials enabled. Use session-backed CSRF tokens for every state-changing request.
- Clear password fields after login/account-creation attempts and never place passwords or hashes in Pinia state, logs, URLs, or browser-visible configuration.
- Do not log request bodies, tokens, passwords, or sensitive personal data.
- Map known API statuses to safe messages. Do not display raw error objects, stack traces, exception classes, SQL, database details, or raw response JSON.
- Treat client validation as a usability aid only; the backend remains authoritative and must validate every request.
- Do not disable TLS or certificate validation for production.
- Review dependency changes and lockfile diffs; use the approved package manager and pinned versions.
- Do not expose persistence models, internal database identifiers, or implementation details in the UI.
