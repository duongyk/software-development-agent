# Test Report

| Metadata     | Value       |
| ------------ | ----------- |
| Feature ID   | FTR-001     |
| Feature name | Create User |
| Version      | 2.1         |
| Status       | BLOCKED     |
| Created date | 2026-12-03  |
| Updated date | 2026-12-04  |

## Test environment

Windows PowerShell; Java 21.0.5; Node.js 24.14.0; npm 11.12.1. FTR-001 now creates a profile and auth account with an initial password and selected role. Frontend dependencies are installed. Backend production sources compile, but test compilation cannot resolve Testcontainers from Maven Central. Docker-backed integration and real-backend browser E2E were not executed. No credentials were recorded in test output or evidence.

## Commands executed

| Command                                                                                            | Working directory   | Date       | Exit code | Result                                                                                                                                   |
| -------------------------------------------------------------------------------------------------- | ------------------- | ---------- | --------: | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `npm ci --no-audit --no-fund`                                                                      | `project/frontend/` | 2026-12-03 |         0 | PASS; dependencies installed from package-lock                                                                                           |
| `npm run type-check`                                                                               | `project/frontend/` | 2026-12-03 |         0 | PASS; Vue and TypeScript checks                                                                                                          |
| `npm run lint`                                                                                     | `project/frontend/` | 2026-12-03 |         0 | PASS; no ESLint warnings/errors                                                                                                          |
| `npm run format:check`                                                                             | `project/frontend/` | 2026-12-03 |         0 | PASS; all matched files formatted                                                                                                        |
| `npm run test:unit`                                                                                | `project/frontend/` | 2026-12-03 |         0 | PASS; 4 test files, 22 tests                                                                                                             |
| `npm run test:unit:coverage`                                                                       | `project/frontend/` | 2026-12-03 |         0 | PASS; 4 files, 22 tests; 97.08% statements/lines, 89.53% branches, 100% functions                                                        |
| `npm run build`                                                                                    | `project/frontend/` | 2026-12-03 |         0 | PASS; Vite created production output in `dist/`                                                                                          |
| `npm audit --audit-level=moderate`                                                                 | `project/frontend/` | 2026-12-03 |         0 | PASS; zero reported vulnerabilities                                                                                                      |
| `npm run test:e2e -- --list`                                                                       | `project/frontend/` | 2026-12-03 |         0 | PASS for test discovery only; one test listed. No browser test ran.                                                                      |
| `npm run dev -- --host 127.0.0.1 --port 5173 --strictPort`; `curl.exe --noproxy "*"... /users/new` | `project/frontend/` | 2026-12-03 |         0 | PASS; local Vite route returned HTTP 200                                                                                                 |
| `.\gradlew.bat clean build`                                                                        | `project/backend/`  | 2026-12-03 |         1 | BLOCKED at test compilation: Maven Central DNS failed resolving Testcontainers artifacts. Main Java compilation and `bootJar` completed. |
| `.\gradlew.bat clean test`                                                                         | `project/backend/`  | 2026-12-03 |         1 | BLOCKED for the same unresolved Testcontainers dependencies; backend tests did not execute.                                              |
| `bash scripts/verify-documents.sh FTR-001-create-user`                                             | Repository root     | 2026-12-03 |         0 | PASS; required documents and evidence directory exist                                                                                    |
| `bash scripts/verify-traceability.sh FTR-001-create-user`                                          | Repository root     | 2026-12-03 |         0 | PASS; requirement rows map to design, task, source, test cases, and recorded results                                                     |
| `bash -n` on all repository shell scripts                                                          | Repository root     | 2026-12-03 |         0 | PASS; shell syntax checks                                                                                                                |

`features/FTR-001-create-user/evidence/verification-summary-20261203.txt` records the same gate outcomes. Historical baseline evidence is retained separately and is not counted as current post-relocation execution.

## Current account-provisioning verification (2026-12-04)

