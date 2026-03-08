# Logical Data Model

```
Tenants
 ├── Users
 ├── UserGroups
 ├── Roles
 └── ModulePermissions
```

---

## 2 Core Entities

### TENANT

| # | Column | Type | Notes |
|---|--------|------|-------|
| 1 | TenantId | UUID (PK) | UNIQUE, System generated |
| 2 | TenantName | VARCHAR(150) | UNIQUE, NOT NULL |
| 3 | TenantCode | VARCHAR(50) | UNIQUE, System generated |
| 4 | Description | TEXT | Optional |
| 5 | SubscriptionPlan | VARCHAR(50) | Basic / Pro / Enterprise |
| 6 | Timezone | VARCHAR(100) | Default 'UTC' |
| 7 | PrimaryContactName | VARCHAR(150) | NOT NULL |
| 8 | PrimaryContactEmail | VARCHAR(150) | NOT NULL |
| 9 | PrimaryContactPhone | VARCHAR(30) | NOT NULL |
| 10 | SecondaryContactName | VARCHAR(150) | Optional |
| 11 | SecondaryContactEmail | VARCHAR(150) | Optional |
| 12 | SecondaryContactPhone | VARCHAR(30) | Optional |
| 13 | IsActive | BOOLEAN | Default TRUE |
| 14 | CreatedAt | TIMESTAMP | UTC |
| 15 | CreatedBy | UUID (FK) | FK → Users.UserId |
| 16 | UpdatedAt | TIMESTAMP | UTC |
| 17 | UpdatedBy | UUID (FK) | FK → Users.UserId |

**Indexes:**
- `PK_TenantId`
- `UQ_TenantName`
- `UQ_TenantCode`
- `IDX_IsActive`

---

### USERS

| # | Column | Type | Constraints |
|---|--------|------|-------------|
| 1 | UserId | UUID | PK |
| 2 | OktaUserId | VARCHAR(150) | UNIQUE, NULL allowed (for system user only) |
| 3 | AuthProvider | VARCHAR(50) | NOT NULL DEFAULT 'LOCAL' |
| 4 | Email | VARCHAR(255) | NOT NULL, UNIQUE |
| 5 | PasswordHash | VARCHAR(255) | NOT NULL |
| 6 | PasswordSalt | VARCHAR(255) | NOT NULL |
| 7 | FirstName | VARCHAR(100) | NOT NULL |
| 8 | LastName | VARCHAR(100) | NULL |
| 9 | JobTitle | VARCHAR(150) | NULL |
| 10 | PhoneNumber | VARCHAR(30) | NULL |
| 11 | StreetAddress | VARCHAR(255) | NULL |
| 12 | City | VARCHAR(100) | NULL |
| 13 | State | VARCHAR(100) | NULL |
| 14 | Country | VARCHAR(100) | NULL |
| 15 | PostalCode | VARCHAR(20) | NULL |
| 16 | IsEmailVerified | BOOLEAN | NOT NULL DEFAULT FALSE |
| 17 | FailedLoginAttempts | INT | NOT NULL DEFAULT 0 |
| 18 | IsLocked | BOOLEAN | NOT NULL DEFAULT FALSE |
| 19 | LockoutUntil | TIMESTAMP | NULL |
| 20 | IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| 21 | IsSystemUser | BOOLEAN | NOT NULL DEFAULT FALSE |
| 22 | LastLoginAt | TIMESTAMP | NULL |
| 23 | PasswordUpdatedAt | TIMESTAMP | NULL |
| 24 | CreatedAt | TIMESTAMP | NOT NULL |
| 25 | CreatedBy | UUID | FK → Users.UserId (NULL allowed for bootstrap) |
| 26 | UpdatedAt | TIMESTAMP | NULL |
| 27 | UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_UserId`
- `UQ_Email`
- `UQ_OktaUserId` — `CREATE UNIQUE INDEX uq_okta_user_id ON users (okta_user_id) WHERE okta_user_id IS NOT NULL;` CHANGED FROM UNCONDITIONAL — prevents false conflicts on multiple NULL values while still enforcing uniqueness when populated.
- `IDX_IsActive`
- `IDX_IsSystemUser`
- `IDX_LastLoginAt`

---

## 2 Tenant-level Entities

### USER GROUPS

| # | Column | Type | Constraints |
|---|--------|------|-------------|
| 1 | UserGroupId | UUID | PK |
| 2 | TenantId | UUID | NOT NULL, FK → Tenants.TenantId |
| 3 | GroupName | VARCHAR(150) | NOT NULL, UNIQUE: (TenantId, GroupName) |
| 4 | Description | TEXT | NULL |
| 5 | IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| 6 | CreatedAt | TIMESTAMP | NOT NULL |
| 7 | CreatedBy | UUID | FK → Users.UserId |
| 8 | UpdatedAt | TIMESTAMP | NULL |
| 9 | UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_UserGroupId`
- `UQ_TenantId_GroupName`
- `IDX_TenantId`
- `IDX_IsActive`

