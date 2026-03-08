# Quickstart: 005-schema-ldm-alignment

**Branch**: `005-schema-ldm-alignment`  
**Prerequisites**: Phase 2 migrations 001–007 applied; backend can run (Docker or local uv).

## 1. Apply migrations

From repo root:

**Docker**:
```bash
docker compose up -d postgres
docker compose exec backend alembic upgrade head
```

**Local (uv)**:
```bash
cd backend
uv run alembic upgrade head
```

Expected: Migrations 008, 009, 010 apply without error. Final revision is 010.

## 2. Verify schema

**Option A — Adminer** (if using Docker with Adminer): Open Adminer, connect to PostgreSQL, inspect:

- `audit_log`: column `audit_id` (not `audit_log_id`); indexes `idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id` present.
- `refresh_tokens`: table exists; columns and indexes per [contracts/migrations-008-010.md](./contracts/migrations-008-010.md).
- `user_preferences`: table exists; 12 columns, PK only.

**Option B — psql**:
```bash
docker compose exec postgres psql -U postgres -d <dbname> -c "\d audit_log"
docker compose exec postgres psql -U postgres -d <dbname> -c "\d refresh_tokens"
docker compose exec postgres psql -U postgres -d <dbname> -c "\d user_preferences"
```

## 3. Verify downgrade

```bash
# Backend container or backend dir
alembic downgrade -3
```

Then: `audit_log` has `audit_log_id` again; `refresh_tokens` and `user_preferences` are dropped. Re-apply with `alembic upgrade head` to restore.

## 4. Verify ORM

From repo root (backend dir for uv):

```bash
cd backend
uv run python -c "
from app.models import AuditLog, RefreshToken, UserPreferences, ActionType
assert hasattr(AuditLog, 'audit_id'), 'AuditLog must have audit_id'
assert not hasattr(AuditLog, 'audit_log_id'), 'AuditLog must not have audit_log_id'
assert ActionType.USER_PASSWORD_CHANGE.value == 'USER_PASSWORD_CHANGE'
assert ActionType.TENANT_CREATE.value == 'TENANT_CREATE'
print('ORM checks OK')
"
```

## 5. Run tests

```bash
# Docker
docker compose exec backend uv run pytest -v

# Local
cd backend && uv run pytest -v
```

Existing tests should pass. New tests (if added by tasks) should cover migration upgrade/downgrade and model imports.

## 6. Reference

- **Spec**: [spec.md](./spec.md)  
- **Plan**: [plan.md](./plan.md)  
- **Data model**: [data-model.md](./data-model.md)  
- **Migration contract**: [contracts/migrations-008-010.md](./contracts/migrations-008-010.md)  
- **LDM**: `ref_docs/Logical_Data_Model.md`  
- **Phase plan**: `ref_docs/prompts phase wise/02b-phase-2b-ldm-frd-alignment-migrations.md`
