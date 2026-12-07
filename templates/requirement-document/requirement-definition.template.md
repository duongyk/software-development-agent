# Requirement Definition

| Metadata | Value |
|---|---|
| Document title | Requirement Definition |
| Feature ID | `<feature-id>` |
| Feature name | `<feature-name>` |
| Version | `1.0` |
| Status | `Draft` |
| Created date | `<YYYY-MM-DD>` |
| Updated date | `<YYYY-MM-DD>` |

## Background

Describe the current situation and the reason for the requested change.

## Objective

State the observable outcome the feature must achieve.

## Scope

List included behavior and interfaces.

## Out of scope

List explicitly excluded behavior to prevent accidental scope expansion.

## Actors

| Actor | Goal | Permissions or context |
|---|---|---|
| `<actor>` | `<goal>` | `<context>` |

## Preconditions

List the conditions that must hold before the main flow starts.

## Trigger

Describe the event that starts the feature flow.

## Main flow

1. `<actor or system action>`
2. `<system response>`

## Alternative flows

Describe valid variations and their outcomes.

## Exception flows

Describe rejected input, conflicts, and unexpected failures, including observable responses.

## Functional requirements

| ID | Requirement | Verification |
|---|---|---|
| FR-001 | `<atomic, testable behavior>` | `<test or inspection>` |

## Non-functional requirements

| ID | Quality attribute and measurable requirement | Verification |
|---|---|---|
| NFR-001 | `<measurable constraint>` | `<verification>` |

## Business rules

| ID | Rule | Source |
|---|---|---|
| BR-001 | `<applicable rule>` | `knowledge/business-rules.md` |

## Validation rules

| Input | Rule | Rejection behavior |
|---|---|---|
| `<field>` | `<constraint>` | `<HTTP/status or user-visible outcome>` |

## Acceptance criteria

| ID | Given | When | Then |
|---|---|---|---|
| AC-001 | `<precondition>` | `<action>` | `<observable result>` |

## Assumptions

List assumptions and their impact; distinguish them from confirmed requirements.

## Dependencies

List internal or external dependencies, including required approvals.

## Constraints

List technical, compatibility, operational, and policy constraints.

## Open questions

| ID | Question | Impact | Owner / resolution |
|---|---|---|---|
| OQ-001 | `<unresolved question>` | `<affected behavior>` | `<owner or decision>` |
