# Basic Design

| Metadata | Value |
|---|---|
| Feature ID | `<feature-id>` |
| Feature name | `<feature-name>` |
| Version | `1.0` |
| Status | `Draft` |
| Created date | `<YYYY-MM-DD>` |
| Updated date | `<YYYY-MM-DD>` |

## Design overview

Summarize the backend and frontend solution, principal decisions, and compatibility effects.

## Backend design overview

Describe API, controller/service/repository boundaries, validation, persistence, transaction, errors, logging, and CORS.

## Frontend design overview

Describe framework, route, view/component/service/API-client/model/validation boundaries, state ownership, and API contract.

## Screen specification

| Item | Description |
|---|---|
| Screen ID | `<screen-id>` |
| Screen name | `<screen-name>` |
| Route | `<route>` |
| Purpose | `<purpose>` |
| Actor | `<actor>` |
| Access condition | `<condition>` |

## Component hierarchy

```mermaid
flowchart TD
    FeatureView --> FeatureForm
    FeatureForm --> FeatureService
    FeatureService --> ApiClient
    ApiClient --> BackendAPI
```

## Component responsibilities

| Component | Responsibility | Inputs | Outputs |
|---|---|---|---|
| `<component>` | `<responsibility>` | `<props/state>` | `<events/result>` |

## Form fields

| Field | Type | Required | Normalization | Validation | Error message |
|---|---|---:|---|---|---|
| `<field>` | `<type>` | `<yes/no>` | `<rule>` | `<rule>` | `<message>` |

## UI states

Describe initial, editing, invalid, submitting, success, conflict, server-error, and network-error states. Record form preservation/reset behavior and duplicate-submit protection.

## API design

| Method | Path | Success | Error outcomes |
|---|---|---|---|
| `<HTTP method>` | `<path>` | `<status and response>` | `<status and error code>` |

## Request and response models

| Model | Fields | Source of contract | Exposure rules |
|---|---|---|---|
| `<model>` | `<fields>` | `<backend DTO/API error>` | `<public/internal>` |

## API integration

| UI operation | Service method | Endpoint | Success handling | Error handling |
|---|---|---|---|---|
| `<operation>` | `<method>` | `<relative endpoint>` | `<result>` | `<mapping>` |

## Validation and error handling

Describe client-side UX validation, authoritative backend validation, field error mapping, generic errors, preservation, and retry.

## Database and transaction design

Describe schema, constraints, initialization, compatibility, transaction boundaries, and migration impact.

## Accessibility design

Describe semantic structure, labels, error association, focus management, live regions, keyboard support, and loading feedback.

## Responsive behavior

Describe expected layout at narrow and wide viewport sizes.

## Security considerations

Describe input trust, safe rendering, secret handling, CORS, logs, and non-exposure of internal details.

## Sequence flows

Include a Mermaid backend request flow and, when applicable, the browser-to-backend interaction.

## Backend files to create or modify

| File | Change |
|---|---|
| `<path>` | `<purpose>` |

## Frontend files to create

| File | Purpose |
|---|---|
| `<path>` | `<purpose>` |

## Frontend files to modify

| File | Change |
|---|---|
| `<path>` | `<change>` |

## Frontend requirement mapping

| Requirement ID | Design section | Decision |
|---|---|---|
| `<FR/NFR/A11Y/SEC ID>` | `<section>` | `<decision>` |

## Requirement mapping

| Requirement ID | Design section | Decision |
|---|---|---|
| `<requirement-id>` | `<section>` | `<decision>` |
