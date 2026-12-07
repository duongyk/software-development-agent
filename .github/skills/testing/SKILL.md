---
name: testing
description: Plan and execute truthful backend, frontend, integration, and end-to-end verification against feature acceptance criteria. Use when defining a test plan, running checks, or recording test evidence.
---

# Testing

## Expected input

- Approved requirements, acceptance criteria, test plan, traceability, relevant source/tests, and quality gate definitions.
- [Testing strategy](references/testing-strategy.md).

## Procedure

1. Read `../../agent-config/project-context.yaml`, `../../agent-config/tool-policy.md`, and `../../agent-config/quality-gates.yaml` before test planning or execution.
2. Map each acceptance criterion to a test case and automation target before implementation or test execution.
3. Cover valid behavior, normalization, required/boundary/invalid input, conflicts, persistence constraints, frontend field mapping, loading/duplicate submission, accessibility, and safe errors as applicable.
4. Run Gradle Wrapper and locked npm scripts from their documented working directories. Execute every applicable mandatory gate; do not substitute a different package manager or skip a failing test.
5. Run PostgreSQL integration tests only with the approved Testcontainers runtime. Run full-stack Playwright only against the real frontend, backend, PostgreSQL, and browser; do not mock the backend.
6. Record exact commands, working directories, date, exit codes, actual test counts, skipped cases, and environmental limits. Store only sanitized evidence under the active feature's `evidence/` directory.
7. Update test report and traceability from execution evidence. Mark unavailable tests `BLOCKED` or `NOT EXECUTED`, never pass by inference.
8. Treat `testing/feedback.md` and `testing/addition.md`, when present, as additional inputs. Update only supported test plans/cases/results, preserve actual execution history, and retain both source files.

## Expected output

- A test plan/report linked to requirements and actual test cases.
- Sanitized evidence and truthful gate statuses.
- Updated traceability based on observed outcomes.

## Completion criteria

- Every acceptance criterion is covered by at least one test or a clearly documented inspection method.
- Unit, API, integration, component, and E2E boundaries respect the referenced strategy.
- Failed, skipped, blocked, and passed results are distinct, and no evidence contains secrets or raw environment dumps.
- All applicable gates are evaluated using `../../agent-config/quality-gates.yaml`; unexecuted mandatory gates prevent completion.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before changing plans, tests, reports, traceability, evidence, or state. Verify implementation prerequisites and compare existing `testing/test-plan.md`, `testing/test-report.md`, phase feedback/addition inputs, and evidence before editing. Preserve valid tests and evidence; never erase failed history or invent results. Record only commands actually run. Test-only/report changes invalidate quality review through `.github/agent-config/state-schema.yaml`; they do not automatically invalidate implementation. Retain feedback/addition files.
