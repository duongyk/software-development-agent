# Database Conventions

- Use PostgreSQL and keep the initial schema definition in `project/backend/src/main/resources/schema.sql`.
- Use lowercase `snake_case` for table, column, index, and constraint names.
- Treat `schema.sql` as a bootstrap definition, not an automatic upgrade mechanism. Do not assume it changes an existing database.
- Enforce normalized email uniqueness with a named database unique constraint as well as an application-level check.
- Store timestamps as timezone-aware instants (`timestamp with time zone`).
- Use UUIDs for public identifiers; never expose internal database identifiers.
- Hibernate schema management must use validation, not `ddl-auto=create` or `ddl-auto=update` in production.
- Review every schema change for compatibility; destructive or breaking data changes require explicit review and approval.
- Do not run destructive schema or data commands as part of routine feature work.
- Do not invent, rename, or silently baseline migrations as part of an unrelated frontend change.
