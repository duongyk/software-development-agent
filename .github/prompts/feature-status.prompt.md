---
name: feature-status
description: Read-only status, blockers, fingerprints, and next command for one feature.
agent: Development Lifecycle
---

Command: `/feature-status <feature-id>`

Select the **Development Lifecycle** custom agent and use only the `lifecycle-common` status operation. Resolve the exact feature directory and report workflow/current phase; each phase's status, last mode, input/output change state, validation, blockers, and invalidation reasons; and one recommended next command. This command is strictly read-only and must not create or modify `state.yaml`. Use the common status format and exit with a clear missing/ambiguous-feature error.
