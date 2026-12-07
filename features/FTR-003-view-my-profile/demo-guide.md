# FTR-003 Workflow Demo

## Scenario

FTR-003 adds a read-only `/profile` page for the signed-in user and an authenticated `GET /api/v1/users/me` endpoint. It follows user creation in FTR-001 and session authentication in FTR-002. The endpoint addition is explicitly approved in [feature.md](./feature.md); it must not be expanded to unrelated API or schema changes.

## Before the demo

1. Open this repository in VS Code with the Development Lifecycle agent available.
2. Start each slash command in the Development Lifecycle agent, from the repository root.
3. Check the starting state:

   ```text
   /feature-status FTR-003
   ```

   The checked-in state currently records requirement analysis as completed and basic design as blocked by OQ-001. State and seed documents are not evidence that later phases passed; always follow the current status and fingerprints.

## Demo A: run one phase

Run only requirement analysis:

```text
/requirement-document FTR-003
```

Expected behavior depends on the current fingerprints: a fresh phase runs in `INITIAL`, unchanged completed inputs run in `REVIEW`, and a changed input or new feedback/addition file runs in `UPDATE`. The phase analyzes `feature.md` and applicable feedback/additions, writes testable requirements and acceptance criteria, updates traceability, runs its configured document/requirement checks, and records the actual result in `state.yaml`. Review the phase summary and state:

```text
/feature-status FTR-003
```

Do not continue if the phase is blocked or failed; follow its reported unblocking action.

## Demo B: change an input and rerun to demonstrate UPDATE

After Demo A passes:

1. Edit `feature.md` to add one small, observable presentation requirement, for example: “Display the user's role as a text label; color may supplement but must not be the only indicator.”
2. Save the file. This deliberately changes an input to requirement analysis.
3. Rerun the same phase:

   ```text
   /requirement-document FTR-003
   ```

   Expected behavior: lifecycle reconciliation detects the changed `feature.md`, selects `UPDATE`, preserves unaffected content, revises only supported requirement/traceability sections, and marks configured downstream phases for update if the requirement output fingerprint changes.
4. Confirm the mode, changed paths, validation result, and downstream impact:

   ```text
   /feature-status FTR-003
   ```

The expected mode is based on actual fingerprints. If the requirement output did not change, the downstream invalidation should not be claimed.

## Demo B2: add phase-scoped feedback

After Demo A passes, add a note to `features/FTR-003-view-my-profile/requirement-document/feedback.md`, for example: “Clarify that the loading state is announced to assistive technology.” This is consistent with the existing accessibility requirement.

Rerun the same phase:

```text
/requirement-document FTR-003
```

The new optional input changes the requirement phase fingerprint, so the command should select `UPDATE`, reconcile the note with the existing requirements, and preserve both the current requirement content and `feedback.md`. Running the command again without changing inputs must not duplicate requirements. Do not delete the feedback file to mark it consumed. For new scope that is not already approved, record it in `addition.md`; unresolved scope or approval questions must be reported rather than assumed.

## Demo C: execute or resume the complete lifecycle

Run the full ordered workflow:

```text
/feature-all FTR-003
```

The agent reconciles each phase against `.github/agent-config/state-schema.yaml`, skips only phases whose recorded completion and fingerprints remain valid, and runs pending or stale phases in dependency order. For this scenario the configured phases are requirement analysis, basic design, database design, backend implementation, frontend implementation, testing, and quality review/delivery.

Inspect the final actual phase state:

```text
/feature-status FTR-003
```

The run may stop at a failed or blocked mandatory gate. In particular, do not report integration, browser E2E, audit, or full delivery as passed unless those checks actually ran and met their criteria.

## Optional demo: re-evaluate all phases

To demonstrate a full re-evaluation while preserving existing work:

```text
/feature-all FTR-003 --force
```

`--force` does not delete or recreate artifacts and does not override blockers. For a non-mutating preview instead:

```text
/feature-all FTR-003 --dry-run
```

For a bounded run, use valid phase names from the authoritative state schema, for example:

```text
/feature-all FTR-003 --from=backend-implementation --to=testing
```

Prerequisites are still validated for `--from`; the command blocks if they are not valid.

## Demo observations

Record the actual phase mode/result, changed and unchanged files, validation commands and outcomes, downstream invalidations, and any blockers. Keep test outcomes truthful (`PASS`, `FAIL`, `BLOCKED`, or `NOT EXECUTED`) and never infer success from files being present.
