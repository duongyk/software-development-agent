---
name: vue-frontend
description: Implement accessible, typed Vue user flows that integrate through the repository's service and shared API-client boundaries. Use when implementing approved frontend work after requirements and design are complete.
---

# Vue Frontend

## Expected input

- Approved requirements, design, task list, backend contract, and relevant frontend source/tests.
- [Frontend coding conventions](references/coding-conventions.md) and [frontend architecture](references/frontend-architecture.md).

## Procedure

1. Read `../../agent-config/project-context.yaml`, `../../agent-config/tool-policy.md`, and `../../agent-config/quality-gates.yaml` before project-specific work.
2. Confirm design and backend request/response/error types against actual backend source. Stop if contracts disagree.
3. Keep changes in `project/frontend/`; use existing pinned dependencies and lockfile. Do not add a store for local state or add dependencies without required approval.
4. Follow View → Component → Service → shared API client. Use typed models, strict TypeScript, Composition API, and the repository's existing conventions.
5. Implement semantic, keyboard-operable UI with visible labels, linked field errors, focus behavior, loading/success/error states, responsive layout, and value preservation as specified by design.
6. Keep backend validation authoritative. Render server data as text; never expose raw JSON, exception details, internal IDs, or secrets. Do not put secrets in `VITE_` variables.
7. Add focused validation, service, and component tests. Mock the service in component tests and shared API client in service tests; do not mock the backend in full-stack Playwright tests.
8. Update tasks and traceability to match actual components/services and test results.
9. Treat `frontend-implementation/feedback.md` and `frontend-implementation/addition.md`, when present, as additional inputs. Implement only changes supported by the approved requirements/design, update traceability from actual work, and retain both source files.

## Expected output

- Frontend source and tests that implement the approved design and actual backend contract.
- Updated implementation tasks and traceability.
- Exact npm commands, working directory, outcomes, and any blocked environment gates.

## Completion criteria

- Type-check, lint, formatting, unit/component, and production-build gates in `../../agent-config/quality-gates.yaml` pass or are accurately reported.
- Accessibility and safe error/display behavior are covered by implementation and tests.
- Full-stack E2E is reported as passed only after a real browser, frontend, backend, and PostgreSQL were used.
- No unapproved dependency, API, or security change was made.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before implementation. Verify requirement, design, and backend prerequisites; read `basic-design/task-list.md` and phase feedback/addition inputs; confirm request/response types against current backend source. Read and preserve existing components/services/tests, update only affected behavior, and keep dependencies inside the approved stack. Start/update state only after preconditions are verified; record actual checks. Frontend changes invalidate testing and quality review according to `.github/agent-config/state-schema.yaml`, not database design. Preserve feedback/addition files. `--review-only` and `--dry-run` must not modify functional artifacts, source, tests, or state.
