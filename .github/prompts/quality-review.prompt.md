---
name: quality-review
description: Review and report quality-gate evidence for one existing feature.
agent: Development Lifecycle
---

Command: `/quality-review <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `quality-review` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Do not claim completion with a mandatory gate failed, blocked, or unexecuted. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
