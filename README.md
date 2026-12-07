# Software Development Lifecycle Kit

## Overview

This repository provides reusable guidance and automation for AI-assisted software delivery. It organizes work from a change request through requirements, design, implementation, testing, traceability, and review, with lifecycle state to help resume interrupted work and detect when upstream changes make later results stale.

The primary deliverable is the lifecycle toolkit: Copilot instructions and commands, phase-specific skills, engineering knowledge, document templates, state management, and verification scripts. `project/` contains a runnable full-stack reference application for exercising the workflow.

```text
Change request -> Requirements -> Design -> Implementation
-> Testing -> Traceability and review -> Delivery
```

## Repository structure

```text
development-lifecycle/
├── .github/               # Copilot instructions, lifecycle agent, prompts, skills, and configuration
├── archive/                # Retained legacy migration material
├── features/               # Change requests, phase documents, state, evidence, and reports
├── knowledge/              # Product, architecture, coding, security, and testing conventions
├── project/
│   ├── backend/            # Java and Spring Boot reference API
│   └── frontend/           # Vue and TypeScript reference application
├── scripts/                # Document, traceability, backend, frontend, and full-stack checks
└── templates/              # Reusable documents grouped by lifecycle phase
```

| Path | Purpose |
| --- | --- |
| `.github/` | Lifecycle agent, slash commands, phase skills, state schema, workflow, and quality gates |
| `features/<feature-id>/` | Request, lifecycle state, phase documents, evidence, and delivery report |
| `knowledge/` | Shared product, engineering, security, accessibility, and testing guidance |
| `templates/<phase>/` | Requirement, design, task, test, traceability, and report templates |
| `project/backend/` | Spring Boot API, PostgreSQL schema bootstrap, Gradle wrapper, and tests |
| `project/frontend/` | Vue application, npm configuration, unit tests, and Playwright E2E tests |
| `scripts/` | Repository verification entry points |
| `archive/agent-legacy/` | Archived migration sources; `.github/` is the active configuration |

## Lifecycle commands

The active architecture is under `.github/`. Thin command wrappers in `.github/prompts/` route through `.github/agents/development-lifecycle.agent.md`. Phase skills own their procedures, while `lifecycle-common` handles feature resolution, fingerprints, state, and invalidation. The authoritative phase order and artifact map are in `.github/agent-config/state-schema.yaml`.

Commands take an existing feature ID, such as `FTR-001`:

```text
/requirement-document FTR-001
/basic-design FTR-001
/database-design FTR-001
/backend-implementation FTR-001
/frontend-implementation FTR-001
/testing FTR-001
/quality-review FTR-001
/feature-status FTR-001
/feature-all FTR-001
```

Run the complete workflow, resume a bounded range, inspect status, or choose a phase mode:

```text
/feature-all FTR-001
/feature-all FTR-001 --from=backend-implementation --to=testing
/feature-status FTR-001
/basic-design FTR-001 --force
/requirement-document FTR-001 --review-only
/feature-all FTR-001 --dry-run
```

Phase commands accept one of `--force`, `--review-only`, or `--dry-run`; these options are mutually exclusive. `/feature-all` accepts `--force`, `--dry-run`, `--from=<phase>`, and `--to=<phase>`, but not `--review-only`. `/feature-status` is always read-only. Unknown phases, unsupported options, and invalid combinations are errors.

## Lifecycle state and updates

Each feature directory contains a `state.yaml`. Allowed phase statuses are `pending`, `in_progress`, `completed`, `needs_update`, `failed`, `blocked`, and `skipped`. Execution modes are `initial`, `review`, `update`, `forced`, `review_only`, and `dry_run`. State is validated and fingerprinted; `state.yaml` uses JSON-compatible YAML 1.2 so the Python state utility needs no YAML dependency.

Phase documents live in folders named for each phase, for example:

```text
features/FTR-001-create-user/requirement-document/requirement-definition.md
features/FTR-001-create-user/basic-design/basic-design.md
```

The feature request, state, and evidence stay at the feature root. Add an optional `feedback.md` or `addition.md` to the relevant phase folder and rerun that phase to incorporate changes. These notes remain in place; changed inputs are detected by fingerprints. Templates follow the same phase-folder structure under `templates/`.

Resume behavior:

- Valid completed phases are skipped; changed or stale phases are updated.
- Failed or interrupted phases are rerun after inputs and prerequisites are reconciled.
- A blocked phase is retried only after its recorded blocker is verified resolved.
- Upstream changes mark configured descendants `needs_update` but do not delete their previous artifacts.
- `--from` still validates prerequisites; `--to` stops at the requested phase and otherwise preserves later work.

## Using the toolkit

1. Read `AGENTS.md` and the ordered repository guidance it names.
2. Select an existing feature directory and review its request and current phase state. The workflow does not guess IDs or create feature records.
3. Run the relevant phase command, or use `/feature-all` to resume the configured sequence.
4. Review the generated changes and run the applicable quality gates before reporting completion.

