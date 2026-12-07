---
name: frontend-implementation
description: Implement or review approved frontend work for one existing feature.
agent: Development Lifecycle
---

Command: `/frontend-implementation <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `vue-frontend` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Confirm frontend request/response types against backend source; preserve existing behavior. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
