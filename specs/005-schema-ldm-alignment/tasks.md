# Tasks: Phase 2 Schema and ORM Alignment with LDM and FRD

**Input**: Design documents from `specs/005-schema-ldm-alignment/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/migrations-008-010.md, quickstart.md

**Tests**: No dedicated test tasks; verification is via quickstart (T011). Spec and plan call for upgrade/downgrade and ORM import checks only.

**Organization**: Tasks grouped by user story (US1–US4) for independent implementation and validation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on other tasks in same phase)
- **[Story]**: User story (US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/alembic/versions/`, `backend/app/models/` (per plan.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify environment and design docs before implementing migrations and models.

- [x] T001 Verify backend environment and design docs: confirm migrations 001–007 exist in backend/alembic/versions/, backend runs (e.g. `uv run fastapi dev` or Docker), and specs/005-schema-ldm-alignment/ contains plan.md, data-model.md, contracts/migrations-008-010.md, quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Ensure Alembic chain is ready so new migrations can be appended.

**⚠️ CRITICAL**: Migration 008 must revise 007_audit_log; 009 must revise 008; 010 must revise 009.

- [x] T002 Confirm Alembic revision chain: in backend/alembic/versions/ the head is 007_audit_log (revises 006_mapping_tables); no branch_labels or depends_on blocking; ready to add 008_fix_audit_log with down_revision="007_audit_log"

**Checkpoint**: Foundation ready — user story implementation can begin

---

## Phase 3: User Story 1 — Audit Log Schema Correctness (Priority: P1) 🎯 MVP

**Goal**: audit_log table uses LDM primary key name (audit_id) and has three new indexes (entity_id, action_type, tenant_id); ORM field renamed to match. Reversible downgrade.

**Independent Test**: Run `alembic upgrade head` then inspect audit_log: column audit_id present; indexes idx_audit_log_entity_id, idx_audit_log_action_type, idx_audit_log_tenant_id present. Run `alembic downgrade -1`: column renamed back to audit_log_id, three indexes dropped. Re-upgrade. Import AuditLog and assert hasattr(AuditLog, 'audit_id').

### Implementation for User Story 1

- [x] T003 [US1] Create migration 008_fix_audit_log in backend/alembic/versions/008_fix_audit_log.py: revision="008_fix_audit_log", down_revision="007_audit_log". Upgrade: op.alter_column rename audit_log.audit_log_id→audit_id; op.create_index idx_audit_log_entity_id on entity_id; op.create_index idx_audit_log_action_type on action_type; op.create_index idx_audit_log_tenant_id on tenant_id. Downgrade: op.drop_index idx_audit_log_tenant_id, idx_audit_log_action_type, idx_audit_log_entity_id; op.alter_column rename audit_id→audit_log_id. Follow contracts/migrations-008-010.md and data-model.md.
- [x] T004 [US1] Update AuditLog model in backend/app/models/audit_log.py: rename field audit_log_id to audit_id (primary_key=True, same type and FKs); keep __tablename__="audit_log". Ensure no references to audit_log_id remain in this file.

**Checkpoint**: User Story 1 complete — audit log schema and ORM aligned; migration 008 applies and downgrades cleanly

---

## Phase 4: User Story 2 — Refresh Token Storage Available (Priority: P1)

**Goal**: refresh_tokens table exists with 7 columns and 4 indexes per LDM; RefreshToken SQLModel added and matches table. Reversible downgrade.

**Independent Test**: Run `alembic upgrade head`; table refresh_tokens exists with refresh_token_id, user_id, token_hash, expires_at, is_revoked, created_at, revoked_at and indexes idx_refresh_tokens_user_id, idx_refresh_tokens_token_hash, idx_refresh_tokens_is_revoked, idx_refresh_tokens_expires_at. Downgrade -1 drops table. Re-upgrade. Import RefreshToken from app.models.

### Implementation for User Story 2

- [x] T005 [P] [US2] Create migration 009_create_refresh_tokens in backend/alembic/versions/009_create_refresh_tokens.py: revision="009_create_refresh_tokens", down_revision="008_fix_audit_log". Upgrade: op.create_table refresh_tokens with columns refresh_token_id (UUID PK), user_id (UUID NOT NULL FK users.user_id), token_hash VARCHAR(255) NOT NULL, expires_at sa.DateTime() NOT NULL (no server default; app sets), is_revoked BOOLEAN NOT NULL DEFAULT FALSE, created_at sa.DateTime() NOT NULL server_default=sa.func.now(), revoked_at sa.DateTime() NULL; create indexes idx_refresh_tokens_user_id, idx_refresh_tokens_token_hash, idx_refresh_tokens_is_revoked, idx_refresh_tokens_expires_at. Use sa.DateTime() (no timezone=True) to match existing migrations 006/007. Downgrade: op.drop_table("refresh_tokens"). Use data-model.md and contracts/migrations-008-010.md.
- [x] T006 [P] [US2] Create RefreshToken model in backend/app/models/refresh_token.py: SQLModel table=True, __tablename__="refresh_tokens"; fields refresh_token_id (UUID PK), user_id (UUID FK users.user_id), token_hash (str max 255), expires_at (datetime), is_revoked (bool default False), created_at (datetime), revoked_at (Optional[datetime]). Add module docstring: token_hash stores SHA-256 hash only and must never contain the plaintext token.

**Checkpoint**: User Story 2 complete — refresh_tokens table and RefreshToken model in place

---

## Phase 5: User Story 3 — User Preferences Table Available (Priority: P2)

**Goal**: user_preferences table exists with 12 columns per LDM (PK only, no extra indexes); UserPreferences SQLModel added. Reversible downgrade.

**Independent Test**: Run `alembic upgrade head`; table user_preferences exists with user_id (PK), email_notifications_enabled, sms_notifications_enabled, timezone, temperature_unit, vibration_unit, pressure_unit, volume_unit, created_at, created_by, updated_at, updated_by. Downgrade -1 drops table. Re-upgrade. Import UserPreferences from app.models.

### Implementation for User Story 3

- [x] T007 [P] [US3] Create migration 010_create_user_preferences in backend/alembic/versions/010_create_user_preferences.py: revision="010_create_user_preferences", down_revision="009_create_refresh_tokens". Upgrade: op.create_table user_preferences with user_id (UUID PK FK users.user_id), email_notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE, sms_notifications_enabled BOOLEAN NOT NULL DEFAULT FALSE, timezone VARCHAR(100) NOT NULL DEFAULT 'UTC', temperature_unit VARCHAR(10) NOT NULL DEFAULT 'C', vibration_unit VARCHAR(20) NOT NULL DEFAULT 'mm/s', pressure_unit VARCHAR(20) NOT NULL DEFAULT 'bar', volume_unit VARCHAR(20) NOT NULL DEFAULT 'L', created_at sa.DateTime() NOT NULL server_default=sa.func.now(), created_by UUID FK users.user_id, updated_at sa.DateTime() NULL, updated_by UUID FK users.user_id. Use sa.DateTime() (no timezone=True) to match existing migrations 006/007. No indexes beyond PK. Downgrade: op.drop_table("user_preferences"). Use data-model.md and contracts/migrations-008-010.md.
- [x] T008 [P] [US3] Create UserPreferences model in backend/app/models/user_preferences.py: SQLModel table=True, __tablename__="user_preferences"; fields matching migration 010 (user_id PK, email_notifications_enabled, sms_notifications_enabled, timezone, temperature_unit, vibration_unit, pressure_unit, volume_unit, created_at, created_by, updated_at, updated_by). Add module docstring: schema is frozen; no API or business logic in this release (FRD §2.3).

**Checkpoint**: User Story 3 complete — user_preferences table and UserPreferences model in place

---

## Phase 6: User Story 4 — Canonical Audit Action Type Values (Priority: P1)

**Goal**: ActionType enum in enums.py uses exactly the canonical string values from LDM/FRD; USER_PASSWORD_CHANGE added; all old spellings (e.g. TENANT_CREATED, MEMBER_ADDED, PERMISSION_ASSIGNED) removed.

**Independent Test**: From app.models.enums import ActionType; assert ActionType.USER_PASSWORD_CHANGE.value == "USER_PASSWORD_CHANGE"; assert ActionType.TENANT_CREATE.value == "TENANT_CREATE"; no attribute TENANT_CREATED or MEMBER_ADDED or PERMISSION_ASSIGNED. Compare full list to data-model.md §4.

### Implementation for User Story 4

- [x] T009 [P] [US4] Replace ActionType enum in backend/app/models/enums.py with canonical values from data-model.md §4: TENANT_CREATE, TENANT_UPDATE, TENANT_ACTIVATE, TENANT_DEACTIVATE; USER_CREATE, USER_UPDATE, USER_ACTIVATE, USER_DEACTIVATE, USER_LOGIN, USER_LOGOUT, USER_PASSWORD_CHANGE; GROUP_CREATE, GROUP_UPDATE, GROUP_ACTIVATE, GROUP_DEACTIVATE, GROUP_MEMBER_ADDED, GROUP_MEMBER_REMOVED; ROLE_CREATE, ROLE_UPDATE, ROLE_ACTIVATE, ROLE_DEACTIVATE; ROLE_PERMISSION_ASSIGN, ROLE_PERMISSION_REMOVE; PERMISSION_CREATE, PERMISSION_UPDATE, PERMISSION_ACTIVATE, PERMISSION_DEACTIVATE. Remove TENANT_CREATED, TENANT_UPDATED, USER_GROUP_*, MEMBER_ADDED, MEMBER_REMOVED, ROLE_CREATED, PERMISSION_ASSIGNED, PERMISSION_REVOKED and any other legacy spellings. Keep EntityName enum unchanged.

**Checkpoint**: User Story 4 complete — ActionType is canonical; no legacy values

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Export new models and run full verification per quickstart.

- [x] T010 Update backend/app/models/__init__.py: add `from app.models.refresh_token import RefreshToken` and `from app.models.user_preferences import UserPreferences`; add "RefreshToken" and "UserPreferences" to __all__. Preserve existing imports and __all__ order/style.
- [x] T011 Run full migration and ORM verification per specs/005-schema-ldm-alignment/quickstart.md: (1) alembic upgrade head — migrations 008, 009, 010 apply; (2) verify audit_log has audit_id and three new indexes, refresh_tokens and user_preferences exist with correct columns/indexes; (3) alembic downgrade -3 — audit_log has audit_log_id again, refresh_tokens and user_preferences dropped; (4) alembic upgrade head to restore; (5) python -c "from app.models import AuditLog, RefreshToken, UserPreferences, ActionType; assert hasattr(AuditLog,'audit_id'); assert ActionType.USER_PASSWORD_CHANGE.value=='USER_PASSWORD_CHANGE'; print('OK')". Run from backend/ (uv or Docker).

**Checkpoint**: Feature complete; all success criteria in spec and quickstart satisfied

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — run first.
- **Phase 2 (Foundational)**: Depends on Phase 1 — confirms chain before adding 008.
- **Phase 3 (US1)**: Depends on Phase 2 — T003 creates 008, T004 updates audit_log.py (T004 after T003).
- **Phase 4 (US2)**: Depends on Phase 2 — T005, T006 can run after Phase 2; independent of US1.
- **Phase 5 (US3)**: Depends on Phase 2 — T007, T008 can run after Phase 2; independent of US1/US2.
- **Phase 6 (US4)**: Depends on Phase 2 — T009 can run anytime after Phase 2; independent of migrations.
- **Phase 7 (Polish)**: T010 depends on T006 and T008 (models must exist). T011 depends on T001–T010.

### User Story Dependencies

- **US1**: After Phase 2 only. Delivers migration 008 + audit_log.py.
- **US2**: After Phase 2 only. Delivers migration 009 + refresh_token.py.
- **US3**: After Phase 2 only. Delivers migration 010 + user_preferences.py.
- **US4**: After Phase 2 only. Delivers enums.py; no migration.

Stories do not depend on each other; migrations 008→009→010 are ordered by revision chain, so apply in sequence (T003 then T005 then T007) if running migrations in one go. ORM and enum work (T004, T006, T008, T009) can be parallelized by file.

### Within Each User Story

- US1: T003 (migration 008) before T004 (ORM) so DB column name matches before code uses audit_id.
- US2: T005 and T006 can be done in either order (migration and model are independent files).
- US3: T007 and T008 can be done in either order.
- US4: T009 is single-task.

### Parallel Opportunities

- After Phase 2: T003, T005, T007, T009 can be started in parallel (four different files). T004 after T003; T006, T008 anytime.
- T005, T006, T007, T008, T009 are all [P] — different files, no cross-task edits.
- T010 must wait for T006 and T008. T011 must wait for all.

---

## Parallel Example: After Phase 2

```bash
# Option A: Implement one story at a time (recommended for single developer)
# Do T003 → T004 (US1), then T005 → T006 (US2), then T007 → T008 (US3), then T009 (US4), then T010 → T011.

# Option B: Migrations first, then ORM (two batches)
# Batch 1: T003, T005, T007 (migrations 008, 009, 010)
# Batch 2: T004, T006, T008, T009 (audit_log.py, refresh_token.py, user_preferences.py, enums.py)
# Then T010, T011.
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (T001)
2. Complete Phase 2: Foundational (T002)
3. Complete Phase 3: User Story 1 (T003, T004)
4. **STOP and VALIDATE**: Run `alembic upgrade head`, verify audit_log.audit_id and indexes; run `alembic downgrade -1` and re-upgrade; confirm `from app.models import AuditLog` and `hasattr(AuditLog, 'audit_id')`
5. Proceed to US2, US3, US4 and Polish, or deploy this increment

### Incremental Delivery

1. Setup + Foundational → T001, T002
2. Add US1 (T003, T004) → Validate audit log schema and ORM
3. Add US2 (T005, T006) → Validate refresh_tokens table and RefreshToken model
4. Add US3 (T007, T008) → Validate user_preferences table and UserPreferences model
5. Add US4 (T009) → Validate ActionType canonical values
6. Polish (T010, T011) → Exports and full quickstart verification

### Parallel Team Strategy

- Developer A: T003, T004 (US1)
- Developer B: T005, T006 (US2)
- Developer C: T007, T008 (US3)
- Developer D: T009 (US4)  
Then one person runs T010, T011 after all model files exist.

---

## Notes

- [P] tasks = different files, safe to implement in parallel.
- [Story] label maps each task to spec user stories for traceability.
- Each user story is independently testable via its Independent Test and quickstart.
- Commit after each task or after each user story checkpoint.
- Reference: data-model.md for column/types; contracts/migrations-008-010.md for upgrade/downgrade steps; quickstart.md for verification commands.
