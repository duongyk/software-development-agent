# Product Overview

## Purpose

Feature Demo is a small internal user-management application and an example repository for developing software features with an AI agent. It contains a Spring Boot REST backend and an independently runnable Vue frontend. The repository demonstrates how a feature request becomes requirements, design, implementation tasks, tests, traceability evidence, and a delivery decision.

## Product boundary

The backend exposes versioned JSON REST endpoints under `/api/v1`. Users sign in with database-backed email/password accounts and server-side sessions. Authenticated users see the Hello page; only ADMIN can create a user profile and login account through the frontend/API. The application does not provide public registration, user search, update, or deletion.

## User record

A user profile has a public UUID, a required display name, a unique normalized email address, an `ACTIVE` status at creation, and creation/update timestamps. A separate authentication account stores normalized email, BCrypt password hash, and `ADMIN` or `USER` role. Internal database identifiers and password hashes are never returned by the API.

## Operating assumptions

The backend runs with Java 21 and uses environment-provided PostgreSQL credentials. An idempotent `schema.sql` initializes a new database and adds the auth-account table; Hibernate validates the schema and does not update it. An optional idempotent environment bootstrap provisions the initial ADMIN without storing credentials in SQL. The frontend runs on Node.js and uses npm with a committed lockfile. Automated tests cover auth/session and account provisioning, backend isolated/API and PostgreSQL integration behavior, frontend validation/service/component behavior, and a real-browser full-stack flow.
