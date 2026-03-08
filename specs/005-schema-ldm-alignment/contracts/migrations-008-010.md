# Contract: Migrations 008, 009, 010

**Feature**: 005-schema-ldm-alignment  
**Consumers**: Implementers, tests, CI (alembic upgrade/downgrade).

This contract defines the exact schema effects of the three migrations. Verification (e.g. in tests or manual checks) should assert against these outcomes.

---

## Migration 008 — Fix audit_log

**Revision ID**: `008_fix_audit_log` (or equivalent per Alembic naming).  
**Revises**: `007_audit_log`.

### Upgrade

1. **Column rename**: `audit_log.audit_log_id` → `audit_log.audit_id`. No type or constraint change; primary key remains on this column.
2. **Create index** `idx_audit_log_entity_id` on `audit_log(entity_id)`.
3. **Create index** `idx_audit_log_action_type` on `audit_log(action_type)`.
4. **Create index** `idx_audit_log_tenant_id` on `audit_log(tenant_id)`.

### Downgrade

1. **Drop index** `idx_audit_log_tenant_id`.
2. **Drop index** `idx_audit_log_action_type`.
3. **Drop index** `idx_audit_log_entity_id`.
4. **Rename column**: `audit_log.audit_id` → `audit_log.audit_log_id`.

### Post-upgrade state

- Table `audit_log` has column `audit_id` (UUID, PK).
- Table `audit_log` has indexes: (existing from 007) `idx_audit_log_entity_name_entity_id`, `idx_audit_log_entity_name`, `idx_audit_log_changed_at`, `idx_audit_log_changed_by`; (new) `idx_audit_log_entity_id`, `idx_audit_log_action_type`, `idx_audit_log_tenant_id`.

---

## Migration 009 — Create refresh_tokens

**Revises**: migration 008.

### Upgrade

1. **Create table** `refresh_tokens` with columns:
   - `refresh_token_id` UUID PK
   - `user_id` UUID NOT NULL FK → users.user_id
   - `token_hash` VARCHAR(255) NOT NULL
   - `expires_at` TIMESTAMP NOT NULL
   - `is_revoked` BOOLEAN NOT NULL DEFAULT FALSE
   - `created_at` TIMESTAMP NOT NULL
   - `revoked_at` TIMESTAMP NULL
2. **Create index** `idx_refresh_tokens_user_id` on `refresh_tokens(user_id)`.
3. **Create index** `idx_refresh_tokens_token_hash` on `refresh_tokens(token_hash)`.
4. **Create index** `idx_refresh_tokens_is_revoked` on `refresh_tokens(is_revoked)`.
5. **Create index** `idx_refresh_tokens_expires_at` on `refresh_tokens(expires_at)`.

### Downgrade

1. **Drop table** `refresh_tokens`.

### Post-upgrade state

- Table `refresh_tokens` exists with 7 columns and 4 non-PK indexes as above.

---

## Migration 010 — Create user_preferences

**Revises**: migration 009.

### Upgrade

1. **Create table** `user_preferences` with columns:
   - `user_id` UUID PK FK → users.user_id
   - `email_notifications_enabled` BOOLEAN NOT NULL DEFAULT TRUE
   - `sms_notifications_enabled` BOOLEAN NOT NULL DEFAULT FALSE
   - `timezone` VARCHAR(100) NOT NULL DEFAULT 'UTC'
   - `temperature_unit` VARCHAR(10) NOT NULL DEFAULT 'C'
   - `vibration_unit` VARCHAR(20) NOT NULL DEFAULT 'mm/s'
   - `pressure_unit` VARCHAR(20) NOT NULL DEFAULT 'bar'
   - `volume_unit` VARCHAR(20) NOT NULL DEFAULT 'L'
   - `created_at` TIMESTAMP NOT NULL
   - `created_by` UUID FK → users.user_id
   - `updated_at` TIMESTAMP NULL
   - `updated_by` UUID FK → users.user_id

No additional indexes (PK only).

### Downgrade

1. **Drop table** `user_preferences`.

### Post-upgrade state

- Table `user_preferences` exists with 12 columns and no indexes other than the primary key.
