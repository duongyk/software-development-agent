---
name: feature-all
description: Execute or resume the complete ordered lifecycle for one existing feature.
agent: Development Lifecycle
---

Command: `/feature-all <feature-id> [--from=<phase>] [--to=<phase>] [--force | --dry-run]`

Select the **Development Lifecycle** custom agent. Reconcile state and execute/resume phases in the order and dependencies defined only in `.github/agent-config/state-schema.yaml`; load each phase skill only when that phase becomes active. Accept one feature ID, optional valid inclusive range, and at most one of `--force` or `--dry-run`; reject `--review-only` and unsupported combinations. Validate prerequisites for `--from`, stop at `--to`, preserve valid work, and stop on a blocker. Return the ordered per-phase summary required by `.github/skills/lifecycle-common/references/state-management.md`.
