# Data Model: CMMS User Management — Data Layer

**Feature**: 002-db-migrations-auth-audit  
**Date**: 2026-03-06  
**Source**: [Logical_Data_Model.md](../../ref_docs/Logical_Data_Model.md), [CMMS_User_Management_FRD.md](../../ref_docs/CMMS_User_Management_FRD.md)

## Scope

This document defines the persistent entities, columns, indexes, and enums for the User Management data layer. USER_PREFERENCES is **out of scope** for this feature. All other LDM tables are in scope. PasswordHash and PasswordSalt on USERS are **nullable** per spec (internal JWT vs Okta-only).

## Table Creation Order (migrations)

1. **tenants**
2. **users** (CreatedBy nullable for bootstrap; FK to users deferred or self-referential)
3. **user_groups**
4. **roles**
5. **module_permissions**
6. **tenant_users**
7. **user_group_users**
8. **group_roles**
9. **role_module_permissions**
10. **audit_log**

## Core Entities

### tenants

| Column | Type | Constraints |
|--------|------|-------------|
| tenant_id | UUID | PK, default uuid4 |
| tenant_name | VARCHAR(150) | NOT NULL; unique case-insensitive (index on LOWER(tenant_name)) |
| tenant_code | VARCHAR(50) | NOT NULL; unique case-insensitive (index on LOWER(tenant_code)); system-generated |
| description | TEXT | NULL |
| subscription_plan | VARCHAR(50) | NULL; default 'Basic' |
| timezone | VARCHAR(100) | NULL; default 'UTC' |
| primary_contact_name | VARCHAR(150) | NOT NULL |
| primary_contact_email | VARCHAR(150) | NOT NULL |
| primary_contact_phone | VARCHAR(30) | NOT NULL |
| secondary_contact_name | VARCHAR(150) | NULL |
| secondary_contact_email | VARCHAR(150) | NULL |
| secondary_contact_phone | VARCHAR(30) | NULL |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL, UTC |
| created_by | UUID | NULL, FK → users.user_id |
| updated_at | TIMESTAMP | NULL, UTC |
| updated_by | UUID | NULL, FK → users.user_id |

**Indexes**: PK(tenant_id), UQ LOWER(tenant_name), UQ LOWER(tenant_code), IDX(is_active).

---

### users

| Column | Type | Constraints |
|--------|------|-------------|
| user_id | UUID | PK, default uuid4 |
| okta_user_id | VARCHAR(150) | NULL; partial unique index WHERE okta_user_id IS NOT NULL |
| auth_provider | VARCHAR(50) | NOT NULL default 'LOCAL' |
| email | VARCHAR(255) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NULL (nullable per spec for Okta-only) |
| password_salt | VARCHAR(255) | NULL |
| first_name | VARCHAR(100) | NOT NULL |
| last_name | VARCHAR(100) | NULL |
| job_title | VARCHAR(150) | NULL |
| phone_number | VARCHAR(30) | NULL |
| street_address | VARCHAR(255) | NULL |
| city | VARCHAR(100) | NULL |
| state | VARCHAR(100) | NULL |
| country | VARCHAR(100) | NULL |
| postal_code | VARCHAR(20) | NULL |
| is_email_verified | BOOLEAN | NOT NULL default FALSE |
| failed_login_attempts | INT | NOT NULL default 0 |
| is_locked | BOOLEAN | NOT NULL default FALSE |
| lockout_until | TIMESTAMP | NULL |
| is_active | BOOLEAN | NOT NULL default TRUE |
| is_system_user | BOOLEAN | NOT NULL default FALSE |
| last_login_at | TIMESTAMP | NULL |
| password_updated_at | TIMESTAMP | NULL |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | NULL, FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | NULL, FK → users.user_id |

**Indexes**: PK(user_id), UQ(email), UQ(okta_user_id) WHERE okta_user_id IS NOT NULL, IDX(is_active), IDX(is_system_user), IDX(last_login_at).

---

### user_groups

| Column | Type | Constraints |
|--------|------|-------------|
| user_group_id | UUID | PK |
| tenant_id | UUID | NOT NULL, FK → tenants.tenant_id |
| group_name | VARCHAR(150) | NOT NULL |
| description | TEXT | NULL |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (tenant_id, group_name). **Indexes**: PK, UQ(tenant_id, group_name), IDX(tenant_id), IDX(is_active).

---

### roles

| Column | Type | Constraints |
|--------|------|-------------|
| role_id | UUID | PK |
| tenant_id | UUID | NOT NULL, FK → tenants.tenant_id |
| role_name | VARCHAR(150) | NOT NULL |
| description | TEXT | NULL |
| is_system_role | BOOLEAN | NOT NULL default FALSE |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (tenant_id, role_name). **Indexes**: PK, UQ(tenant_id, role_name), IDX(tenant_id), IDX(is_active), IDX(is_system_role).

---

### module_permissions

| Column | Type | Constraints |
|--------|------|-------------|
| module_permission_id | UUID | PK |
| module_name | VARCHAR(100) | NOT NULL |
| permission_name | VARCHAR(50) | NOT NULL |
| permission_key | VARCHAR(150) | NOT NULL, UNIQUE |
| description | TEXT | NULL |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (module_name, permission_name). **Indexes**: PK, UQ(permission_key), UQ(module_name, permission_name), IDX(module_name), IDX(is_active).

