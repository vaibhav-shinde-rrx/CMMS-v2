# Data Model: 013-um-shell-dashboard-figma

**Feature**: User Management Shell and Dashboard — Figma Make Alignment  
**Branch**: `013-um-shell-dashboard-figma`

This feature does not introduce new backend entities or database tables. It concerns **frontend UI state** and **data consumed from existing APIs** for the UM shell and dashboard.

---

## 1. Shell UI state

| Concept | Description | Source / persistence |
|--------|-------------|----------------------|
| **Topbar** | First header band: logo, bell icon, avatar. Avatar opens user menu (name, email, role label, Sign Out). | Layout only; user data from AuthContext (GET /api/v1/users/me). |
| **Subheader** | Second header band: breadcrumbs (route-derived or from Figma), tenant selector dropdown (System Admin only). | Breadcrumbs from router location; tenant list and selection below. |
| **Sidebar** | Navy-styled nav: Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs. Visibility by permission. "Back to Platform" link. | Nav visibility from user permissions (AuthContext); no Demo Mode. |
| **Main content** | Scrollable area where route outlet (e.g. dashboard, list pages) renders. | N/A. |

No new client-side entities; structure is defined by the Figma Make design and implemented in layout components.

---

## 2. Tenant scope (existing)

| Concept | Description | Source / persistence |
|--------|-------------|----------------------|
| **Selected tenant ID** | Tenant chosen by System Admin in the subheader dropdown; scopes list views and dashboard where applicable. | **TenantScopeContext** (existing); persisted for session; not URL. |
| **Tenant list** | Options for the tenant selector dropdown. | GET /api/v1/tenants (existing 007 contract); System Admin only. |

Existing TenantScopeProvider and useTenantScope remain the single source of truth for selected tenant. Dashboard and list pages read selectedTenantId when calling tenant-scoped APIs (e.g. audit-logs, users by tenant).

---

## 3. User identity and permissions (existing)

| Concept | Description | Source |
|--------|-------------|--------|
| **User** | Name, email, role label, permissions, is_system_user. | AuthContext; GET /api/v1/users/me. |
| **Role label** | Display role (e.g. System Admin, Tenant Admin, User). | Derived from user (e.g. is_system_user + permissions) per existing role-label logic. |
| **Nav visibility** | Which sidebar links to show. | Permission keys from user; Permissions screen for System Admin only. |

No new fields; consumed by shell for user menu, breadcrumbs (optional), and nav filtering.

---

## 4. Dashboard widget state

Dashboard page shows multiple sections (per Figma Make: e.g. recent activity, system health, tenant overview). Each section has:

| State | Description | Allowed values |
|-------|-------------|----------------|
| **Loading** | Data for that section is being fetched. | Show placeholder or skeleton in the section. |
| **Loaded** | Data received; render section content. | Content from API (audit-logs, tenants, health, etc.). |
| **Error** | Request failed for that section. | Show inline error or empty state in the section; rest of dashboard usable. |
| **Empty / no backend** | No API for this section or API returned empty. | Show placeholder or empty state per spec (layout still matches design). |

No new backend entities; widget state is local to the dashboard page (or small subcomponents). Data shapes for each section follow existing 007 response types (e.g. audit log list, tenant list, health response if any).

---

## 5. Relationships

- **AuthContext** provides user (and thus permissions, role label) → used by shell (user menu, nav visibility, tenant selector visibility).
- **TenantScopeContext** provides selectedTenantId → used by subheader dropdown and by dashboard/list pages for tenant-scoped API calls.
- **Router** provides current route → used for breadcrumbs (e.g. User Management > [page name]).
- **Dashboard widgets** each call one or more existing APIs; loading/error/empty state is per widget.

---

## 6. Validation and constraints

- **Tenant selector**: Shown only when user is System Admin; options from GET /api/v1/tenants; selection stored in TenantScopeContext.
- **Breadcrumbs**: At least one segment (e.g. current page); optionally "User Management" as root; labels from Figma or route.
- **Dashboard sections**: No new APIs; sections without backend data show placeholder/empty; loading and error per widget per FR-011.
