# Data Model: 003-docker-build-adminer

**Feature**: Docker Compose build fix and Adminer  
**Date**: 2026-03-06

## Scope

This feature does not introduce new domain entities, persistent data, or schema changes. It affects only:

- **Build artifacts**: The frontend dependency lock file (`package-lock.json`) is regenerated so it matches `package.json`; no new entities.
- **Runtime infrastructure**: One new Compose service (Adminer) that connects to the existing PostgreSQL instance; no new databases or tables.

No data-model.md entities, validation rules, or state transitions are required. The existing application data model (e.g. from 002-db-migrations-auth-audit) is unchanged.
