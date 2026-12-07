# Definition of Done

A feature is DONE only when all of the following are true:

- Requirements are complete, testable, and consistent with business rules.
- Basic design covers the requirements and relevant interfaces and data.
- Implementation is complete and follows the approved design.
- The backend Gradle build passes.
- Backend unit/API tests and required PostgreSQL integration tests have actually run and pass.
- Frontend `npm ci`, type-check, lint, unit/component tests, and production build pass.
- Mandatory full-stack Playwright E2E tests pass with a real browser, backend, and database.
- Traceability links requirements to design, tasks, source, tests, and actual results.
- No secret is present in source, reports, or evidence.
- Documentation reflects the delivered behavior.
- A delivery report records changed files, test results, limitations, gate evidence, and final status.
- Requirement, design, and traceability documents include frontend behavior and every UI requirement maps to a component and test.
- No secret is present in frontend source, `.env` files, reports, or evidence.
- No test result is fabricated; every mandatory quality gate has actual passing evidence.
- Every required quality gate passes.

If a required environment or gate is unavailable, report the feature as not fully complete; never substitute an assumption for evidence.
