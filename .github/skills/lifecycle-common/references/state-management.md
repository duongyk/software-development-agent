# Lifecycle State Management

## Authoritative phase graph and artifacts

`.github/agent-config/state-schema.yaml` is the single source of truth for phase order, dependencies, phase inputs/outputs, and downstream invalidation. Do not copy a second graph into prompts or skills. Current order is:

```text
requirement-document
  -> basic-design
  -> database-design
  -> backend-implementation
  -> frontend-implementation
  -> testing
  -> quality-review
```

Database design is the `## Database and transaction design` section of the existing `basic-design/basic-design.md`; no parallel database document is introduced. Its section fingerprint is independent of the rest of the design document. Backend implementation precedes frontend implementation because the Vue contract must match the implemented backend contract.

Feature documents are stored under phase-specific directories named by the phase ID, for example `features/FTR-003-view-my-profile/basic-design/basic-design.md`. The feature request, `state.yaml`, and `evidence/` remain at the feature root. The exact artifact paths and their owners are defined only by `state-schema.yaml`. Reusable templates use the same phase grouping under `templates/`.

An optional `feedback.md` or `addition.md` may be added to any phase directory. The phase schema treats each as an optional input, so creating or editing one makes the matching phase eligible for `UPDATE` without blocking when absent. `feedback.md` carries clarification/corrections; `addition.md` carries proposed new scope. Requirement analysis may record additions as draft requirements, but file presence does not constitute approval. Phase commands preserve these inputs and never delete them after processing. A changed upstream output invalidates graph descendants normally.

## Feature resolution

- Search only the configured `features/` directory.
- Match a directory exactly named by the feature ID or beginning with `<feature-id>-`. Matching is case-sensitive, consistent with the repository's uppercase feature identifiers.
- One match resolves; zero matches is missing; multiple matches is ambiguous and blocks execution.
- Do not create a feature directory or choose among ambiguous matches.

## State format and status

Each feature has `features/<feature-directory>/state.yaml`. It is one feature's state, never a global state file. State has `schemaVersion`, feature identity, workflow status/current phase/last update, a record for every configured phase, and migration metadata. Each phase stores:

- status: `pending`, `in_progress`, `completed`, `needs_update`, `failed`, `blocked`, or `skipped`;
- execution mode: `initial`, `review`, `update`, `forced`, `review_only`, or `dry_run`;
- configured dependencies, input/output SHA-256 fingerprints, timestamps, validation status/checks, notes, and structured blockers.

Only a phase with `completed` status, passed validation, unchanged input/output fingerprints, and valid prerequisites is reusable as completed. An in-progress phase is resumed as update if its output exists, otherwise initial. A blocked phase is retried only after its recorded blocker is verified resolved; then explicitly acknowledge it with the state utility's `--confirm-unblocked` flag.

The state/schema files use JSON-compatible YAML 1.2. This deliberately avoids adding PyYAML or another runtime dependency. The state script validates the schema, status/mode enums, feature identity, dependency graph, and fingerprint format before any write.

## Execution modes

| Mode | Detection and behavior |
|---|---|
| `initial` | No valid completed state exists, the phase is pending, or required output is absent. Read existing artifacts first; create only missing content and preserve any existing valid sections. |
| `review` | Completed validation and unchanged current inputs/outputs/dependencies. Review quality; preserve valid output and report `NO CHANGE` when no fix is needed. |
| `update` | Input or dependency changed, output changed externally, phase is stale/failed/interrupted, or retry is unblocked. Change only affected sections and revalidate. |
| `forced` | User supplied `--force`. Re-evaluate the whole phase, preserve valid content, and run all applicable checks; do not delete/recreate by default. |
| `review_only` | Findings and non-destructive checks only. No functional artifact, source, test, or state writes. |
| `dry_run` | Report expected mode, inputs/outputs, planned checks, and downstream effects. No artifact, source, test, script, or state writes. |

`--review-only` and `--dry-run` are mutually exclusive with `--force`. `/feature-status` is always read-only. `--from` and `--to` apply only to `/feature-all`; reject any unsupported option combination.

