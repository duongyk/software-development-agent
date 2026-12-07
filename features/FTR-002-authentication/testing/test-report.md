# Test Report

| Metadata       | Value          |
| -------------- | -------------- |
| Document title | Test Report    |
| Feature ID     | FTR-002        |
| Feature name   | Authentication |
| Version        | 1.0            |
| Status         | BLOCKED        |
| Created date   | 2026-12-04     |
| Updated date   | 2026-12-04     |

## Test environment

Windows PowerShell; Java 21.0.5; Node.js 24.14.0; npm 11.12.1. Frontend dependencies are installed. The PostgreSQL port was reachable, but the application/database credentials and schema were not validated; no application server or Docker container was started. Maven Central DNS failed resolving Testcontainers artifacts. No real-browser E2E was run.

## Commands executed

| Command                                                                                                                                                                                                                     | Working directory   | Execution date | Exit code | Result                                                                                    |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | -------------- | --------: | ----------------------------------------------------------------------------------------- |
| `npx vitest run --config vitest.config.ts tests/unit/validation/auth-validation.spec.ts tests/unit/components/LoginView.spec.ts tests/unit/components/AuthenticatedLayout.spec.ts tests/unit/services/auth-service.spec.ts` | `project/frontend/` | 2026-12-04     |         0 | PASS; 4 files, 12 tests                                                                   |
| `npx vitest run --config vitest.config.ts tests/unit/validation/auth-validation.spec.ts --reporter=verbose`                                                                                                                 | `project/frontend/` | 2026-12-04     |         0 | PASS; 1 file, 4 tests including the 72-byte BCrypt limit                                  |
| `npx vitest run --config vitest.config.ts tests/unit/router/auth-routing.spec.ts --reporter=verbose`                                                                                                                        | `project/frontend/` | 2026-12-04     |         0 | PASS; 1 file, 3 tests                                                                     |
| `npx vitest run --config vitest.config.ts tests/unit/components/CreateUserForm.spec.ts --reporter=verbose`                                                                                                                  | `project/frontend/` | 2026-12-04     |         0 | PASS; 1 file, 12 tests                                                                    |
| `npx vitest run --config vitest.config.ts --reporter=dot`                                                                                                                                                                   | `project/frontend/` | 2026-12-04     |         0 | PASS; 9 files, 40 tests                                                                   |
| `npm run type-check`                                                                                                                                                                                                        | `project/frontend/` | 2026-12-04     |         0 | PASS                                                                                      |
| `npm run lint`                                                                                                                                                                                                              | `project/frontend/` | 2026-12-04     |         0 | PASS; no warnings/errors                                                                  |
| `npm run format:check`                                                                                                                                                                                                      | `project/frontend/` | 2026-12-04     |         0 | PASS after formatting                                                                     |
| `npm run build`                                                                                                                                                                                                             | `project/frontend/` | 2026-12-04     |         0 | PASS; Vite production assets created                                                      |
| `gradlew.bat --offline compileJava`                                                                                                                                                                                         | `project/backend/`  | 2026-12-04     |         0 | PASS; backend production sources compile                                                  |
| `gradlew.bat test --tests '*AuthenticationServiceTest' --tests '*AuthBootstrapServiceTest' --tests '*WebCorsConfigurationTest' --tests '*UserServiceTest' --tests '*UserControllerTest'`                                    | `project/backend/`  | 2026-12-04     |         1 | BLOCKED before test compilation; Maven Central DNS failed resolving Testcontainers 1.21.3 |
| `gradlew.bat --offline test --tests '*AuthenticationServiceTest' --tests '*AuthBootstrapServiceTest' --tests '*WebCorsConfigurationTest' --tests '*UserServiceTest' --tests '*UserControllerTest'`                          | `project/backend/`  | 2026-12-04     |         1 | BLOCKED before test compilation; Testcontainers artifacts are not cached                  |
| `bash scripts/verify-documents.sh FTR-002-authentication`                                                                                                                                                                   | Repository root     | 2026-12-04     |         0 | PASS; required documents and evidence exist                                               |
| `bash scripts/verify-traceability.sh FTR-002-authentication`                                                                                                                                                                | Repository root     | 2026-12-04     |         0 | PASS after final traceability edits                                                       |

## Test summary

| Total planned cases | Passed | Failed | Skipped | Blocked | Not executed |
| ------------------: | -----: | -----: | ------: | ------: | -----------: |
|                  18 |      4 |      0 |       0 |       2 |           12 |

## Passed tests

Frontend TC-012, TC-013, TC-014, and TC-016 passed in focused Vitest runs. The complete frontend suite passed with 40 tests across 9 files. The focused service, login, layout, validation, and role-route suites also passed.

## Failed tests

No test assertion failed in the final focused/full frontend runs. An earlier frontend test run exposed fixture/setup defects; those were corrected and the affected suites passed on rerun. Backend tests did not reach test compilation, so they are blocked, not failed.

## Skipped tests

No tests were reported as skipped in the executed Vitest runs.

## Evidence

- `features/FTR-002-authentication/evidence/verification-summary-20261204.txt`

## Defects

- Backend test compilation is blocked by unavailable Testcontainers dependencies; source compilation passes.
- PostgreSQL integration and real-backend Playwright E2E have not been executed.
- Manual security review and dependency audit for this feature remain not executed.

## Final test status

BLOCKED. Frontend tests, type-check, lint, formatting, and production build pass; backend test compilation, PostgreSQL integration, real-browser E2E, manual security review, and dependency audit remain incomplete.
