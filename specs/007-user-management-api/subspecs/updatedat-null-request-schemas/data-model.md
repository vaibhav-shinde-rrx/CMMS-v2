# Data Model: updatedAt Null & Concurrency (Subspec)

**Subspec**: updatedat-null-request-schemas  
**Parent**: 007-user-management-api  
**Date**: 2026-03-09  
**Source**: [spec.md](./spec.md), [parent data-model.md](../../data-model.md), [Logical_Data_Model.md](../../../../ref_docs/Logical_Data_Model.md)

## Scope

This subspec **does not add new database tables or columns**. It aligns **request/response semantics** with the existing LDM, where **UpdatedAt is nullable** on tenants, users, user_groups, and roles.

## Entity semantics (no schema change)

| Entity      | LDM column | API request (PUT/PATCH) | Concurrency |
|-------------|------------|--------------------------|-------------|
| Tenant      | UpdatedAt NULL | updatedAt: value from GET or null if never updated | Compare normalized (UTC, μs); both None → match |
| User        | UpdatedAt NULL | updatedAt: value from GET or null if never updated | Same |
| User Group  | UpdatedAt NULL | updatedAt: value from GET or null if never updated | Same |
| Role        | UpdatedAt NULL | updatedAt: value from GET or null if never updated | Same |

## Validation rules (request schemas)

- **updatedAt** in update and status request bodies: type must accept **datetime or null**. When null, the server treats it as "entity never updated" for optimistic lock (match only when DB row UpdatedAt is also NULL).
- Comparison: use shared normalization (UTC, microsecond) and explicit None handling (both None → match; one None → mismatch → 409).

## References

- Full entity and validation rules: [parent data-model.md](../../data-model.md).
- LDM column definitions: [Logical_Data_Model.md](../../../../ref_docs/Logical_Data_Model.md).