---

### ROLES

| # | Column | Type | Constraints |
|---|--------|------|-------------|
| 1 | RoleId | UUID | PK |
| 2 | TenantId | UUID | NOT NULL, FK → Tenants.TenantId |
| 3 | RoleName | VARCHAR(150) | NOT NULL; UNIQUE (TenantId, RoleName) |
| 4 | Description | TEXT | NULL |
| 5 | IsSystemRole | BOOLEAN | NOT NULL DEFAULT FALSE |
| 6 | IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| 7 | CreatedAt | TIMESTAMP | NOT NULL |
| 8 | CreatedBy | UUID | FK → Users.UserId |
| 9 | UpdatedAt | TIMESTAMP | NULL |
| 10 | UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_RoleId`
- `UQ_TenantId_RoleName`
- `IDX_TenantId`
- `IDX_IsActive`
- `IDX_IsSystemRole`

---

## 1 Permission Master

### MODULE PERMISSIONS

| # | Column | Type | Constraints / Notes |
|---|--------|------|---------------------|
| 1 | ModulePermissionId | UUID | PK |
| 2 | ModuleName | VARCHAR(100) | NOT NULL, ex: USER; UNIQUE (ModuleName, PermissionName) |
| 3 | PermissionName | VARCHAR(50) | NOT NULL, ex: CREATE |
| 4 | PermissionKey | VARCHAR(150) | UNIQUE, NOT NULL (e.g., USER_CREATE, TENANT_VIEW) |
| 5 | Description | TEXT | Optional |
| 6 | IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| 7 | CreatedAt | TIMESTAMP | NOT NULL (UTC) |
| 8 | CreatedBy | UUID | FK → Users.UserId |
| 9 | UpdatedAt | TIMESTAMP | NULL |
| 10 | UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_ModulePermissionId`
- `UQ_PermissionKey`
- `UQ_ModuleName_PermissionName`
- `IDX_ModuleName`
- `IDX_IsActive`

---

## 4 Mapping Tables

### TENANT USERS

| Column | Type | Constraints |
|--------|------|-------------|
| TenantUserId | UUID | PK |
| TenantId | UUID | NOT NULL, FK → TenantId |
| UserId | UUID | NOT NULL, FK → UserId |
| IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| CreatedAt | TIMESTAMP | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_TenantUserId`
- `UQ_TenantId_UserId`
- `IDX_TenantId`
- `IDX_UserId`
- `IDX_IsActive`

---

### USER GROUP USERS

| Column | Type | Constraints |
|--------|------|-------------|
| UserGroupUserId | UUID | PK |
| UserGroupId | UUID | NOT NULL, FK → UserGroupId |
| UserId | UUID | NOT NULL, FK → Users.UserId |
| IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| CreatedAt | TIMESTAMP | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_UserGroupUserId`
- `UQ_UserGroupId_UserId`
- `IDX_UserGroupId`
- `IDX_UserId`
- `IDX_IsActive`

---

### GROUP ROLES

| Column | Type | Constraints |
|--------|------|-------------|
| GroupRoleId | UUID | PK |
| UserGroupId | UUID | NOT NULL, FK → UserGroupId |
| RoleId | UUID | NOT NULL, FK → Roles.RoleId |
| IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| CreatedAt | TIMESTAMP | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

**Constraints:**
- UNIQUE (UserGroupId, RoleId)

**Indexes:**
- `PK_GroupRoleId`
- `UQ_UserGroupId_RoleId`
- `IDX_UserGroupId`
- `IDX_RoleId`
- `IDX_IsActive`

---

### ROLE MODULE PERMISSIONS

| Column | Type | Constraints |
|--------|------|-------------|
| RoleModulePermissionId | UUID | PK |
| RoleId | UUID | NOT NULL, FK → Roles.RoleId |
| ModulePermissionId | UUID | NOT NULL, FK → ModulePermissionId |
| IsActive | BOOLEAN | NOT NULL DEFAULT TRUE |
| CreatedAt | TIMESTAMP | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

**Indexes:**
- `PK_RoleModulePermissionId`
- `UQ_RoleId_ModulePermissionId`
- `IDX_RoleId`
- `IDX_ModulePermissionId`
- `IDX_IsActive`

---

## 1 Preference Table

### USER PREFERENCES

