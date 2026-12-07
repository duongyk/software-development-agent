# Implementation Prompt

## Objective

Implement only the feature covered by the approved requirements, design, tasks, and test plan.

## Inputs to read

Read `AGENTS.md`, approved feature documents, relevant knowledge files, existing source/tests, and assigned task details.

## Instructions

1. Confirm requirement, design, and test planning are complete before editing source.
2. Follow the task order and existing project conventions. Keep backend changes under `project/backend/` and frontend changes under `project/frontend/`.
3. Use backend controller/service/repository/DTO layers. In the frontend, use the View → Component → Service → API client boundary, typed models, and reusable validation.
4. Do not add a dependency, change a public contract, make a breaking schema change, or delete existing code without required approval.
5. Add focused backend and frontend tests for introduced behavior and update traceability/task results as implementation becomes real.
6. Run targeted checks; report exact commands and outcomes. Never claim a test passed without execution.

## Stop conditions

Stop and explain if requirements are ambiguous, a test cannot be safely repaired, a security risk appears, or the implementation requires a restricted action.
