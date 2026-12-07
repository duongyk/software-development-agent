---
name: database-design
description: Design PostgreSQL tables, constraints, indexes, and compatibility behavior for an approved feature without assuming destructive migrations. Use when designing feature database changes before backend persistence implementation.
---

# Database Design

## Expected input

- Approved requirements and basic design, current schema/source, and database conventions.
- [PostgreSQL conventions](references/postgresql-conventions.md).

## Procedure

1. Read `../../agent-config/project-context.yaml`, `../../agent-config/tool-policy.md`, and `../../agent-config/quality-gates.yaml` before making project-specific decisions.
2. Inspect the current schema, entities, repositories, tests, and active feature records. Confirm existing database behavior rather than infer it.
3. Map each persistence need to PostgreSQL types, nullability, constraints, indexes, key strategy, timestamp semantics, and naming.
4. Define integrity constraints that remain correct under concurrent requests. Align application normalization with database uniqueness rules.
5. State bootstrap, existing-database compatibility, transaction, and integration-test implications. In this repository `schema.sql` bootstraps a new database; it is not an upgrade strategy, and Hibernate validates.
6. Surface any breaking schema change, migration, data backfill, or destructive operation for explicit review/approval before implementation or execution.
7. Update the design and traceability with database decisions and their tests; do not apply database changes as part of design.

## Expected output

- Database design decisions in the active basic design, including types, constraints, indexes, and compatibility.
- Migration risks and required approvals, if any.
- Traceability links to persistence source and PostgreSQL tests when those are defined.

## Completion criteria

- Requirements are mapped to durable constraints and appropriate tests.
- Existing schema initialization and validation behavior are preserved unless an approved plan changes them.
- No automatic production schema creation/update or unsupported migration assumption is introduced.
- Restricted actions follow tool policy; quality outcomes follow `../../agent-config/quality-gates.yaml`.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before artifact access or edits. Use its feature resolution, prerequisite checks, fingerprint-based mode detection, and state updates. Read the entire existing `basic-design/basic-design.md` and any `database-design/feedback.md` or `database-design/addition.md` before editing; preserve all unrelated sections and update the database-design section only. Do not add a separate database document when the configured output is the existing design section. Never apply a migration or destructive schema change without required approval. Material section changes invalidate downstream phases through `.github/agent-config/state-schema.yaml`. Preserve feedback/addition files. `--review-only` and `--dry-run` must not modify feature artifacts or state.
