---
name: lifecycle-common
description: Resolve features, reconcile per-feature phase state and fingerprints, detect execution modes, enforce prerequisites, invalidate downstream work, and report lifecycle status.
---

# Lifecycle Common

This skill owns shared lifecycle state behavior. Phase skills own their content and validation rules; do not copy this state-management procedure into phase instructions.

## Required sequence for a phase

1. Resolve the supplied feature ID with `phase_state.py`; use only the unique exact-ID directory match under the configured feature root. Never create or guess a feature directory.
2. Load and validate that feature's `state.yaml`. If it is absent, `status` and `inspect` remain read-only; a modifying phase may initialize it conservatively when starting.
3. Inspect current configured inputs, outputs, fingerprints, prerequisite validity, and prior invalidation notes before reading or editing phase artifacts.
4. Classify the phase as `initial`, `review`, `update`, or `forced`. `review_only` and `dry_run` are read-only command modes. A failed prerequisite or unavailable required input blocks execution.
5. Before any artifact edit, read the whole existing output and compare it with current inputs. Preserve valid/manual content; make only supported changes. The state script never edits feature artifacts.
6. Record a phase start only after prerequisites pass. Record `completed` only after phase-specific validation really passes. Record actual checks and truthful blocked/failed results.
7. When a completed output fingerprint changes, mark its configured downstream dependents `needs_update`. Keep their artifacts; add the invalidation reason to state notes.
8. Return the phase summary format in [state-management.md](references/state-management.md), including changed/unchanged/blocked/invalidated paths and the recommended next command.

## Phase-scoped feedback and additions

- Each phase may have `feedback.md` and/or `addition.md` in its configured phase folder. These are optional inputs in `state-schema.yaml`; their absence never blocks a phase.
- `feedback.md` is clarification or correction for that phase. `addition.md` is proposed additive scope; requirement analysis may document it as a new draft requirement, but must not infer product approval from the file's presence.
- When either file is present or changes, read it as new phase input. Reconcile it with existing requirements/design/implementation/results, update only supported output sections, and let fingerprints invalidate configured downstream phases.
- Preserve both files as user-authored history; do not delete, clear, or silently mark their contents as consumed. Re-running the phase must not duplicate requirements or changes.
- If an addition conflicts with approved scope, requires approval, or introduces a material unresolved decision, record the proposal/open question and stop dependent work until the decision is resolved; never treat it as approved by inference.
- `--review-only` and `--dry-run` remain read-only even when feedback or additions are present.

## Options and non-mutation

- `--force` means re-evaluate the whole phase, not delete or recreate its outputs.
- `--review-only` reports findings and may run non-destructive checks, but must not modify artifacts, source, tests, or state.
- `--dry-run` reports the detected mode, paths, checks, and impact without modifying any file.
- `--from` and `--to` are handled only by `/feature-all`; reject unsupported combinations.
- A previously blocked phase is not automatically retried because prerequisites look clear. Verify its stored blocker is resolved, then start with the state utility's `--confirm-unblocked`; otherwise retain/report the blocker.
- Never infer validation success from file presence or historical evidence. Never fabricate results.

## State utility

The script uses Python's standard library. `state.yaml` and `state-schema.yaml` are JSON-compatible YAML 1.2 so the state remains portable without a runtime YAML dependency.

```text
python .github/skills/lifecycle-common/scripts/phase_state.py resolve FTR-001
python .github/skills/lifecycle-common/scripts/phase_state.py status FTR-001
python .github/skills/lifecycle-common/scripts/phase_state.py initialize --feature FTR-001 --migrated
python .github/skills/lifecycle-common/scripts/phase_state.py inspect --feature FTR-001 --phase basic-design
python .github/skills/lifecycle-common/scripts/phase_state.py start --feature FTR-001 --phase basic-design
python .github/skills/lifecycle-common/scripts/phase_state.py complete --feature FTR-001 --phase basic-design --validation passed --check design-traceability
python .github/skills/lifecycle-common/scripts/phase_state.py fail --feature FTR-001 --phase basic-design --reason "Contract mismatch"
python .github/skills/lifecycle-common/scripts/phase_state.py invalidate-downstream --feature FTR-001 --phase requirement-document --reason "Requirements changed"
```

See [state-management.md](references/state-management.md) for phase graph, status semantics, validation, migration, and commands.
