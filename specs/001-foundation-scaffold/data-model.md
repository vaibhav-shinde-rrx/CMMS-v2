# Data Model: Phase 1 — Foundation Scaffold

**Feature**: 001-foundation-scaffold  
**Date**: 2026-03-06

## Scope

This feature does **not** introduce any domain entities, persistence, or database schema. It establishes repository structure, health endpoints, routing shell, Docker, CI, and documentation only. Domain entities (users, assets, work orders, etc.) are introduced in later phases.

## Structural / Contract-Only “Entities”

The following are not persisted; they describe API and UI surface for validation and contracts.

### Backend: Health responses

| Concept       | Description |
|--------------|-------------|
| Liveness     | GET `/health` returns 200; optional JSON body (e.g. `{"status": "ok"}`). No DB check. |
| Readiness    | GET `/ready` returns 200 in Phase 1; implementation may stub or skip DB check. Optional JSON body. |

No database tables, ORM models, or migrations in this phase.

### Frontend: Routes

| Concept            | Description |
|--------------------|-------------|
| Public route       | One placeholder page (landing or login—implementer's choice). No auth. |
| Protected route    | One stub route that renders a placeholder message (e.g. "Protected area – authentication in Phase 3") with no redirect. No real auth. |

No user, session, or domain state persisted in the frontend in this phase.

## Relationships

None. No entity relationships or state transitions in Phase 1.

## Validation Rules

- Health endpoints: liveness and readiness return HTTP 200 in Phase 1.
- Frontend: public and protected routes are reachable; protected shows specified message without redirect.

## Phase 2+ (Out of Scope Here)

- Database models and migrations (Alembic, SQLModel) will be added in Phase 2.
- User, tenant, and CMMS domain entities will be defined in later feature specs and data-model documents.
