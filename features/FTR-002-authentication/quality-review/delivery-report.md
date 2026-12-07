# Delivery Report

| Metadata       | Value           |
| -------------- | --------------- |
| Document title | Delivery Report |
| Feature ID     | FTR-002         |
| Feature name   | Authentication  |
| Version        | 1.0             |
| Status         | BLOCKED         |
| Created date   | 2026-12-04      |
| Updated date   | 2026-12-04      |

## Delivery summary

FTR-002 adds database-backed email/password login, server-side HttpSession, CSRF, explicit logout, an authenticated Hello page, and ADMIN-only authorization. The initial ADMIN is provisioned idempotently from environment-supplied email and BCrypt hash; no default credential is stored in SQL. FTR-001 was explicitly extended to create a profile and auth account with an initial password and selected role. Delivery is BLOCKED because Gradle test compilation could not resolve Testcontainers and PostgreSQL integration/authenticated browser E2E were not executed.

## Delivered scope

- Separate `auth_accounts` model and additive SQL schema with normalized email and role/hash constraints.
- ADMIN bootstrap uses `BOOTSTRAP_ADMIN_EMAIL` and `BOOTSTRAP_ADMIN_PASSWORD_HASH`; an existing account is never overwritten.
- Login, current-user, CSRF-token, and logout endpoints with BCrypt, session ID rotation, HttpOnly cookie, CSRF protection, safe errors, and explicit credentialed CORS.
- Vue login page, authenticated Hello shell, logout action, session restoration, role-aware route guard, and ADMIN-only Create User navigation.
- FTR-001 Create User now accepts password/confirmation and selected role, returns role only, and atomically persists profile/account.
- Frontend verification: 40/40 Vitest tests, type-check, lint, formatting, and production build passed.

## Changed files

See the FTR-002 traceability matrix and task list for backend/frontend source, tests, and feature records. FTR-001 documents were changed only to record its approved account-provisioning contract.

## Database changes

Added `auth_accounts` through additive, idempotent `schema.sql` DDL; Hibernate remains `validate`. No database was altered during implementation. Testcontainers integration was blocked before execution because dependencies could not be resolved and Docker was not run.

## API changes

Added `GET /api/v1/auth/csrf`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`, and `POST /api/v1/auth/logout`. `POST /api/v1/users` requires ADMIN; FTR-001 defines its updated name/email/password/role request and public role-bearing response without password/hash.

## Test results

See [test-report.md](../testing/test-report.md) and [evidence/verification-summary-20261204.txt](../evidence/verification-summary-20261204.txt). Backend production `compileJava` passed. Gradle test compilation is BLOCKED by missing Testcontainers artifacts from Maven Central. PostgreSQL integration and real-backend Playwright E2E are NOT EXECUTED. Manual security review, dependency audit, and final no-secret scan are NOT EXECUTED.

## Traceability result

`traceability.md` maps authentication/session/authorization requirements to design, tasks, source, and test IDs. Focused frontend auth and route-guard tests passed; backend and E2E limitations are recorded. Run `bash scripts/verify-traceability.sh FTR-002-authentication` for the final matrix check.

## Quality-gate results

| Gate ID                               | Status       | Evidence                                                                                              |
| ------------------------------------- | ------------ | ----------------------------------------------------------------------------------------------------- |
| QG-001 Required document gate         | PASS         | `bash scripts/verify-documents.sh FTR-002-authentication`, exit 0                                     |
| QG-002 Requirement quality gate       | PASS         | Approved login, role, bootstrap, and error acceptance criteria are documented                         |
| QG-003 Design consistency gate        | PASS         | Session/CSRF/auth boundary and FTR-001 account-provisioning boundary are documented                   |
| QG-004 Backend build gate             | BLOCKED      | Production `compileJava` passes; full Gradle build cannot resolve Testcontainers for test compilation |
| QG-005 Backend unit/API test gate     | BLOCKED      | Test compilation blocked before tests execute by Maven Central dependency resolution                  |
| QG-006 Backend integration-test gate  | BLOCKED      | PostgreSQL Testcontainers not executed; dependencies unavailable and Docker not run                   |
| QG-007 Frontend install gate          | NOT EXECUTED | `npm ci` not rerun for this feature; no frontend dependencies changed                                 |
| QG-008 Frontend type-check gate       | PASS         | `npm run type-check`, exit 0                                                                          |
| QG-009 Frontend lint gate             | PASS         | `npm run lint`, exit 0                                                                                |
| QG-010 Frontend unit-test gate        | PASS         | `npx vitest run --config vitest.config.ts --reporter=dot`, 40 tests passed                            |
| QG-011 Frontend production-build gate | PASS         | `npm run build`, exit 0                                                                               |
| QG-012 Full-stack E2E gate            | BLOCKED      | Authenticated real browser/backend/PostgreSQL flow not executed                                       |
| QG-013 Traceability gate              | PASS         | `bash scripts/verify-traceability.sh FTR-002-authentication`, exit 0                                  |
| QG-014 Security gate                  | NOT EXECUTED | Manual security review and `npm audit` not rerun for this feature                                     |
| QG-015 No-secret gate                 | NOT EXECUTED | Final changed-file/evidence scan pending                                                              |
| QG-016 Delivery gate                  | BLOCKED      | Mandatory backend, PostgreSQL, E2E, and security gates remain incomplete                              |
| QG-017 Frontend format gate           | PASS         | `npm run format:check`, exit 0                                                                        |

## Known limitations

- Restore Maven Central access and rerun Gradle test/build gates.
- Run PostgreSQL Testcontainers tests in an approved Docker-compatible environment.
- Supply E2E admin credentials, run the real backend/database, and execute Playwright flows.
- Complete security, dependency-audit, and no-secret review gates.

## Rollback considerations

No database was changed. The schema addition is additive; do not remove or roll back the auth table without a separately reviewed data plan.

## Final status

BLOCKED. Frontend behavior and local quality checks pass, but required backend tests, PostgreSQL integration, real-browser E2E, and manual security gates remain incomplete.
