---
name: requirement-document
description: Analyze or review requirements for one existing feature.
agent: Development Lifecycle
---

Command: `/requirement-document <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `requirement-document` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Expected primary output is `requirement-document/requirement-definition.md`; incorporate configured feedback/addition inputs when present and preserve all existing valid content and input notes. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
