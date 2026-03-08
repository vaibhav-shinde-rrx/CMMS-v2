# Manual Testing Guide: 005-schema-ldm-alignment

**Feature**: Phase 2 Schema and ORM Alignment with LDM and FRD  
**Branch**: `005-schema-ldm-alignment`

This guide walks through manual verification of migrations 008–010 and ORM changes after implementation.

---

## Prerequisites

- Docker and Docker Compose installed
- Repository at branch `005-schema-ldm-alignment` with all implementation tasks (T001–T011) completed
- No need for existing database data; migrations create or alter tables

---

## 1. Bring Up the Stack

From the repository root:

```powershell
docker compose up --build
```

**Expected**:

- PostgreSQL starts
- Backend (FastAPI) builds and starts; runs Alembic migrations on startup if configured, or run them manually (see below)
- Frontend builds and starts (if in compose)
- No build or runtime errors

If your stack does not run migrations automatically, in a **second terminal** run:

```powershell
docker compose exec backend python -m alembic upgrade head
```

**Expected**: Migrations 008, 009, 010 apply without errors. Output shows `Running upgrade 007_audit_log -> 008_fix_audit_log`, then `008_fix_audit_log -> 009_create_refresh_tokens`, then `009_create_refresh_tokens -> 010_create_user_preferences`.

---

## 2. Verify Migration 008 (audit_log)

### 2.1 Column rename and new indexes

Connect to PostgreSQL (e.g. via Adminer at the URL in your compose, or `docker compose exec`):

**Option A — Adminer**

- Open Adminer (e.g. http://localhost:8080 or port in `compose.override.yml`)
- Log in with your Postgres credentials
- Select the application database
- Open table `audit_log`

**Verify**:

1. **Primary key column** is named `audit_id` (not `audit_log_id`).
2. **Indexes** exist: `idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id` (in addition to existing indexes from 007).

**Option B — psql**

```powershell
docker compose exec postgres psql -U postgres -d <your_db_name> -c "\d audit_log"
```

Check that:

- Column list includes `audit_id` (no `audit_log_id`).
- Index list includes `idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id`.

---

## 3. Verify Migration 009 (refresh_tokens)

### 3.1 Table and columns

In Adminer or psql, open table `refresh_tokens`.

**Verify**:

- **Columns**: `refresh_token_id`, `user_id`, `token_hash`, `expires_at`, `is_revoked`, `created_at`, `revoked_at`.
- **Indexes**: `idx_refresh_tokens_user_id`, `idx_refresh_tokens_token_hash`, `idx_refresh_tokens_is_revoked`, `idx_refresh_tokens_expires_at`.

**psql**:

```powershell
docker compose exec postgres psql -U postgres -d <your_db_name> -c "\d refresh_tokens"
```

---

## 4. Verify Migration 010 (user_preferences)

### 4.1 Table and columns

Open table `user_preferences`.

**Verify**:

- **Columns**: `user_id`, `email_notifications_enabled`, `sms_notifications_enabled`, `timezone`, `temperature_unit`, `vibration_unit`, `pressure_unit`, `volume_unit`, `created_at`, `created_by`, `updated_at`, `updated_by`.
- **Primary key**: `user_id` only. No extra indexes.

**psql**:

```powershell
docker compose exec postgres psql -U postgres -d <your_db_name> -c "\d user_preferences"
```

---

## 5. Verify Downgrade (Reversibility)

From repo root:

```powershell
docker compose exec backend python -m alembic downgrade -3
```

**Expected**: Three downgrades run without error. Then:

1. **audit_log**: Column is again `audit_log_id`; indexes `idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id` are dropped.
2. **refresh_tokens**: Table is dropped.
3. **user_preferences**: Table is dropped.

Re-apply migrations:

```powershell
docker compose exec backend python -m alembic upgrade head
```

**Expected**: 008, 009, 010 apply again without error. Re-check steps 2–4 if desired.

---

## 6. Verify ORM (Python)

Run from repo root:

```powershell
docker compose exec backend python -c "from app.models import AuditLog, RefreshToken, UserPreferences, ActionType; assert hasattr(AuditLog, 'audit_id'); assert ActionType.USER_PASSWORD_CHANGE.value == 'USER_PASSWORD_CHANGE'; print('ORM checks OK')"
```

**Expected**: Output is `ORM checks OK` and no exception.

---

## 7. Backend Health (Optional)

If the backend exposes a health endpoint:

```powershell
curl -s http://localhost:8000/health
```

Or open http://localhost:8000/docs and confirm the API responds.

---

## 8. Checklist Summary

| # | Check | Pass |
|---|--------|------|
| 1 | `docker compose up --build` succeeds | [ ] |
| 2 | `alembic upgrade head` applies 008, 009, 010 | [ ] |
| 3 | `audit_log` has column `audit_id` and three new indexes | [ ] |
| 4 | `refresh_tokens` table exists with 7 columns and 4 indexes | [ ] |
| 5 | `user_preferences` table exists with 12 columns | [ ] |
| 6 | `alembic downgrade -3` runs cleanly | [ ] |
| 7 | `alembic upgrade head` restores schema | [ ] |
| 8 | ORM import and AuditLog/ActionType/RefreshToken/UserPreferences checks pass | [ ] |

---

## Troubleshooting

- **Migration fails with "relation already exists"**: Ensure you are not mixing manual schema changes with migrations; run `alembic downgrade -3` then `upgrade head` from a clean 007 state.
- **ImportError for RefreshToken or UserPreferences**: Ensure `backend/app/models/__init__.py` exports them and the container was rebuilt (`docker compose up --build`).
- **Column audit_log_id not found (downgrade)**: You may be on a DB that already had 008 applied; downgrade drops indexes then renames `audit_id` back to `audit_log_id`. If the column is already named `audit_log_id`, run upgrade first to get to 008, then downgrade.
