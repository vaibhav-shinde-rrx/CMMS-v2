# Contract: Audit Logs API (007)

**Feature**: 007-user-management-api  
**Base path**: `/api/v1`  
**Spec**: [spec.md](../spec.md), FRD §5.6.4, §5.6.5

## Overview

- **List**: GET /api/v1/audit-logs — paginated (response includes totalCount), filters: entityName, entityId, actionType, changedBy, startDate, endDate, tenantId.
- **Access**: Tenant Admin → only their tenant’s logs; System Admin → all tenants (or filter by tenantId).

---

## GET /api/v1/audit-logs

| Aspect | Requirement |
|--------|-------------|
| Method | GET |
| Path | `/api/v1/audit-logs` |
| Auth | Bearer JWT; permission **TENANT_VIEW** (same as tenant list). Tenant Admin: tenant-scoped; System Admin: may see all or filter by tenantId. |
| Query | pageNumber (required), pageSize (required, max 100), entityName (optional), entityId (optional), actionType (optional), changedBy (optional), startDate (optional), endDate (optional), tenantId (optional; System Admin may filter) |
| Date filters | **startDate**: inclusive — records with `changedAt >= startDate` are included. **endDate**: exclusive — records with `changedAt < endDate` are included. To include the full end day, use endDate = desired_end_day + 1 day. |
| Success | 200 OK; paginated list: items (auditId, entityName, entityId, actionType, oldValue, newValue, changedAt, changedBy, tenantId), totalCount, pageNumber, pageSize, totalPages |
| Access rules | Tenant Admin: filter by tenant_id from JWT (only their tenant). System Admin: no tenant filter by default, or filter by tenantId. |
| Errors | 401; 403 if not authorized |
