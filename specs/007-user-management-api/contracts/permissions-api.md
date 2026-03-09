# Contract: Permissions API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.5

## Overview

- **List only**: GET /api/v1/permissions — paginated list of MODULE_PERMISSIONS.
- **Access**: System Admin only (IsSystemUser = true). Non–System Admin → 403.
- **No create, update, or delete** in this spec.

---

## GET /api/v1/permissions

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/permissions` |
| Auth | Bearer JWT; **caller must be System Admin** (is_system_user = true). No module permission key required; access denied for non–System Admin with 403. |
| Query | pageNumber, pageSize (max 100), search (optional, ModuleName or PermissionKey), isActive (optional) |
| Success | 200 OK; paginated list: items (modulePermissionId, moduleName, permissionName, permissionKey, description, isActive, createdAt, updatedAt, createdBy, updatedBy), totalCount, pageNumber, pageSize, totalPages |
| Default sort | CreatedAt DESC |
| Errors | 401; **403** if not System Admin |

---

## Error response shape

```json
{
  "errorCode": "PERMISSION_DENIED",
  "message": "Only System Administrators can access the permission catalog."
}
```
