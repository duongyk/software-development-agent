# Full-Stack Feature Development Workflow

Follow the phases in order. A phase is complete only after its validation rules pass. Keep feature documents, frontend, backend, tests, and reports consistent.

## Phase 0: Initialization

Inspect the repository state and applicable instructions. Read `AGENTS.md`, agent context, policy, workflow, quality gates, all backend and frontend knowledge, the active feature, existing feature documents, relevant source/tests, and required templates. Confirm the scope and preserve existing work. Stop for conflicting instructions, missing requirements, restricted unapproved actions, or a proposed change outside the repository.

## Phase 1: Requirement analysis

Identify actors, preconditions, trigger, main/alternative/exception flows, backend and frontend behavior, UI, validation, API integration, error display, accessibility, security, and non-functional requirements. Continue the existing `FR-###`, `NFR-###`, and `BR-###` scheme; use distinct `A11Y-###` or `SEC-###` identifiers only where they improve traceability. Requirements and acceptance criteria must be atomic, observable, testable, and covered by test cases. Record assumptions, dependencies, constraints, and open questions.

## Phase 2: Basic design

Design backend API, database, validation, error contract, and transaction behavior. Design frontend route, screen, component hierarchy and responsibilities, form state, validation, API service/client boundary, loading/success/error states, accessibility, responsive behavior, CORS or proxy choice, and files to create/modify. Map every requirement to a design section. Confirm backend request/response types against actual source before writing frontend models.

## Phase 3: Task and test planning

Create ordered, dependency-aware tasks across BACKEND, FRONTEND, TEST, E2E, DOCUMENT, and QUALITY layers. Include relocation, frontend setup, models, API client, service, validation, router, view, form, styling, unit/component/E2E tests, documentation, traceability, and quality gates. Define test cases and expected outcomes before implementation. Do not mark work DONE until completed.

## Phase 4: Implementation

Recommended order:

1. Confirm the existing backend API and error contract.
2. Move the complete backend to `project/backend/` without losing source, tests, wrapper, or resources.
3. Verify backend build from its new directory before unrelated backend behavior changes.
4. Add only required backend integration changes, such as configurable local CORS.
5. Initialize `project/frontend/` and commit a generated npm lockfile.
6. Add typed models, shared Axios client, and feature service.
7. Add route, view, form component, validation, accessible states, and styling.
8. Add focused frontend validation, service, and component tests.
9. Add a real-backend Playwright success flow; do not mock the backend for full-stack E2E.
10. Update feature records, knowledge, templates, scripts, and traceability.

Keep backend changes in `project/backend/` and frontend changes in `project/frontend/`. Do not change the public API or existing database behavior to compensate for a frontend mismatch.

## Phase 5: Testing

Run backend build, unit/API tests, and PostgreSQL integration tests; frontend `npm ci`, type-check, lint, formatting check, unit/component tests, and production build; then full-stack E2E when browser, backend, and PostgreSQL are available. Record exact commands, working directories, date, exit codes, test counts, skipped cases, and environmental limits. A skipped or unavailable test is not a pass.

## Phase 6: Review

Review contract consistency, dependency direction, TypeScript safety, validation, error mapping, loading and duplicate-submit behavior, value preservation, accessibility and focus, frontend/backend security, CORS, responsive design, test boundaries, traceability, and evidence. Resolve safe in-scope findings and rerun affected checks. Escalate unresolved security, compatibility, or approval-required findings.

## Phase 7: Delivery

Evaluate every quality gate using actual evidence. Update task results, test report, traceability, and delivery report. List changed areas, commands and outcomes, limits, and open issues. `COMPLETED` is allowed only if every mandatory gate passes. Any failed gate results in `BLOCKED`; a mandatory gate that is blocked or not executed prevents completion.