| Column | Type | Constraints |
|--------|------|-------------|
| UserId | UUID | PK, FK → Users.UserId |
| EmailNotificationsEnabled | BOOLEAN | NOT NULL DEFAULT TRUE |
| SmsNotificationsEnabled | BOOLEAN | NOT NULL DEFAULT FALSE |
| Timezone | VARCHAR(100) | NOT NULL DEFAULT 'UTC' |
| TemperatureUnit | VARCHAR(10) | NOT NULL DEFAULT 'C' |
| VibrationUnit | VARCHAR(20) | NOT NULL DEFAULT 'mm/s' |
| PressureUnit | VARCHAR(20) | NOT NULL DEFAULT 'bar' |
| VolumeUnit | VARCHAR(20) | NOT NULL DEFAULT 'L' |
| CreatedAt | TIMESTAMP | NOT NULL |
| CreatedBy | UUID | FK → Users.UserId |
| UpdatedAt | TIMESTAMP | NULL |
| UpdatedBy | UUID | FK → Users.UserId |

---

## AUDIT LOG Table

| Column | Type | Constraints |
|--------|------|-------------|
| AuditId | UUID | PK |
| ActionType | VARCHAR(50) | NOT NULL |
| EntityName | VARCHAR(100) | NOT NULL |
| EntityId | UUID | NOT NULL |
| OldValue | JSONB | NULL |
| NewValue | JSONB | NULL |
| ChangedAt | TIMESTAMP | NOT NULL, UTC server timestamp |
| ChangedBy | UUID (FK) | NOT NULL, FK → Users.UserId |
| TenantId | UUID | NULL, FK → Tenants.TenantId |

**Indexes:**
- `PK_AuditId`
- `IDX_EntityName_EntityId`
- `IDX_EntityId`
- `IDX_ActionType`
- `IDX_TenantId`
- `IDX_EntityName`
- `IDX_ChangedAt`
- `IDX_ChangedBy`

---

## ActionType — Complete Enum

The ActionType column stores a string enum value that encodes both the action category and the entity context.

Audit entries must be generated for the following operations within the User Management module.

**Tenant Events**
- Tenant creation
- Tenant information update
- Tenant activation
- Tenant deactivation

**User Events**
- User creation
- User profile update
- User activation
- User deactivation
- User login
- User logout
- User password change

**User Group Events**
- User group creation
- User group update
- User group activation
- User group deactivation

**User Group Membership Events**
- User added to user group
- User removed from user group

**Role Events**
- Role creation
- Role update
- Role activation
- Role deactivation

**Role Permission Events**
- Permission assigned to role
- Permission removed from role

**Permission Management Events (System/Tenant Admin Only)**
- Permission creation
- Permission activation
- Permission deactivation
- Permission metadata update

### Canonical ActionType Values

| Event | Canonical ActionType Value |
|-------|---------------------------|
| Tenant creation | `TENANT_CREATE` |
| Tenant update | `TENANT_UPDATE` |
| Tenant activation | `TENANT_ACTIVATE` |
| Tenant deactivation | `TENANT_DEACTIVATE` |
| User creation | `USER_CREATE` |
| User update | `USER_UPDATE` |
| User activation | `USER_ACTIVATE` |
| User deactivation | `USER_DEACTIVATE` |
| User login | `USER_LOGIN` |
| User logout | `USER_LOGOUT` |
| User password change | `USER_PASSWORD_CHANGE` |
| User group creation | `GROUP_CREATE` |
| User group update | `GROUP_UPDATE` |
| User group activation | `GROUP_ACTIVATE` |
| User group deactivation | `GROUP_DEACTIVATE` |
| User added to group | `GROUP_MEMBER_ADDED` |
| User removed from group | `GROUP_MEMBER_REMOVED` |
| Role creation | `ROLE_CREATE` |
| Role update | `ROLE_UPDATE` |
| Role activation | `ROLE_ACTIVATE` |
| Role deactivation | `ROLE_DEACTIVATE` |
| Permission assigned to role | `ROLE_PERMISSION_ASSIGN` |
| Permission removed from role | `ROLE_PERMISSION_REMOVE` |
| Permission creation | `PERMISSION_CREATE` |
| Permission update | `PERMISSION_UPDATE` |
| Permission activation | `PERMISSION_ACTIVATE` |
| Permission deactivation | `PERMISSION_DEACTIVATE` |

---

## REFRESH_TOKENS Table

| Column | Type | Constraints |
|--------|------|-------------|
| RefreshTokenId | UUID | PK |
| UserId | UUID | FK → Users.UserId |
| TokenHash | VARCHAR(255) | SHA-256 hash of the token, never plaintext |
| ExpiresAt | TIMESTAMP | UTC |
| IsRevoked | BOOLEAN | Default FALSE |
| CreatedAt | TIMESTAMP | UTC |
| RevokedAt | TIMESTAMP | NULL until revoked |

**Indexes:**
- `PK_RefreshTokenId`
- `IDX_UserId` — fast lookup of all tokens per user
- `IDX_TokenHash` — used on every refresh/logout request to validate the token
- `IDX_IsRevoked` — filter active tokens efficiently
- `IDX_ExpiresAt` — supports cleanup of expired tokens
