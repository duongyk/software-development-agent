---
name: quality-review
description: Review a feature for correctness, security, compatibility, traceability, and truthful gate evidence. Use when implementation and testing are complete or the user requests a review.
---

# Quality Review

## Expected input

- Active feature documents, changed source/tests, test report, traceability, and quality-gate definitions.
- [Review checklist](references/review-checklist.md) and [quality-check runner](scripts/run-quality-checks.sh).

## Procedure

1. Read `../../agent-config/project-context.yaml`, `../../agent-config/tool-policy.md`, and `../../agent-config/quality-gates.yaml` before reviewing or running checks.
2. Read the active feature records, changed source/tests, applicable knowledge, and actual test evidence.
3. Review every item in the linked checklist. Report findings with severity, affected path/section, impact, and evidence. Resolve only safe, in-scope findings; rerun affected checks.
4. From repository root, run `bash .github/skills/quality-review/scripts/run-quality-checks.sh <feature-id>`. Set `RUN_NPM_AUDIT=1` only after explicit approval for the package-registry request. Set `RUN_E2E=1` only when the real backend, PostgreSQL, and browser are available and the local test data write is acceptable.
5. Manually evaluate gates the script cannot prove, including requirement/design quality, no-secret inspection, security review, and delivery accuracy. Never interpret a script's exit status as proof of manual gates.
6. Record actual command results and distinguish PASS, FAIL, BLOCKED, and NOT EXECUTED. Escalate unresolved security, compatibility, or approval-required findings.
7. Treat `quality-review/feedback.md` and `quality-review/addition.md`, when present, as additional review inputs. Update reports only from supported findings, preserve existing evidence/history, and retain both source files.

## Expected output

- Findings first, ordered by severity, with evidence and impact.
- Actual automated command results and separately recorded manual gate outcomes.
- Updated traceability, test/delivery reports, and remaining risks when the assigned scope includes delivery updates.

## Completion criteria

- All checklist areas are reviewed and findings are resolved or explicitly escalated.
- Every mandatory quality gate has a truthful result; the feature is not `COMPLETED` if a mandatory gate failed, is blocked, or was not executed.
- No security, compatibility, evidence-integrity, or traceability issue is hidden by a broad pass statement.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before review or report updates. Verify all configured prerequisites, inspect current phase artifacts, feedback/addition inputs, and actual evidence, and detect stale outputs. Preserve prior reports and evidence; update only findings/results supported by current review. `--review-only` is strictly read-only; `--dry-run` reports intended checks without state changes. A review finding that changes an upstream artifact must trigger the graph-defined downstream invalidation. Retain feedback/addition files. Never mark completion when any mandatory gate is failed, blocked, or unexecuted.