Troubleshooting:

- Missing or ambiguous feature ID: correct the ID or resolve duplicate directory names; do not guess or create a feature.
- Invalid `state.yaml`: report the validation error and compare existing files before repairing state.
- `needs_update`: inspect changed fingerprints and update affected sections before proceeding downstream.
- Blocked prerequisite: follow the exact unblocking action in status output, pass its gate, then retry.
- Unavailable database, browser, or dependency: record the relevant gate as `BLOCKED` or `NOT EXECUTED`; never infer a pass.

## Reference application

The reference application is a standalone full-stack project used by the lifecycle workflow.

### Backend

- Java 21, Spring Boot 4.0.2, Gradle 8.14.3 Wrapper with Groovy DSL
- Spring Web, Spring Data JPA, Bean Validation, and PostgreSQL
- Spring Boot Test, JUnit 5, Mockito, and Testcontainers PostgreSQL
- `schema.sql` bootstraps a new database; Hibernate validates the schema. It is not an upgrade migration.

### Frontend

- Vue 3, TypeScript strict mode, Vite, Vue Router, and Pinia where shared state is needed
- Axios, ESLint, Prettier, Vitest, Vue Test Utils, and Playwright
- npm with a committed `package-lock.json`; no UI framework

## Prerequisites

- Java 21 JDK
- Node.js and npm compatible with the lockfile
- PostgreSQL for application runtime and full-stack E2E tests
- Docker or a compatible runtime for Testcontainers integration tests
- Playwright Chromium for E2E tests; browser installation is a separate environment action
- Bash for repository scripts on Windows (Git Bash or WSL)

## Run locally

Create a PostgreSQL database, then set backend configuration in the backend process environment. The variable names and safe placeholders are documented in `project/backend/application.properties.example`.

PowerShell example:

```powershell
$env:DB_URL = "jdbc:postgresql://localhost:5432/software_development_lifecycle"
$env:DB_USERNAME = "<your-local-db-username>"
$env:DB_PASSWORD = "<your-local-secret>"
$env:CORS_ALLOWED_ORIGINS = "http://localhost:5173"
$env:SESSION_COOKIE_SECURE = "false"
```

`SESSION_COOKIE_SECURE=false` is for local HTTP development only. An initial administrator can be configured with `BOOTSTRAP_ADMIN_EMAIL` and a BCrypt `BOOTSTRAP_ADMIN_PASSWORD_HASH`; no default account is created when these values are absent. Do not put credentials in tracked files.

Start the backend from `project/backend/`:

```powershell
.\gradlew.bat bootRun
```

On Linux or macOS, use `./gradlew bootRun`. In another terminal, start the frontend from `project/frontend/`:

```sh
npm ci
npm run dev
```

Open `http://localhost:5173`. The backend API base URL is `http://localhost:8080/api/v1`. Copy `project/frontend/.env.example` to an untracked `.env` only when overriding the documented `VITE_API_BASE_URL` fallback. Vite does not proxy production API traffic; configure backend CORS with the frontend origin.

## Build and verification

Backend, Windows PowerShell, from `project/backend/`:

```powershell
.\gradlew.bat clean build
.\gradlew.bat clean test
```

Backend, Linux or macOS, from `project/backend/`:

```sh
./gradlew clean build
./gradlew clean test
```

Frontend, from `project/frontend/`:

```sh
npm ci
npm run type-check
npm run lint
npm run format:check
npm run test:unit
npm run build
```

Frontend unit and service tests use mocks. PostgreSQL integration tests require Docker; a skipped integration test is not a pass.

Run document and traceability checks from the repository root:

```sh
bash scripts/verify-documents.sh FTR-001-create-user
bash scripts/verify-traceability.sh FTR-001-create-user
```

Other verification entry points include `scripts/verify-backend.sh`, `scripts/verify-frontend.sh`, `scripts/verify-fullstack.sh`, `scripts/baseline-check.sh`, and `scripts/collect-test-evidence.sh`.

## Full-stack E2E

Start PostgreSQL and the backend with the frontend origin allowed, and ensure Playwright Chromium is available. Then run from `project/frontend/`:

```sh
npm run test:e2e
```

Playwright starts Vite only. The test sends real requests to the backend and database; it does not mock the backend. If the browser, backend, or database is unavailable, the E2E gate is blocked or not executed, never passed.

## Quality and delivery

All mandatory gates are defined in `.github/agent-config/quality-gates.yaml`. The workflow maintains traceability from each requirement through design, tasks, source, tests, and actual test results. Read `AGENTS.md` before lifecycle work and preserve existing artifacts and user changes.

Never report `PASS` without a successful command and required evidence. Do not commit secrets, weaken acceptance criteria, or commit or push changes automatically.
