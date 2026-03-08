# Research: Phase 2 Schema and ORM Alignment

**Feature**: 005-schema-ldm-alignment  
**Phase 0 output**: Resolve technical decisions and document rationale.

## 1. Index naming in PostgreSQL (audit_log, refresh_tokens)

**Decision**: Use lowercase snake_case index names with an `idx_` prefix and table name where needed, consistent with existing migrations 006 and 007 (e.g. `idx_audit_log_entity_name_entity_id`, `idx_audit_log_changed_at`).

**Rationale**: Existing codebase already uses this convention. LDM uses logical names (e.g. IDX_EntityId); the implementation maps them to concrete names (e.g. `idx_audit_log_entity_id`) so that (a) names are unique per table, (b) PostgreSQL gets valid identifiers, (c) downgrade can drop by the same name.

**Alternatives considered**: Using LDM names verbatim (IDX_EntityId) — rejected because other migrations use idx_* and mixing styles would be inconsistent. Using schema-qualified names only — not required for single-schema setup.

---

## 2. Source of truth for column and constraint definitions

**Decision**: LDM (`ref_docs/Logical_Data_Model.md`) and FRD (`ref_docs/CMMS_User_Management_FRD.md`) are the sole source of truth for table columns, types, defaults, and index lists. Phase plan `ref_docs/prompts phase wise/02b-phase-2b-ldm-frd-alignment-migrations.md` provides the concrete mapping (snake_case column names, FK targets).

**Rationale**: Spec and constitution require alignment with LDM/FRD; the phase document was written to close the gap between LDM and existing migrations 001–007.

**Alternatives considered**: Deriving schema from ORM only — rejected because the feature is to align DB with LDM first, then ORM to DB. Autogenerate from current ORM — rejected because current ORM has the old audit_log_id and non-canonical enums; migrations must be hand-authored for 008 and new tables for 009/010.

---

## 3. ActionType enum: application-only change

**Decision**: Replace the `ActionType` enum in `backend/app/models/enums.py` with the canonical string values from the LDM/FRD. No database migration for `action_type` — the column remains `VARCHAR(50)`; no DB-level enum type.

**Rationale**: LDM and FRD define action_type as string values; no audit rows exist yet, so no data migration. Application code (Phase 3+) will write these strings; enum in Python ensures type safety and single definition.

**Alternatives considered**: Adding a PostgreSQL CHECK constraint for allowed values — rejected for this feature to keep scope to schema/ORM only; can be added later if desired. Keeping old enum values and mapping in a service — rejected because spec requires canonical values and no legacy spellings.

---

## 4. Timestamp and timezone handling

**Decision**: Follow the same timestamp pattern as existing migrations 001–007. Use `sa.DateTime()` (do not use `timezone=True`). For NOT NULL timestamp columns that are set at insert time (e.g. created_at), use `server_default=sa.func.now()`. For nullable timestamp columns (e.g. updated_at, revoked_at), use `sa.DateTime(), nullable=True` with no server default. UTC semantics are the responsibility of the application and server (e.g. ensure server timezone is UTC or that application code writes UTC); the schema stays consistent with 001–007 so all migrations behave the same.

**Rationale**: Migrations 001–007 use `sa.DateTime()` and `server_default=sa.func.now()` for created_at/changed_at (see e.g. backend/alembic/versions/006_create_mapping_tables.py, 007_create_audit_log.py). Introducing `sa.DateTime(timezone=True)` or PostgreSQL `timestamptz` only in 008/009/010 would create type and convention drift. Aligning with the existing pattern avoids surprises and keeps upgrade/downgrade and ORM behavior consistent.

**Alternatives considered**: Using `sa.DateTime(timezone=True)` (timestamptz) — rejected for this feature so new tables match existing migrations; can be revisited in a future schema-wide change. Storing only date — not applicable for audit/changed_at/expires_at.

---

## 5. refresh_tokens.token_hash and security

**Decision**: Column `token_hash` VARCHAR(255) stores only a SHA-256 hash of the refresh token. Never store the plaintext token in the database. Model docstring and migration comment must state this. Hashing and comparison are implemented in Phase 3 (auth); this feature only provides the schema and ORM.

**Rationale**: FRD and LDM require token hash only; SOC 2 and Principle VIII require no secrets in storage. SHA-256 is sufficient for token lookup and revocation checks.

**Alternatives considered**: Storing encrypted token — rejected; hash is preferred for non-reversible storage. Longer hash column — 255 chars is sufficient for hex-encoded SHA-256 (64 chars).
