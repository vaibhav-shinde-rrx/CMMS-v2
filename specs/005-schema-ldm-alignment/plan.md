# Implementation Plan: Phase 2 Schema and ORM Alignment with LDM and FRD

**Branch**: `005-schema-ldm-alignment` | **Date**: 2026-03-08 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `specs/005-schema-ldm-alignment/spec.md`

## Summary

Align the existing Phase 2 database schema and ORM with the updated Logical Data Model (LDM) and FRD. Deliverables: (1) **Migration 008** — rename `audit_log` PK column to `audit_id` and add three indexes (entity_id, action_type, tenant_id); (2) **Migration 009** — create `refresh_tokens` table with columns and indexes per LDM; (3) **Migration 010** — create `user_preferences` table per LDM; (4) **ORM** — rename `AuditLog.audit_log_id` → `audit_id`, replace `ActionType` enum with canonical values (add `USER_PASSWORD_CHANGE`), add `RefreshToken` and `UserPreferences` models and export them from `app.models`. No API routes, no auth logic, no repository layer for the new tables in this feature.

## Technical Context

**Language/Version**: Python 3.12+  
**Primary Dependencies**: FastAPI, SQLModel, Pydantic v2, Alembic, SQLAlchemy 2.x (async), asyncpg  
**Storage**: PostgreSQL 16+; schema changes only (migrations 008, 009, 010)  
**Testing**: Pytest, pytest-asyncio; existing backend tests; new migrations and ORM verified by upgrade/downgrade and import checks  
**Target Platform**: Backend only (Docker Compose / local uv)  
**Project Type**: Web service (backend schema + ORM subset)  
**Performance Goals**: Indexes added to support tenant-scoped and action-type audit queries without full-table scans  
**Constraints**: All migrations reversible; no data migration (no audit rows exist yet); LDM/FRD are source of truth for column and index names  
**Scale/Scope**: Three migrations, two new tables, one table corrected, one enum replaced, two new model files

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|--------|
| I. Layered Separation | Pass | No API or service changes; DB and models only. |
| II. Backend/Frontend Separation | Pass | Backend-only feature. |
| III. Async-First Backend | Pass | No new I/O in this feature; existing session usage unchanged. |
| IV. Type Safety | Pass | SQLModel/Pydantic; new models fully typed. |
| V. Folder Structure | Pass | Migrations in `backend/alembic/versions/`; models in `backend/app/models/`; no new folders. |
| VI. No Monoliths | Pass | No new cross-layer coupling. |
| VII. Docker & Build | Pass | Migrations run via existing `docker compose exec backend alembic` or local uv. |
| VIII. Security & Config | Pass | Token hash stored only (no plaintext); no new secrets. |
| IX. Testing Discipline | Pass | Tests mirror `backend/app/`; migration and ORM checks via upgrade/downgrade and imports. |
| X. Backend Data Layer | Pass | One migration per logical change; downgrade reverses each; models in `app/models/` with `__init__.py` exports; SQLModel/Field only. |
| XI. Code Quality | Pass | Docstrings and types on new models. |
| XII. SOC 2 | Pass | Audit log schema and indexes support future audit logging; no new controls in this feature. |
| XIII. SpecKit Alignment | Pass | Plan implements spec FR/SC; path conventions match repository. |

**Gate result**: PASS — no violations.

**Post Phase 1 re-check**: Design artifacts (data-model, contracts, quickstart) do not introduce new layers, dependencies, or structural changes. Constitution Check remains PASS.

## Project Structure

### Documentation (this feature)

```text
specs/005-schema-ldm-alignment/
├── plan.md              # This file
├── research.md          # Phase 0: decisions (index naming, LDM source of truth)
├── data-model.md        # Phase 1: audit_log delta, refresh_tokens, user_preferences, ActionType enum
├── quickstart.md        # Phase 1: run migrations, verify, test
├── contracts/           # Phase 1: migration schema contract
│   └── migrations-008-010.md
├── checklists/
│   └── requirements.md
└── tasks.md             # Created by /speckit.tasks
```

### Source Code (repository root)

```text
backend/
├── alembic/
│   └── versions/
│       ├── 008_fix_audit_log.py       # NEW: rename column + 3 indexes
│       ├── 009_create_refresh_tokens.py  # NEW
│       └── 010_create_user_preferences.py # NEW
├── app/
│   └── models/
│       ├── __init__.py      # EDIT: export RefreshToken, UserPreferences
│       ├── audit_log.py     # EDIT: audit_log_id → audit_id
│       ├── enums.py         # EDIT: ActionType canonical values + USER_PASSWORD_CHANGE
│       ├── refresh_token.py  # NEW
│       └── user_preferences.py # NEW
└── tests/                 # Existing; add/update as needed for migration/ORM checks
```

**Structure Decision**: Backend-only. All changes under `backend/alembic/versions/` and `backend/app/models/`. No new top-level or app layers (no api/, services/, db/repositories/ changes).

## Complexity Tracking

No constitution violations. Table left empty.