---

## Mapping Tables

### tenant_users

| Column | Type | Constraints |
|--------|------|-------------|
| tenant_user_id | UUID | PK |
| tenant_id | UUID | NOT NULL, FK → tenants.tenant_id |
| user_id | UUID | NOT NULL, FK → users.user_id |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (tenant_id, user_id). **Indexes**: PK, UQ(tenant_id, user_id), IDX(tenant_id), IDX(user_id), IDX(is_active).

---

### user_group_users

| Column | Type | Constraints |
|--------|------|-------------|
| user_group_user_id | UUID | PK |
| user_group_id | UUID | NOT NULL, FK → user_groups.user_group_id |
| user_id | UUID | NOT NULL, FK → users.user_id |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (user_group_id, user_id). **Indexes**: PK, UQ(user_group_id, user_id), IDX(user_group_id), IDX(user_id), IDX(is_active).

---

### group_roles

| Column | Type | Constraints |
|--------|------|-------------|
| group_role_id | UUID | PK |
| user_group_id | UUID | NOT NULL, FK → user_groups.user_group_id |
| role_id | UUID | NOT NULL, FK → roles.role_id |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (user_group_id, role_id). **Indexes**: PK, UQ(user_group_id, role_id), IDX(user_group_id), IDX(role_id), IDX(is_active).

---

### role_module_permissions

| Column | Type | Constraints |
|--------|------|-------------|
| role_module_permission_id | UUID | PK |
| role_id | UUID | NOT NULL, FK → roles.role_id |
| module_permission_id | UUID | NOT NULL, FK → module_permissions.module_permission_id |
| is_active | BOOLEAN | NOT NULL default TRUE |
| created_at | TIMESTAMP | NOT NULL |
| created_by | UUID | FK → users.user_id |
| updated_at | TIMESTAMP | NULL |
| updated_by | UUID | FK → users.user_id |

**Unique**: (role_id, module_permission_id). **Indexes**: PK, UQ(role_id, module_permission_id), IDX(role_id), IDX(module_permission_id), IDX(is_active).

---

## Audit Log

### audit_log

| Column | Type | Constraints |
|--------|------|-------------|
| audit_log_id | UUID | PK |
| action_type | VARCHAR(50) | NOT NULL; store ActionType enum value as string |
| entity_name | VARCHAR(100) | NOT NULL; store EntityName enum value as string |
| entity_id | UUID | NOT NULL |
| old_value | JSONB | NULL |
| new_value | JSONB | NULL |
| changed_at | TIMESTAMP | NOT NULL, UTC |
| changed_by | UUID | NOT NULL, FK → users.user_id |
| tenant_id | UUID | NULL, FK → tenants.tenant_id |

**Rule**: OldValue and NewValue must **never** contain PasswordHash or other sensitive credentials. Document in code and module doc.

**Indexes**: PK(audit_log_id), IDX(entity_name, entity_id), IDX(entity_name), IDX(changed_at), IDX(changed_by). (LDM names IDX_CreatedAt but column is changed_at; index on changed_at for chronological queries.)

---

## Enums (Python and DB representation)

### ActionType (string values stored in audit_log.action_type)

- **Tenant**: TENANT_CREATED, TENANT_UPDATED, TENANT_ACTIVATED, TENANT_DEACTIVATED  
- **User**: USER_CREATED, USER_UPDATED, USER_ACTIVATED, USER_DEACTIVATED, USER_LOGIN, USER_LOGOUT  
- **User group**: USER_GROUP_CREATED, USER_GROUP_UPDATED, USER_GROUP_ACTIVATED, USER_GROUP_DEACTIVATED  
- **Membership**: MEMBER_ADDED, MEMBER_REMOVED  
- **Role**: ROLE_CREATED, ROLE_UPDATED, ROLE_ACTIVATED, ROLE_DEACTIVATED  
- **Role permission**: PERMISSION_ASSIGNED, PERMISSION_REVOKED  
- **Permission**: PERMISSION_CREATED, PERMISSION_ACTIVATED, PERMISSION_DEACTIVATED, PERMISSION_UPDATED  

### EntityName (string values stored in audit_log.entity_name)

- TENANT, USER, USER_GROUP, ROLE, MODULE_PERMISSION, ROLE_MODULE_PERMISSION  

---

## Seed Data (init_db)

- **One bootstrap tenant** (e.g. tenant_code `SYSTEM` or configurable); required for tenant-scoped role/group.
- **One System Admin role** (is_system_role=True) for that tenant; role_name e.g. `System Admin`.
- **One User Group** (e.g. group_name `System Admins`) for that tenant.
- **One System Admin user** (is_system_user=True); linked via tenant_users to bootstrap tenant, via user_group_users to the group; group_roles links group to System Admin role.
- **Minimal MODULE_PERMISSIONS** (per FRD): TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS; USER_VIEW, USER_CREATE, USER_UPDATE, USER_STATUS; GROUP_VIEW, GROUP_CREATE, GROUP_UPDATE, GROUP_STATUS; ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_STATUS. Module_name/permission_name derived from key (e.g. module_name=TENANT, permission_name=VIEW → permission_key=TENANT_VIEW).

All seed steps must be idempotent (get-or-create by unique key).
