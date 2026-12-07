# Repository Instructions

## Project conventions

- This repository is a single full-stack monorepo. Keep backend source, tests, resources, Gradle files, and backend configuration under `project/backend/`; keep frontend source, tests, npm files, and frontend configuration under `project/frontend/`.
- Keep feature records and sanitized evidence under `features/<feature-id>/`, shared product knowledge under `knowledge/`, reusable document formats under `templates/`, and Copilot configuration under `.github/`.
- Preserve existing backend behavior, public API contracts, database behavior, tests, and uncommitted user work unless an approved requirement explicitly requires a change.
- Follow the existing architecture: backend controllers delegate to services, services own use cases and transaction boundaries, repositories own persistence; frontend views/components call typed services through the shared API client.
- Treat backend validation as authoritative. Keep API errors stable and safe; never expose internal database identifiers, persistence entities, stack traces, SQL, or secrets.
- Keep PostgreSQL schema initialization and compatibility behavior explicit. `schema.sql` bootstraps new databases; it is not an upgrade strategy. Hibernate validates rather than creating or updating production schemas.
- Maintain feature traceability from each requirement through design, task, source, test, and actual test result. Unexecuted tests are `NOT EXECUTED` or `BLOCKED`, never `PASS`.
- Use English for project documents and source code, UTF-8 encoding, existing identifiers, and local naming conventions.

## Working safely

- Read `.github/agent-config/project-context.yaml`, `workflow.md`, `tool-policy.md`, and `quality-gates.yaml` before lifecycle work. Read the relevant knowledge, active feature documents, source, tests, and templates before changing them.
- Read `.github/agent-config/state-schema.yaml` and `.github/agents/development-lifecycle.agent.md`; use `.github/skills/lifecycle-common/` for per-feature state and fingerprint operations.
- Treat `.github/agent-config/state-schema.yaml` as the sole authoritative phase graph and artifact map. Do not copy a separate dependency graph into prompts or skills.
- Route slash commands from `.github/prompts/` through the Development Lifecycle agent. `/feature-status`, `--review-only`, and `--dry-run` must not modify state or artifacts.
- Use the `Development Lifecycle` agent for multi-phase feature work and load only the skills relevant to the requested phase.
- Follow `.github/agent-config/tool-policy.md` for restrictions and approval requirements. Do not run destructive database, Git, or filesystem operations, weaken checks, remove tests, or add credentials.
- Stop and report conflicts, material ambiguity, unresolved security concerns, or restricted actions that lack approval.
- Report only commands actually run and outcomes supported by their real output. Do not claim E2E success unless the real browser, frontend, backend, and database were used.
