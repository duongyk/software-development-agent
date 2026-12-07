# Full-Stack Feature Development Workflow

Follow the lifecycle for one explicitly resolved feature. `.github/agent-config/state-schema.yaml` is authoritative for phase order, prerequisites, inputs, outputs, and downstream dependencies. Do not define a competing graph in a prompt, skill, or quality gate.

## Lifecycle phases

The configured order is:

1. Requirement analysis (`requirement-document`)
2. Basic design (`basic-design`)
3. Database design (`database-design`)
4. Backend implementation (`backend-implementation`)
5. Frontend implementation (`frontend-implementation`)
6. Testing (`testing`)
7. Quality review and delivery (`quality-review`)

The database-design output is the designated section of the existing `basic-design/basic-design.md`, not a duplicate document. Each phase skill owns its detailed process and phase-specific checks. The Development Lifecycle agent loads `lifecycle-common` and only the active phase skill.

Feature artifacts and reusable templates are grouped into phase-specific directories, for example `features/<feature-directory>/requirement-document/` and `templates/requirement-document/`. `feature.md`, `state.yaml`, and `evidence/` remain at the feature root. The authoritative artifact paths are listed in `state-schema.yaml`.

To request an incremental change, add or update `feedback.md` or `addition.md` inside the relevant phase directory, then run that phase normally (for example, `/requirement-document FTR-003`). These files are optional phase inputs: their appearance or content change selects update processing, while their absence is not a blocker. `feedback.md` carries clarification/corrections; `addition.md` carries proposed new scope. Preserve the source notes; do not consume or delete them. Do not infer approval from a file's presence. If a change affects an earlier phase, update that phase first and let configured downstream invalidation take effect.

## Initialization and feature resolution

1. Read `AGENTS.md`, `.github/copilot-instructions.md`, the agent configuration, applicable knowledge, active feature documents, source/tests, and relevant templates before editing their area.
2. Resolve a supplied feature ID only under the configured feature root. Match the exact ID at the beginning of a directory name; matching is case-sensitive. Continue only on exactly one match. Missing or ambiguous matches block the command; never guess or create a feature directory.
3. Load and validate `features/<resolved-directory>/state.yaml`. Use `.github/skills/lifecycle-common/scripts/phase_state.py`. Invalid state blocks writes until safely corrected.

## State reconciliation and execution-mode detection

Inspect current inputs and outputs, compute their configured SHA-256 fingerprints, and compare them with the feature's last recorded fingerprints. Check dependency status, validation, and invalidation notes; state is not trusted blindly.

| Mode | Selection |
|---|---|
| `initial` | No valid completed state exists, the phase is pending, or required output is absent. Read existing outputs first and preserve valid content. |
| `review` | Completed validation passed; input, output, and dependencies are unchanged. Review in place and report `NO CHANGE` when appropriate. |
| `update` | Input/dependency changed, output changed externally, phase is stale/failed/interrupted, or a blocker is now resolved. Update only affected sections. |
| `forced` | User supplied `--force`. Re-evaluate the whole phase while preserving valid work; do not delete/recreate files by default. |
| `review_only` | Review and non-destructive validation only; do not modify phase artifacts, source, tests, or state. |
| `dry_run` | Report expected actions, paths, checks, and downstream impact; do not modify artifacts, code, tests, scripts, or state. |

`--force`, `--review-only`, and `--dry-run` are mutually exclusive. `--from` and `--to` are supported only by `/feature-all`; reject unsupported combinations. `/feature-status` is read-only and never initializes or rewrites state.

## Phase selection and execution

### Independent phase execution

```text
/requirement-document FTR-001
/basic-design FTR-001
/database-design FTR-001
/backend-implementation FTR-001
/frontend-implementation FTR-001
/testing FTR-001
/quality-review FTR-001
```

For each command, resolve the feature; inspect state and prerequisites; choose the execution mode; read the complete existing output; preserve valid/manual content; perform only supported work; execute the phase checks; then update state with actual results. Block when a required input is missing, a prerequisite is invalid, an ambiguity is material, a security concern is unresolved, or approval is required.

### Complete and resume execution

```text
/feature-all FTR-001
/feature-all FTR-001 --from=backend-implementation --to=testing
/feature-all FTR-001 --force
/feature-all FTR-001 --dry-run
/feature-status FTR-001
```

`/feature-all` reconciles every configured phase in order and loads a phase skill only when that phase becomes active. It skips only valid completed phases. It selects the earliest pending/stale/failed/retryable phase, validates prerequisites, records each phase result, and stops on a blocking failure. Completed valid phases are skipped; stale phases are updated; failed phases are rerun; blocked phases are retried only after the recorded blocker is verified resolved and explicitly acknowledged through the state utility. An upstream change prevents downstream results from being trusted.

`--from` begins no earlier than the requested phase but still validates all prerequisites; it blocks if prerequisites are invalid. `--to` stops after the requested phase passes and leaves later phases unchanged except for required downstream invalidation. `--force` applies to selected phases only and never authorizes deleting existing content.

## Validation and state updates

- Evaluate the phase-specific quality gate in `.github/agent-config/quality-gates.yaml`; require actual evidence for PASS.
- Start state only after prerequisite validation. The script captures start-time inputs and refuses completion if an input changes during execution.
- Record `completed` only after phase outputs exist and all required phase validation passes. Record `failed`, `blocked`, or `needs_update` honestly; a skipped/unavailable check is not a pass.
- On a changed completed output, mark only graph descendants `needs_update`, add the reason, and preserve old outputs for selective comparison. A test-report-only correction affects review; a backend API change affects frontend integration and later dependent phases.
- `state.yaml` uses JSON-compatible YAML 1.2 and is atomically replaced. No YAML runtime dependency is introduced.

## Testing, review, and delivery

Run all applicable mandatory checks documented in `quality-gates.yaml`; distinguish passed, failed, blocked, skipped, and not executed. Keep evidence sanitized under the feature directory. Review requirement/design consistency, contracts, implementation, accessibility/security, traceability, test reports, state, and delivery before concluding. Do not mark a feature `COMPLETED` if any mandatory gate failed, was blocked, or was not executed.

## Troubleshooting

- **Missing/ambiguous feature:** correct the supplied ID or resolve duplicate directory names; do not create or guess a directory.
- **Invalid `state.yaml`:** preserve a copy for owner review, report the schema error, and repair only after comparing current artifacts. Do not silently reset history.
- **Blocked prerequisite:** run the exact recommended prerequisite command and pass its gate before retrying the dependent phase.
- **Changed input/output:** inspect the reported paths; update affected sections only, then rerun their gates.
- **Interrupted phase:** inspect state. If inputs changed, rerun in update mode; otherwise resume with update/initial as detected and preserve partial work.
- **Unavailable Docker/browser/network dependency:** report the relevant gate BLOCKED or NOT EXECUTED; never infer a pass.
