# Delivery Report

| Metadata       | Value           |
| -------------- | --------------- |
| Document title | Delivery Report |
| Feature ID     | FTR-001         |
| Feature name   | Create User     |
| Version        | 2.1             |
| Status         | BLOCKED         |
| Created date   | 2026-12-03      |
| Updated date   | 2026-12-04      |

## Delivery summary

FTR-001 now lets an authenticated ADMIN create an active user profile and a BCrypt-backed login account with a selected role. The API accepts name, email, password, and role; its response returns public profile fields and role but never password/hash or the internal database ID. FTR-002 owns authentication, sessions, logout, and authorization. Delivery remains BLOCKED because backend test compilation, PostgreSQL integration, and authenticated browser E2E lack successful execution evidence.

## Delivered scope

- ADMIN-only `/users/new` workflow with name/email, initial password/confirmation, and USER/ADMIN selector defaulting to USER.
- Backend validation, email normalization, BCrypt hashing, and transaction-scoped profile/account persistence.
- Safe UI/API errors, duplicate-submit protection, password clearing, reset, role result, and accessible form states.
- Frontend tests: 40 Vitest tests passed; type-check, lint, format check, and production build passed.
- Authentication/session behavior and role-based authorization are implemented under FTR-002.

Playwright flows are authored but not executed. PostgreSQL integration and backend tests are blocked before test compilation by unavailable Testcontainers artifacts.

## Changed areas

- Backend request/response DTOs, BCrypt password validator, profile/account service transaction, auth account repository integration, and tests.
- Frontend request model, password/role validation and form, login/session UI, role-aware routes, tests, and authenticated E2E specs.
- FTR-001/FTR-002 requirements, designs, test plans, traceability, task lists, reports, and sanitized evidence.

## Database changes

`schema.sql` adds the separate `auth_accounts` table with normalized email, BCrypt hash, role, and constraints. The change is additive and idempotent; Hibernate remains in validation mode. No database or user data was changed during this work. PostgreSQL integration was not executed.

## API changes

`POST /api/v1/users` is ADMIN-only and accepts `name`, `email`, `password`, and `role`; it creates the profile and auth account in one transaction. `UserResponse` adds role and does not expose password/hash or internal ID. Password validation is 8–72 Java characters and at most 72 UTF-8 bytes for BCrypt. FTR-002 adds CSRF-protected session login/current-user/logout endpoints.

## Test results

See [test-report.md](../testing/test-report.md), [evidence/verification-summary-20261204-auth.txt](../evidence/verification-summary-20261204-auth.txt), and [evidence/verification-summary-20261203.txt](../evidence/verification-summary-20261203.txt). Current frontend suite: 40/40 passed. Backend `compileJava` passed; Gradle test compilation is BLOCKED because Maven Central DNS failed and Testcontainers artifacts are not cached. PostgreSQL integration and real-backend E2E were not executed. Manual security review and dependency audit were not rerun for the expanded feature.

## Traceability result

`traceability.md` maps FR-001–FR-020 and cross-cutting requirements to design, tasks, source, tests, and results. The traceability checker passed after the account-provisioning rows were added; rerun it after the final documentation updates.

## Quality-gate results

| Gate ID                               | Status       | Evidence                                                                                                   |
| ------------------------------------- | ------------ | ---------------------------------------------------------------------------------------------------------- |
| QG-001 Required document gate         | PASS         | `bash scripts/verify-documents.sh FTR-001-create-user`, exit 0                                             |
| QG-002 Requirement quality gate       | PASS         | FTR-001 requirements include atomic profile/account behavior and test IDs                                  |
| QG-003 Design consistency gate        | PASS         | FTR-001/FTR-002 contracts and role/session boundary reviewed                                               |
| QG-004 Backend build gate             | BLOCKED      | `gradlew.bat --offline compileJava` passes; full build cannot compile tests due unavailable Testcontainers |
| QG-005 Backend unit/API test gate     | BLOCKED      | Focused Gradle test command cannot resolve Testcontainers from Maven Central                               |
| QG-006 Backend integration-test gate  | BLOCKED      | Docker/Testcontainers integration not executed                                                             |
| QG-007 Frontend install gate          | PASS         | Lockfile install was previously executed; dependency manifest unchanged                                    |
| QG-008 Frontend type-check gate       | PASS         | `npm run type-check`, exit 0                                                                               |
| QG-009 Frontend lint gate             | PASS         | `npm run lint`, exit 0                                                                                     |
| QG-010 Frontend unit-test gate        | PASS         | `npx vitest run --config vitest.config.ts --reporter=dot`, 40 tests passed                                 |
| QG-011 Frontend production-build gate | PASS         | `npm run build`, exit 0                                                                                    |
| QG-012 Full-stack E2E gate            | BLOCKED      | Authenticated real-backend/browser/database flow not executed                                              |
| QG-013 Traceability gate              | PASS         | `bash scripts/verify-traceability.sh FTR-001-create-user`, exit 0                                          |
| QG-014 Security gate                  | NOT EXECUTED | Manual review and dependency audit not rerun for password/account provisioning                             |
| QG-015 No-secret gate                 | NOT EXECUTED | Final changed-file/evidence scan pending                                                                   |
| QG-016 Delivery gate                  | BLOCKED      | Mandatory backend, integration, and E2E gates remain blocked                                               |
| QG-017 Frontend format gate           | PASS         | `npm run format:check`, exit 0 after final frontend formatting                                             |

## Known limitations

- Restore Maven Central DNS/access and run backend unit/API tests.
- Run PostgreSQL Testcontainers integration tests in an approved Docker-compatible environment.
- Provide E2E admin credentials, run the real backend/database, and execute authenticated Playwright flows.
- Re-run document/traceability, dependency audit, manual security, and no-secret gates after final doc updates.

## Rollback considerations

No database was changed. The schema addition is additive, but removing the auth table is not proposed. Do not perform destructive rollback without a separately reviewed database plan.

## Final status

BLOCKED. Frontend checks pass, but backend tests, PostgreSQL integration, authenticated full-stack E2E, and manual security/no-secret gates remain incomplete.
