# Feature Specification: Phase 2 Schema and ORM Alignment with LDM and FRD

**Feature Branch**: `005-schema-ldm-alignment`  
**Created**: 2026-03-08  
**Status**: Draft  
**Input**: User description: "Align existing Phase 2 database schema and ORM layer with the updated Logical Data Model and FRD. Phase 2 migrations (001–007) are already applied. Schema corrections and missing tables only — no API routes, no auth logic, no business rules."

## Clarifications

### Session 2026-03-08

- Q: Make audit log migration 008 scope explicit (one rename + three indexes) and name indexes for verification (including IDX_TenantId). → A: Spec updated: User Story 1 and FR-002/003/004 now state one column rename plus three indexes by LDM names (IDX_EntityId, IDX_ActionType, IDX_TenantId).
- Q: FR-005 should include primary key and list all LDM indexes to avoid implementer confusion. → A: FR-005 now states primary key plus IDX_UserId, IDX_TokenHash, IDX_IsRevoked, IDX_ExpiresAt.
- Q: FR-006 should explicitly list created_by and updated_by, not only "audit fields". → A: FR-006 now lists created_at, created_by, updated_at, updated_by explicitly.
- Q: Success criteria should verify ORM layer (audit_id field, ActionType enum, RefreshToken/UserPreferences models). → A: SC-006, SC-007, SC-008 added for ORM verification.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Audit Log Schema Correctness (Priority: P1)

The system must support efficient audit log queries by tenant, by entity, and by action type so that administrators and compliance workflows can retrieve the right audit trail without scanning the full table. The audit log table must use the primary key and index names defined in the approved Logical Data Model.

**Why this priority**: Tenant-scoped audit queries and filtering by action type are required by the FRD for accountability and security. Incorrect column or index definitions block those queries or cause poor performance.

**Independent Test**: Verify that the corrective migration applies exactly one column rename (primary key column to the LDM name) and adds exactly three standalone indexes: entity id, action type, and tenant id (LDM: IDX_EntityId, IDX_ActionType, IDX_TenantId). Downgrade must reverse the rename and drop those three indexes only.

**Acceptance Scenarios**:

1. **Given** the audit log table exists from Phase 2, **When** the corrective migration is applied, **Then** the primary key column is renamed per the LDM (audit id) and the table has three new standalone indexes: on entity id (IDX_EntityId), on action type (IDX_ActionType), and on tenant id (IDX_TenantId).
2. **Given** the corrective migration was applied, **When** the migration is reversed (downgrade), **Then** the primary key column name is restored and the three added indexes (IDX_EntityId, IDX_ActionType, IDX_TenantId) are removed.

---

### User Story 2 - Refresh Token Storage Available (Priority: P1)

The system must provide persistent storage for refresh tokens (hashed, never plaintext) so that the authentication module can issue, validate, and revoke refresh tokens. Each token is tied to a user and has expiry and revocation state.

**Why this priority**: The FRD requires refresh token rotation and secure logout. Without the refresh_tokens table, the auth module cannot be implemented correctly.

**Independent Test**: Verify that a dedicated table exists for refresh tokens with columns for user reference, token hash, expiry, revocation state, and timestamps, and that the table can be created and dropped reversibly.

**Acceptance Scenarios**:

1. **Given** the database has users, **When** the refresh_tokens migration is applied, **Then** a table exists with the required columns and with primary key plus indexes per the LDM: IDX_UserId, IDX_TokenHash, IDX_IsRevoked, IDX_ExpiresAt.
2. **Given** the refresh_tokens table exists, **When** the migration is reversed, **Then** the table is dropped and the database is consistent.

---

### User Story 3 - User Preferences Table Available (Priority: P2)

The system must provide storage for per-user preferences (notifications, units, timezone) so that future user-profile or preference management can persist this data. The FRD explicitly defines this table as out of API scope for the current release but requires the schema to exist and be frozen.

**Why this priority**: The LDM and FRD list user preferences as part of the frozen data model; having the table in place avoids schema churn when the User Profile Management module is delivered.

**Independent Test**: Verify that a user_preferences table exists with one row per user and the required columns per the LDM: notification settings (email, SMS), units (temperature, vibration, pressure, volume), timezone, created_at, created_by, updated_at, updated_by, and that the table can be created and dropped reversibly.

**Acceptance Scenarios**:

1. **Given** the database has users, **When** the user_preferences migration is applied, **Then** a table exists with user id as primary key and columns for notification settings, units, timezone, created_at, created_by, updated_at, updated_by per the LDM.
2. **Given** the user_preferences table exists, **When** the migration is reversed, **Then** the table is dropped.

---

### User Story 4 - Canonical Audit Action Type Values (Priority: P1)

The system must record audit events using the canonical action type values defined in the FRD and LDM (e.g. TENANT_CREATE, USER_PASSWORD_CHANGE, ROLE_PERMISSION_ASSIGN) so that reporting, filtering, and compliance checks use a single consistent vocabulary. No audit rows have been written yet, so this is a definition-only change.

**Why this priority**: The auth module and future APIs will write audit entries; if action types are non-canonical, all downstream consumers (UI, reports, integrations) will be inconsistent or wrong.

