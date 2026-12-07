---
name: requirement-document
description: Analyze a feature request and produce atomic, testable, traceable requirements without inventing behavior. Use when defining or revising feature scope, requirements, acceptance criteria, or open questions.
---

# Requirement Document

## Expected input

- A feature request and feature ID.
- Existing feature records and applicable product, glossary, and business-rule knowledge.
- The requirement template at `templates/requirement-document/requirement-definition.template.md`.

## Procedure

1. Read `../../agent-config/project-context.yaml`, then `../../agent-config/tool-policy.md` and `../../agent-config/quality-gates.yaml`. Follow the repository workflow and applicable read order.
2. Read the active `feature.md`, existing requirement definition and traceability, applicable knowledge, and the requirement template before editing.
3. Identify actors, goals, preconditions, trigger, main/alternate/exception flows, backend and frontend behavior, validation, UI, API integration, error display, accessibility, security, and measurable non-functional needs.
4. Continue existing `FR-###`, `NFR-###`, and `BR-###` identifiers. Add `A11Y-###` or `SEC-###` only when it improves traceability; keep identifiers unique.
5. Write atomic, observable requirements and acceptance criteria. Give each criterion a verification method and test-case link.
6. Record assumptions, dependencies, constraints, and open questions separately. Do not decide material ambiguity or treat an implementation choice as a requirement without support.
7. Update `requirement-document/requirement-definition.md` and initialize or update `requirement-document/traceability.md`, preserving existing records.
8. Treat `requirement-document/feedback.md` and `requirement-document/addition.md`, when present, as additional inputs. Apply clarifications without duplicating requirements; record additive scope as proposed requirements with unique IDs, observable acceptance criteria, and any required approval/open question. Never infer approval from the file's presence, and retain both source files.

## Expected output

- An updated requirement definition based on the referenced template.
- Traceability entries linking requirements to tests and only to design sections that already exist.
- A concise list of unresolved questions, constraints, and assumptions for the user.

## Completion criteria

- Requirement IDs are unique and every requirement has a verification method.
- Acceptance criteria are testable, do not conflict with the request or business rules, and each maps to a test case.
- UI requirements can later be traced to design, task, source, and test.
- Material ambiguity remains visible; no unsupported behavior was invented.
- Applicable requirements in `../../agent-config/quality-gates.yaml` are satisfied or explicitly marked blocked/not executed.

## Lifecycle state and preservation

Follow `.github/skills/lifecycle-common/SKILL.md` before artifact access or edits. Use the common skill to resolve the feature, inspect fingerprints and prerequisites, detect execution mode, and record state only after validation. Read the complete existing `feature.md`, `requirement-document/requirement-definition.md`, `requirement-document/traceability.md`, and any configured feedback/addition inputs before editing. Preserve valid/manual content; update only affected sections. If the feature request materially changes, record the reason and let the authoritative graph in `.github/agent-config/state-schema.yaml` invalidate downstream work. `--review-only` and `--dry-run` must not modify feature artifacts or state.
