import { apiGet, apiPost, apiPut, apiPatch } from '@/lib/api-client';
import type {
  PaginatedResponse,
  TenantListItem,
  TenantDetail,
  TenantCreateBody,
  TenantUpdateBody,
  TenantStatusBody,
} from '@/client/types';

export interface ListTenantsParams {
  pageNumber: number;
  pageSize: number;
  search?: string;
  isActive?: boolean;
}

export function listTenants(params: ListTenantsParams) {
  const sp = new URLSearchParams();
  sp.set('pageNumber', String(params.pageNumber));
  sp.set('pageSize', String(params.pageSize));
  if (params.search != null && params.search !== '') sp.set('search', params.search);
  if (params.isActive != null) sp.set('isActive', String(params.isActive));
  return apiGet<PaginatedResponse<TenantListItem>>(`/tenants?${sp}`);
}

export function getTenant(tenantId: string) {
  return apiGet<TenantDetail>(`/tenants/${tenantId}`);
}

export function createTenant(body: TenantCreateBody) {
  return apiPost<TenantDetail>('/tenants', body);
}

export function updateTenant(tenantId: string, body: TenantUpdateBody) {
  return apiPut<TenantDetail>(`/tenants/${tenantId}`, body);
}

export function setTenantStatus(tenantId: string, body: TenantStatusBody) {
  return apiPatch<TenantDetail>(`/tenants/${tenantId}/status`, body);
}