**Independent Test**: Verify that the application’s definition of audit action types matches the canonical list in the LDM/FRD (including the new value for user password change) and that no legacy or alternate spellings remain.

**Acceptance Scenarios**:

1. **Given** the canonical action type list in the FRD/LDM, **When** the application model is inspected, **Then** every required action type (tenant, user, group, role, permission events) is present with the exact canonical string value.
2. **Given** the updated definition, **When** a new action type (e.g. user password change) was added in the FRD, **Then** that value is present in the application model.

---

### Edge Cases

- What happens when the audit log corrective migration is run on a database that already has the old column name? The migration must only rename the column and add indexes; it must not assume or require existing data in the audit table.
- How does the system handle downgrade when the refresh_tokens or user_preferences table has rows? Downgrade drops the tables; any data in them is removed. This is acceptable because no APIs or auth are implemented yet, so no production data exists in these tables.
- What if the database already has a table named refresh_tokens or user_preferences? The migrations assume they do not exist; conflict resolution is out of scope for this spec (handled by migration tooling or manual intervention).

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The audit log table MUST use the primary key column name specified in the LDM (audit id), and the change MUST be reversible via downgrade.
- **FR-002**: The audit log table MUST have a standalone index on the entity id column (IDX_EntityId per LDM) to support queries that filter by entity id alone.
- **FR-003**: The audit log table MUST have an index on the action type column (IDX_ActionType per LDM) to support filtering by action type.
- **FR-004**: The audit log table MUST have an index on the tenant id column (IDX_TenantId per LDM) to support tenant-scoped audit queries as required by the FRD.
- **FR-005**: A refresh_tokens table MUST exist with columns for: primary key, user reference, token hash (never plaintext), expiry time, revocation flag and time, and creation time; and with primary key plus indexes per the LDM: IDX_UserId, IDX_TokenHash, IDX_IsRevoked, IDX_ExpiresAt.
- **FR-006**: A user_preferences table MUST exist with one row per user and columns for notification settings (email, SMS), units (temperature, vibration, pressure, volume), timezone, created_at, created_by, updated_at, updated_by per the LDM; no API or business logic is required in this release.
- **FR-007**: The application’s audit action type values MUST match the canonical string values in the FRD/LDM, including the value for user password change; the storage format (e.g. string column) does not change.
- **FR-008**: The application’s representation of the audit log row MUST use the same primary key column name as the database after the corrective migration.
- **FR-009**: The application MUST expose model definitions for refresh token and user preferences that match the new tables so that future modules can use them.
- **FR-010**: All schema changes MUST be reversible (downgrade): audit log column rename and added indexes, refresh_tokens table drop, user_preferences table drop.

### Key Entities

- **Audit log**: A single table storing a historical record of significant actions; each row has a unique id, action type, entity name and id, optional old/new values, timestamp, user who made the change, and optional tenant id. Indexes support querying by entity, action type, tenant, and time.
- **Refresh token**: A record linking a hashed refresh token to a user, with expiry and revocation state; used by the authentication module for token rotation and logout. Stored only as a hash, never plaintext.
- **User preferences**: A single row per user holding notification and unit preferences and timezone; schema is frozen in this release with no API defined.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: After the corrective migration, audit log queries filtered by tenant id, entity id, or action type can be executed without full-table scans (indexes IDX_TenantId, IDX_EntityId, IDX_ActionType are present and used).
- **SC-002**: The refresh_tokens table exists and can store at least one row per user with token hash, expiry, and revocation state; table creation and removal are reversible.
- **SC-003**: The user_preferences table exists with the required columns per the LDM (including created_at, created_by, updated_at, updated_by); table creation and removal are reversible.
- **SC-004**: All audit action types used by the application match the canonical list in the FRD/LDM; the user password change action type is included.
- **SC-005**: Downgrading each new or modified migration restores the previous schema state (column name and indexes for audit log; tables dropped for refresh_tokens and user_preferences).
- **SC-006**: The application’s audit log model uses the same primary key field name as the database (audit id) after the corrective migration.
- **SC-007**: The application’s audit action type enum contains exactly the canonical values from the FRD/LDM (including USER_PASSWORD_CHANGE); no legacy or alternate spellings remain.
- **SC-008**: Refresh token and user preferences models exist and are exportable from the application’s model package so that future modules can use them.

## Out of Scope

- API routes, authentication logic, and business rules (e.g. token issuance, password change flows).
- Changes to existing tables other than the audit log corrective changes.
- Any API or UI for user preferences; the table exists but is not exposed in this release.

## Assumptions

- Phase 2 migrations 001–007 are already applied; no change to those migrations is in scope.
- No audit log rows exist in the database yet, so no data migration is required for the action type or audit log column rename.
- Refresh_tokens and user_preferences tables do not exist today; no conflict with existing tables is assumed.
- The FRD and LDM are the source of truth for table and column names, index names, and canonical action type values.
- Reversibility (downgrade) is required for all migrations; loss of data in refresh_tokens or user_preferences on downgrade is acceptable in this phase.
