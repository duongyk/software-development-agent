---
name: basic-design
description: Create, update, or review the basic design for one existing feature.
agent: Development Lifecycle
---

Command: `/basic-design <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `basic-design` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Expected primary output is `basic-design/basic-design.md`; incorporate configured feedback/addition inputs when present, preserve valid sections, and confirm contracts against source. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
