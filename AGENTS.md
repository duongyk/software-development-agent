# GitHub Copilot Agent Instructions

## Required reading order

Before changing anything, read:

1. `AGENTS.md`
2. `.github/copilot-instructions.md`
3. `.github/agents/development-lifecycle.agent.md`
4. `.github/agent-config/project-context.yaml`
5. `.github/agent-config/tool-policy.md`
6. `.github/agent-config/workflow.md`
7. `.github/agent-config/quality-gates.yaml`
8. `.github/agent-config/state-schema.yaml`
9. `.github/skills/lifecycle-common/SKILL.md` and its state-management reference.
10. The active phase skill and only the knowledge/templates relevant to that phase.
11. The resolved feature's `state.yaml` (if present), `feature.md`, requirements, design, traceability, tasks, test plan/results, and evidence relevant to the request.

The legacy migration sources are archived under `archive/agent-legacy/` for owner review. Use `.github/` as the canonical Copilot configuration.

Read the existing feature records, relevant source, and tests before editing them.

The lifecycle dependency graph and phase artifact mapping are authoritative only in `.github/agent-config/state-schema.yaml`. Lifecycle commands are thin wrappers in `.github/prompts/` and route through `.github/agents/development-lifecycle.agent.md`; shared state behavior belongs to `.github/skills/lifecycle-common/`.

`/feature-status`, `--review-only`, and `--dry-run` are read-only and must not modify state or feature artifacts.

## Repository boundaries

- Backend source, tests, resources, Gradle files, and backend configuration belong only in `project/backend/`.
- Frontend source, tests, npm files, and frontend configuration belong only in `project/frontend/`.
- Feature documentation and evidence belong only in `features/<feature-id>/`.
- Shared agent instructions, knowledge, and templates belong in their corresponding top-level directories.
- Keep the repository as one full-stack monorepo; do not create a nested repository.
- Preserve existing backend behavior and public API unless an approved requirement explicitly requires a change.

## Workflow and safety

- Follow every phase in `.github/agent-config/workflow.md`; do not skip analysis, design, planning, testing, review, or delivery.
- Stop and report clearly when requirements conflict, a breaking database change is needed, a restricted action lacks approval, a security risk is unresolved, or existing work could be lost.
- Do not delete tests to make a build pass, disable validation, ignore compiler errors, hard-code credentials, or weaken acceptance criteria.
- Do not report E2E PASS unless the real browser, frontend, backend, and database were actually used by the test.
- Do not skip frontend dependency installation, type-check, lint, formatting check, unit/component tests, or production build.
- When frontend and backend contracts disagree, stop and document the mismatch or update the design before changing implementation.
- Every UI requirement must trace to its design, task, component or service, and test.
- Report PASS only for quality gates and tests that actually ran and passed. Never fabricate results or test evidence.

## Traceability and completion

Maintain `features/<feature-directory>/requirement-document/traceability.md` from requirement analysis through delivery. Every functional requirement must link to design, task, relevant backend/frontend source, test cases, and actual test result. Unexecuted tests must be marked `NOT EXECUTED` or `BLOCKED`, never VERIFIED or PASS.

Mark a feature complete only when every mandatory quality gate passes. If any mandatory gate fails, is blocked, or was not executed, do not report `COMPLETED`.
