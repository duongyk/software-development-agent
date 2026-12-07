---
name: backend-implementation
description: Implement or review approved backend work for one existing feature.
agent: Development Lifecycle
---

Command: `/backend-implementation <feature-id> [--force | --review-only | --dry-run]`

Select the **Development Lifecycle** custom agent and delegate to the `spring-backend` skill, with `lifecycle-common` for resolution/state. Accept exactly one feature ID and at most one supported option. Reject unsupported options/combinations. Preserve current API/security/database behavior unless explicitly approved; report only verification actually run. Return the common phase summary defined in `.github/skills/lifecycle-common/references/state-management.md`.
