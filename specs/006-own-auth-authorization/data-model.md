# Data Model: Own Authentication and Authorization (006)

**Feature**: 006-own-auth-authorization  
**Date**: 2026-03-08  
**Source**: [spec.md](./spec.md), [Logical_Data_Model.md](../../ref_docs/Logical_Data_Model.md), [CMMS_User_Management_FRD.md](../../ref_docs/CMMS_User_Management_FRD.md)

## Scope

This feature **does not add new database tables**. It uses existing LDM tables: **users**, **refresh_tokens**, **audit_log**, **tenant_users**, **user_group_users**, **group_roles**, **roles**, **role_module_permissions**, **module_permissions**, **tenants**. This document describes how auth uses them and defines the **runtime** structures (CurrentUser, token claims).

## Persisted Entities (Existing)

### users

Used for: login (email + password_hash verification), lockout (failed_login_attempts, is_locked, lockout_until), last_login_at, password_updated_at, is_active. Primary tenant is derived via tenant_users + tenants (first active association).

| Auth-relevant columns | Use |
|------------------------|-----|
| user_id | JWT sub, audit EntityId |
| email | Login identifier, JWT claim |
| password_hash | bcrypt verify on login; never in audit/logs |
| failed_login_attempts | Increment on failed login; reset on success |
| is_locked, lockout_until | Enforce lockout; clear when lockout_until in past |
| last_login_at | Set on successful login |
| password_updated_at | Set on change-password |
| is_active | Reject login if false |
| is_system_user | JWT claim |

### refresh_tokens

Used for: refresh and logout. Token stored as SHA-256 hash in token_hash; plaintext never persisted.

| Column | Use |
|--------|-----|
| refresh_token_id | PK |
| user_id | Owner; revoke all for user on password change |
| token_hash | Lookup on refresh/logout (SHA-256 of client token) |
| expires_at | Reject if past |
| is_revoked, revoked_at | Rotation (set on use) or logout |

### audit_log

Used for: USER_LOGIN, USER_LOGIN_FAILED, USER_LOGOUT, USER_PASSWORD_CHANGE. OldValue/NewValue must **never** contain password or hash.

| Column | Use |
|--------|-----|
| action_type | Canonical ActionType (see below) |
| entity_name | USER |
| entity_id | user_id (when applicable) |
| old_value, new_value | Optional JSON; no credentials |
| changed_at, changed_by | Required; changed_by = acting user_id |
| tenant_id | Primary tenant of user when applicable |

**ActionType (auth)**  
- USER_LOGIN — successful login  
- USER_LOGIN_FAILED — failed attempt (no credentials in payload)  
- USER_LOGOUT — logout  
- USER_PASSWORD_CHANGE — password changed (no password/hash in old/new)

## Permission Resolution Chain

Effective permissions for a user are computed by walking:

1. **User** → tenant_users (active) + tenants (active) → tenant_id (primary = first active)
2. **User** → user_group_users (active) → user_groups (active) → group_roles (active) → roles (active) → role_module_permissions (active) → module_permissions (active) → **PermissionKey**

Result: set of permission keys (e.g. TENANT_VIEW, USER_CREATE). Used at login/refresh to fill JWT `permissions` claim and for require_permission checks.

## Runtime Structures (Not Persisted)

### CurrentUser

In-memory representation of the authenticated user for the request. Injected via FastAPI dependency.

| Field | Type | Source |
|-------|------|--------|
| user_id | UUID | JWT sub |
| email | str | JWT |
| tenant_id | UUID | JWT (primary tenant) |
| is_system_user | bool | JWT |
| permissions | list[str] | JWT (permission keys) |

Built from validated JWT claims; no DB read per request if permissions are in token.

### Access Token Claims (JWT)

| Claim | Type | Description |
|-------|------|-------------|
| sub | str (UUID) | user_id |
| email | str | User email |
| tenant_id | str (UUID) | Primary tenant |
| is_system_user | bool | System user flag |
| permissions | list[str] | Effective permission keys |
| exp | int | Expiry (Unix time) |
| iat | int | Issued at (Unix time) |
| iss | str | Optional issuer (config) |
| aud | str | Optional audience (config) |

### Token Response (Login / Refresh)

| Field | Type |
|-------|------|
| access_token | str |
| token_type | "bearer" |
| expires_in | int (seconds) |
| refresh_token | str (optional) |

## Validation Rules (from Spec)

- **Password complexity** (change-password and any future user create): min length 8; at least one uppercase, one lowercase, one number, one special character (FRD §5.0.5).
- **Lockout**: After N failed attempts (e.g. 5), set is_locked=true, lockout_until=now+M minutes (e.g. 15). When lockout_until is in the past, treat account as unlocked. On successful login, reset failed_login_attempts (and clear is_locked/lockout_until if applicable).
- **Audit**: ChangedBy and TenantId populated where applicable; EntityName USER; no password/hash in OldValue/NewValue.
