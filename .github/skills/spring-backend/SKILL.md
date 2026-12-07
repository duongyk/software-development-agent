---
name: spring-backend
description: Implement or change backend behavior using this repository's Spring Boot, Java, persistence, API, and test conventions. Use when implementing approved backend tasks after requirements and design are complete.
---

# Spring Backend

## Expected input

- Approved requirements, design, ordered tasks, test plan, and relevant backend source/tests.
- [Coding conventions](references/coding-conventions.md) and [project structure](references/project-structure.md).

## Procedure

1. Read `../../agent-config/project-context.yaml`, `../../agent-config/tool-policy.md`, and `../../agent-config/quality-gates.yaml` before project-specific work.
2. Confirm requirement, design, and test planning are complete. Inspect the existing API/error contract and neighboring implementation before editing.
3. Keep changes in `project/backend/`. Use the existing Java/Spring versions and Gradle wrapper; do not infer that a newer version is wanted.
4. Keep HTTP binding in controllers, use-case rules/transactions in services, persistence in repositories, API models in DTOs, and centralized safe errors in exception advice. Do not expose entities or internal IDs.
5. Validate external input, normalize deliberately and locale-independently, and use database constraints where correctness must survive concurrent requests.
6. Preserve current PostgreSQL bootstrap and Hibernate validation behavior unless an approved design specifies a migration. Follow policy for dependencies, API/security changes, and breaking schema operations.
7. Add focused unit/API/integration tests for the changed behavior. Keep PostgreSQL integration tests on PostgreSQL/Testcontainers; do not weaken existing tests.
8. Update tasks and traceability only to reflect actual files and tests.
9. Treat `backend-implementation/feedback.md` and `backend-implementation/addition.md`, when present, as additional inputs. Resolve them only within the approved implementation scope, update traceability from actual work, and retain both source files.

## Expected output

- Focused backend source/resource changes and tests matching the approved design.
- Updated implementation task and traceability records.
- Exact Gradle commands, working directory, outcomes, test counts, and limitations.

## Completion criteria

- Backend contract and architecture remain consistent with requirements/design.
- No unsafe error detail, secret, entity, or internal database identifier is exposed.
- Relevant build/unit/API/integration gates in `../../agent-config/quality-gates.yaml` pass or are truthfully marked failed/blocked/not executed.
- No unapproved API, security, dependency, or breaking database change was made.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before implementation. Verify requirement, design, and database prerequisites; read `basic-design/task-list.md`, phase feedback/addition inputs, and inspect current source/tests before edits. Preserve existing behavior and unrelated work; update tasks/traceability from actual changes. Start state only after prerequisites pass and complete it only after recorded verification. Contract/source changes invalidate dependent phases through `.github/agent-config/state-schema.yaml`. Preserve feedback/addition files. `--review-only` and `--dry-run` must not modify functional artifacts, source, tests, or state.
