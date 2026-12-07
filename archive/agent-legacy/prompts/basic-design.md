# Basic Design Prompt

## Objective

Design the approved feature so every requirement has an implementation and verification path.

## Inputs to read

Read `AGENTS.md`, the active requirement definition and traceability, architecture, API, database, error-handling, logging, security, and package conventions, plus `templates/basic-design.template.md`.

## Instructions

1. Do not change requirement meaning; surface any gap as an open question.
2. Specify backend API method/path, request/response fields, status codes, validation, and error shape, then match frontend models to the existing contract.
3. Specify persistence, constraints, schema initialization and compatibility considerations, transaction boundaries, and logging.
4. Identify classes and files to create or modify with their responsibilities.
5. Include backend and frontend flows, route/screen/component responsibilities, accessible states, CORS/proxy choice, and map every requirement to a design section.
6. Update traceability only with design references that are actually present.

## Output checks

- Controller, service, repository, entity, DTO, mapper, and exception responsibilities follow project architecture.
- All success and failure acceptance criteria have a defined behavior.
- No internal identifier, secret, or stack trace is exposed.
- Any breaking database change or new dependency is reported for approval before implementation.