For example, add new requirement context to `features/FTR-003-view-my-profile/requirement-document/feedback.md`, then rerun `/requirement-document FTR-003`. The added file is fingerprinted as an input; the existing requirement document is updated selectively, and the feedback file remains in place.

## Fingerprints and invalidation

The script hashes configured files, directories, or a named Markdown section using SHA-256. Directory hashing is deterministic: sorted relative paths and file content hashes; generated directories (`build`, `node_modules`, `dist`, and similar) are excluded. It compares current fingerprints to the last observed phase record and reports missing, changed, or unchanged inputs/outputs.

The complete dependency graph comes only from `state-schema.yaml`. When a phase's completed output changes, the script marks configured descendants `needs_update`, records the cause, and retains their prior output. The basic-design phase uses section fingerprints and its `outputImpactRules`: a frontend presentation-only change invalidates frontend implementation/testing/review, not database design; a database-section change invalidates database design and its descendants. Unclassified design changes conservatively invalidate all descendants. A test-report-only correction invalidates quality review but not implementation; a backend API change invalidates frontend integration and later dependent phases.

Starting a phase captures its current input fingerprints. Completion is refused if those inputs changed during execution, required outputs are missing, or validation did not pass. State writes use a temporary file in the feature directory, flush/sync, and atomic replacement so a failed write cannot leave a partial YAML file.

## Commands

Run from the repository root:

```text
python .github/skills/lifecycle-common/scripts/phase_state.py resolve FTR-001
python .github/skills/lifecycle-common/scripts/phase_state.py status FTR-001
python .github/skills/lifecycle-common/scripts/phase_state.py initialize --feature FTR-001 --migrated
python .github/skills/lifecycle-common/scripts/phase_state.py refresh-pending --feature FTR-001
python .github/skills/lifecycle-common/scripts/phase_state.py inspect --feature FTR-001 --phase basic-design
python .github/skills/lifecycle-common/scripts/phase_state.py inspect --feature FTR-001 --phase basic-design --force
python .github/skills/lifecycle-common/scripts/phase_state.py start --feature FTR-001 --phase basic-design
python .github/skills/lifecycle-common/scripts/phase_state.py start --feature FTR-001 --phase basic-design --confirm-unblocked
python .github/skills/lifecycle-common/scripts/phase_state.py start --feature FTR-001 --phase basic-design --mode forced
python .github/skills/lifecycle-common/scripts/phase_state.py start --feature FTR-001 --phase basic-design --mode dry_run
python .github/skills/lifecycle-common/scripts/phase_state.py complete --feature FTR-001 --phase basic-design --validation passed --check design-traceability
python .github/skills/lifecycle-common/scripts/phase_state.py fail --feature FTR-001 --phase basic-design --reason "Validation failed"
python .github/skills/lifecycle-common/scripts/phase_state.py fail --feature FTR-001 --phase basic-design --blocked --reason "Required input missing"
python .github/skills/lifecycle-common/scripts/phase_state.py invalidate-downstream --feature FTR-001 --phase requirement-document --reason "Requirements changed"
```

`status` never creates or updates state. `initialize --migrated` records current file fingerprints for comparison only and leaves every phase pending; it does not infer a past PASS.
`refresh-pending` is reserved for lifecycle schema/artifact-map maintenance: it refreshes observations only for phases that have never started and never changes their status or validation result.

## Required command summary

```text
Phase: <phase name>
Feature: <feature ID>
Mode: <INITIAL|REVIEW|UPDATE|FORCED|REVIEW_ONLY|DRY_RUN>
Result: <PASS|NO CHANGE|FAILED|BLOCKED|DRY RUN>

Inputs:
- <repository-relative paths>

Created:
- <paths or None>

Updated:
- <paths or None>

Unchanged:
- <preserved sections or None>

Validation:
- <check>: <actual result>

Downstream impact:
- <phase>: <status/reason or None>

Warnings:
- <open questions, blocked checks, or None>

Recommended next command:
<command or None>
```

For blocked execution, name the prerequisite/input, affected phase/artifact, and exact action required to unblock. Do not recommend a dependent phase while its prerequisites are invalid.
