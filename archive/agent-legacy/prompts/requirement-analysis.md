# Requirement Analysis Prompt

## Objective

Analyze one feature request and produce a testable, traceable requirement definition without inventing behavior.

## Inputs to read

Follow `AGENTS.md` reading order. Read the active `feature.md`, applicable business rules, product overview, glossary, and `templates/requirement-definition.template.md`.

## Instructions

1. Extract actors, goals, preconditions, trigger, main flow, alternate flows, and exception flows.
2. Derive atomic backend/frontend functional requirements (`FR-###`) and non-functional requirements (`NFR-###`).
3. Reference applicable business rules (`BR-###`) and identify validation rules.
4. Identify UI, accessibility, API-integration, error-display, and security requirements in addition to backend behavior.
5. Convert stated outcomes into measurable acceptance criteria and assign a test case to every criterion.
6. Preserve the existing `FR-###`, `NFR-###`, and `BR-###` scheme; add a distinct accessibility/security prefix only when useful and keep it consistent.
7. Record assumptions, dependencies, constraints, and open questions separately. Do not silently decide material ambiguities.
8. Create or update `requirement-definition.md` and initialize `traceability.md` using the relevant templates.
9. Preserve existing work and report unresolved conflicts or questions before continuing.

## Output checks

- Every requirement has a unique ID and a verification method.
- No requirement contradicts the request or business rules.
- No implementation detail is presented as a requirement unless explicitly required.
- Each UI requirement is testable and can be traced to a design section, task, source, and test.
- Open questions and assumptions are visible to the user.