| Command                                                                                                                                                                                            | Working directory   | Execution date | Exit code | Result                                                                                    |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------- | -------------- | --------: | ----------------------------------------------------------------------------------------- |
| `npx vitest run --config vitest.config.ts --reporter=dot`                                                                                                                                          | `project/frontend/` | 2026-12-04     |         0 | PASS; 9 files, 40 tests                                                                   |
| `npx vitest run --config vitest.config.ts tests/unit/validation/user-validation.spec.ts --reporter=verbose`                                                                                        | `project/frontend/` | 2026-12-04     |         0 | PASS; 8 tests including password length, confirmation, no trimming, and BCrypt byte limit |
| `npm run type-check`                                                                                                                                                                               | `project/frontend/` | 2026-12-04     |         0 | PASS                                                                                      |
| `npm run lint`                                                                                                                                                                                     | `project/frontend/` | 2026-12-04     |         0 | PASS; no warnings/errors                                                                  |
| `npm run format:check`                                                                                                                                                                             | `project/frontend/` | 2026-12-04     |         0 | PASS after Prettier formatting                                                            |
| `npm run build`                                                                                                                                                                                    | `project/frontend/` | 2026-12-04     |         0 | PASS; production assets created                                                           |
| `gradlew.bat --offline compileJava`                                                                                                                                                                | `project/backend/`  | 2026-12-04     |         0 | PASS; backend production sources compile                                                  |
| `gradlew.bat test --tests '*AuthenticationServiceTest' --tests '*AuthBootstrapServiceTest' --tests '*WebCorsConfigurationTest' --tests '*UserServiceTest' --tests '*UserControllerTest'`           | `project/backend/`  | 2026-12-04     |         1 | BLOCKED before test compilation; Maven Central DNS failed resolving Testcontainers        |
| `gradlew.bat --offline test --tests '*AuthenticationServiceTest' --tests '*AuthBootstrapServiceTest' --tests '*WebCorsConfigurationTest' --tests '*UserServiceTest' --tests '*UserControllerTest'` | `project/backend/`  | 2026-12-04     |         1 | BLOCKED; Testcontainers artifacts are not cached                                          |

`evidence/verification-summary-20261204-auth.txt` contains the sanitized summary of these checks.

## Test summary

| Scope                                                            | Executed | Passed | Failed |                             Blocked / not executed |
| ---------------------------------------------------------------- | -------: | -----: | -----: | -------------------------------------------------: |
| Current frontend unit/component suite                            |       40 |     40 |      0 |                                                  0 |
| Current backend unit/API suite                                   |        0 |      0 |      0 |          Test compilation blocked before execution |
| Current PostgreSQL integration suite                             |        0 |      0 |      0 | Docker and Testcontainers dependencies unavailable |
| Current full-stack Playwright E2E                                |        0 |      0 |      0 |                   Backend and Chromium unavailable |
| Historical backend offline unit/API subset (prior to relocation) |       12 |     12 |      0 |      2 PostgreSQL integration methods were blocked |

The historical 12-test backend subset is reported for context only; it does not prove the current expanded backend contract, database integration, or frontend/backend interaction.

## Frontend coverage

The 97.08% statements/lines, 89.53% branches, and 100% functions coverage figures are from the historical 2026-12-03 run and were not recomputed for the expanded auth/account flow. Full-stack E2E remains unexecuted.

## Blocked verification

- Backend Gradle commands could not resolve `org.testcontainers:junit-jupiter:1.21.3` and `org.testcontainers:postgresql:1.21.3` because `repo.maven.apache.org` DNS resolution failed.
- Testcontainers artifacts are not cached and Maven Central DNS resolution failed, so backend tests cannot compile in this environment.
- Docker/Testcontainers integration, admin bootstrap against PostgreSQL, and real-backend E2E were not executed.
- No Playwright Chromium browser was installed. Browser installation was intentionally not attempted.

## Final test status

BLOCKED. Frontend unit/component suite (40 tests), type-check, lint, formatting, and production build pass; backend production compile passes. Backend test compilation is blocked by Testcontainers dependency resolution, PostgreSQL integration and mandatory authenticated full-stack E2E are not executed, and the dependency audit/manual security gate was not rerun for this expanded scope.
