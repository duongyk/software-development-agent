# Testing Prompt

## Objective

Verify the feature against its acceptance criteria with real automated execution and truthful evidence.

## Inputs to read

Read the test plan, traceability, testing strategy, relevant source and tests, quality gates, and `templates/test-report.template.md`.

## Instructions

1. Map each planned test case to its requirement and automation target.
2. Execute backend Gradle and frontend npm gates from their respective directories. Record command, working directory, date, exit code, and actual test counts.
3. Cover valid input, normalization, missing/blank/boundary values, duplicates, persistence, frontend field mapping, loading, reset, accessibility, and safe errors as applicable.
4. Run PostgreSQL integration tests and real-backend Playwright tests when Docker, backend, and browser are available. If unavailable, record the exact limitation and mark the gate BLOCKED or NOT EXECUTED; do not infer a pass.
5. Save only sanitized command output under the active feature's `evidence/` folder.
6. Update test results in the report and traceability from execution evidence, not expectation.

## Output checks

- Every acceptance criterion is covered.
- Frontend service tests do not contact a real external API; full-stack Playwright tests do not mock the backend.
- Failed, skipped, blocked, and passed tests are distinct.
- No secret, full environment dump, or fabricated evidence is retained.
