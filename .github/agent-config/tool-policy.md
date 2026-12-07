# Tool Policy

## Allowed actions

- Read repository files and inspect relevant project history and state.
- Create or update feature documents and sanitized evidence inside the active feature directory.
- Create or update backend source, tests, and resources inside `project/backend/`.
- Create or update frontend source, tests, and configuration inside `project/frontend/`.
- Run Gradle Wrapper, npm, Vitest, ESLint, Prettier, and Playwright commands from their documented working directories.
- Use the explicitly requested Vue/TypeScript stack and pinned dependencies in the frontend manifest and lockfile.

## Restricted actions — explicit approval required

Obtain approval before:

- Adding frontend dependencies outside the requested stack or upgrading a major dependency version.
- Changing the npm package manager or deleting the lockfile.
- Changing the public backend API contract or backend authentication/security behavior.
- Making a breaking database schema change or applying data migrations.
- Making network calls outside local development and the package registries needed to install the explicitly requested dependencies.
- Running Docker, connecting to external services, installing a browser or system package, or changing files outside this repository.

If approval is unavailable, stop before the restricted action and state the impact. A request to implement the listed frontend stack authorizes only those dependencies and routine npm registry access required to generate and validate its lockfile; it does not authorize browser installation, Docker, or unrelated external calls.

## Prohibited actions

- Reading, printing, copying, or committing secrets or credentials.
- Committing a real `.env` file.
- Removing or disabling a failing test, validation, compiler check, lint rule, or quality gate to obtain a pass.
- Fabricating Playwright results, screenshots, logs, or evidence.
- Reporting PASS when the corresponding command was not run or failed.
- Using `@ts-ignore`, `@ts-nocheck`, or broad `any` escapes without documented justification and approval.
- Logging sensitive request data or storing raw environment dumps as evidence.
- Deleting the original `agent/` directory before the migration output has been reviewed by its owner.

## Evidence handling

Keep evidence under `features/<feature-id>/evidence/`. Capture commands and exit codes without environment dumps. Review generated evidence for credentials before retaining it.
