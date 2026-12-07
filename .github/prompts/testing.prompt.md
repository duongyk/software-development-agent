---
name: testing
description: Plan, execute, and report approved verification for one existing feature.
agent: Development Lifecycle
---

Command: `/testing <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `testing` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Record exact commands and truthful results; never infer or fabricate a pass. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
