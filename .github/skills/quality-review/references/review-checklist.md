# Quality Review Checklist

- Requirements and acceptance criteria are complete, testable, and unchanged by implementation.
- Design maps to actual classes, API behavior, persistence, error handling, and CORS.
- Frontend route, view, component, service, API client, and models follow the documented dependency direction.
- Frontend request and response types match the actual backend contract.
- Loading, duplicate-submit, error, success, reset, focus, and accessibility behavior are covered.
- Full-stack E2E uses a real browser and backend rather than a mocked API.
- Code follows layering and conventions; controllers do not access repositories directly.
- Validation, normalization, uniqueness, transactions, and database constraints agree.
- API errors are stable and do not expose stack traces or internal details.
- Logs and evidence contain no secrets or sensitive payloads.
- Tests cover criteria and their reported outcomes match actual execution.
- Traceability connects each functional requirement to design, task, source, test, and result.
- Documentation and delivery report describe the implementation accurately.

Report each finding with severity, affected file/section, impact, and evidence. Fix only in-scope findings that can be resolved safely; rerun affected checks. Escalate unresolved security, compatibility, or approval-required findings. Do not mark a gate PASS based on review assumptions alone.
