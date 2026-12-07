---
name: database-design
description: Create, update, or review the database design for one existing feature.
agent: Development Lifecycle
---

Command: `/database-design <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `database-design` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Update the configured `## Database and transaction design` section of `basic-design/basic-design.md`; incorporate configured database-design feedback/addition inputs when present, and do not create a duplicate artifact. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
