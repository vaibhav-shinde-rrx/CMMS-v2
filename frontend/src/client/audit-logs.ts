import { apiGet } from '@/lib/api-client';
import type { PaginatedResponse, AuditLogListItem } from '@/client/types';

export interface ListAuditLogsParams {
  pageNumber: number;
  pageSize: number;
  entityName?: string;
  entityId?: string;
  actionType?: string;
  changedBy?: string;
  startDate?: string; // ISO
  endDate?: string;
  tenantId?: string;
}

export function listAuditLogs(params: ListAuditLogsParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.entityName != null) sp.set('entityName', params.entityName);
  if (params.entityId != null) sp.set('entityId', params.entityId);
  if (params.actionType != null) sp.set('actionType', params.actionType);
  if (params.changedBy != null) sp.set('changedBy', params.changedBy);
  if (params.startDate != null) sp.set('startDate', params.startDate);
  if (params.endDate != null) sp.set('endDate', params.endDate);
  if (params.tenantId != null) sp.set('tenantId', params.tenantId);
  return apiGet<PaginatedResponse<AuditLogListItem>>(`/audit-logs?${sp}`);
}
