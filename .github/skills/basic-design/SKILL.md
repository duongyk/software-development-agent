---
name: basic-design
description: Translate approved requirements into a consistent backend, database, and frontend design with verifiable contracts. Use when requirement analysis is complete and before implementation planning or coding.
---

# Basic Design

## Expected input

- An approved requirement definition, active feature records, and current traceability.
- Existing source/API contracts, applicable knowledge, and `templates/basic-design/basic-design.template.md`.

## Procedure

1. Read `../../agent-config/project-context.yaml`, then `../../agent-config/tool-policy.md` and `../../agent-config/quality-gates.yaml` before creating project-specific design output.
2. Read the approved requirements, traceability, architecture, API, database, error-handling, logging, security, package, and frontend knowledge, plus the active design template.
3. Confirm request/response/error contracts from current source; do not guess field names, status codes, or error behavior.
4. Specify API method/path, request/response, status/error outcomes, validation, persistence constraints, transaction boundaries, schema compatibility, and safe logging.
5. Specify frontend route, screen, component responsibilities, state, validation, typed service/API-client boundary, loading/success/error states, accessibility, responsive behavior, and CORS/proxy decisions.
6. Identify files to create/modify, map every requirement to a design section, and record approvals needed for breaking changes or new dependencies.
7. Update traceability only with design references that are present. Stop if requirements or contracts conflict.
8. Treat `basic-design/feedback.md` and `basic-design/addition.md`, when present, as additional inputs. Integrate supported changes without duplicating or weakening requirements, and retain both source files.

## Expected output

- A basic design completed from the referenced template.
- Requirement-to-design mappings and any impact/approval notes.
- Updated traceability references for design sections that exist.

## Completion criteria

- Every requirement has an implementation and verification path.
- Backend and frontend contracts agree with actual source.
- Layer responsibilities, success/failure behavior, accessibility, security, and database compatibility are explicit.
- Unsupported assumptions and approval-required changes are surfaced before implementation.
- Applicable quality gates are evaluated using `../../agent-config/quality-gates.yaml`.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before artifact access or edits. Use the common skill to resolve the feature, inspect fingerprints and prerequisites, detect execution mode, and record state only after validation. Read all existing design sections, task list, feedback/addition inputs, and source contracts before editing; preserve valid/manual content and change only affected sections. Write the design to `basic-design/basic-design.md`. Do not duplicate database design outside the existing `## Database and transaction design` section unless an approved repository convention changes. A material design output change invalidates downstream work according to `.github/agent-config/state-schema.yaml`. `--review-only` and `--dry-run` must not modify feature artifacts or state.
