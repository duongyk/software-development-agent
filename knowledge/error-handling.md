# Error Handling

Use a global `@RestControllerAdvice` to translate expected failures into the standard API error shape. Include the request path and an ISO-8601 timestamp. Validation errors return `400` with field-level messages; malformed JSON also returns `400`. A duplicate normalized email returns `409` with a stable conflict code. Unexpected exceptions return `500` with a generic client-safe message.

Do not expose exception messages from persistence, stack traces, SQL, or Java class names to clients. Log unexpected failures server-side with the exception and request context, excluding sensitive data. Handle only exceptions whose meaning is known; unexpected exceptions must not be silently swallowed.
