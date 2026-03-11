import { apiGet } from '@/lib/api-client';
import type { PaginatedResponse, PermissionListItem } from '@/client/types';

export interface ListPermissionsParams {
  pageNumber: number;
  pageSize: number;
  search?: string;
  isActive?: boolean;
}

export function listPermissions(params: ListPermissionsParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.search != null && params.search !== '') sp.set('search', params.search);
  if (params.isActive != null) sp.set('isActive', String(params.isActive));
  return apiGet<PaginatedResponse<PermissionListItem>>(`/permissions?${sp}`);
}
