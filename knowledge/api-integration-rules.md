# API Integration Rules

- Configure one shared Axios instance in `src/services/api-client.ts`.
- Read the public API base URL from `import.meta.env.VITE_API_BASE_URL`; document the local fallback and do not hard-code URLs in Vue components.
- Set a finite request timeout and JSON content type centrally.
- Define TypeScript interfaces for every request, success response, and error response used by the UI. Match the backend contract rather than guessing field names.
- Keep endpoint ownership in the service layer. Components call typed service methods; do not repeat paths or call Axios directly in a component.
- Propagate service errors instead of swallowing them. A typed API-error helper may identify HTTP/network categories; UI code handles known 400, 409, 5xx, network, and timeout categories with safe messages.
- Map known `fieldErrors` to field-level messages and send unknown-field validation to a general error region.
- Preserve user input after request failures and allow explicit retry; never retry automatically.
- Never display raw JSON or exception detail as a notification.
- Configure backend CORS with explicit origins, methods, and headers. Do not combine wildcard origins with credentials. Keep development origins out of production defaults.
