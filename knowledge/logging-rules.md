# Logging Rules

- Use SLF4J through the framework logger.
- Do not use `System.out` or `System.err` for application logging.
- Never log secrets, passwords, tokens, or sensitive personal data.
- Log operation outcomes at an appropriate level; avoid noisy per-field or full-body request logs.
- Unexpected errors should include useful correlation/request context when available and retain server-side diagnostic detail.
- Client responses must remain sanitized even when server logs include a stack trace.
- Do not save raw environment dumps or credential-bearing logs as test evidence.
