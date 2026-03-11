# Figma Make vs Build — User Management Shell and Dashboard Comparison

**Purpose**: Record how the implemented UM shell and dashboard compare to the Figma Make design so design fidelity can be verified. Use Figma MCP `get_design_context` / `get_screenshot` (fileKey `v8mznlVYCEG66BxD6UVqK2`) for MainLayout and Dashboard as visual reference.

## Design source

- **Figma Make**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`).
- **Shell reference**: `src/app/components/layout/MainLayout.tsx` (Make app).
- **Dashboard reference**: `src/app/pages/Dashboard.tsx` (Make app).
- **Implementation notes**: `FIGMA_MAKE_UM_SHELL_IMPLEMENTATION_NOTE.md`, `FIGMA_MAKE_UM_DASHBOARD_IMPLEMENTATION_NOTE.md`.
- **Built code**: Shell `frontend/src/components/layout/UserManagementShell.tsx`; Dashboard `frontend/src/pages/usermanagement/DashboardPage.tsx` at route `/usermanagement/dashboard`.

---

## Shell — Replicated (matches Figma Make)

| Element | Figma Make | Build |
|--------|------------|--------|
| Two-band header | Topbar (logo, bell, avatar); subheader (breadcrumbs, tenant selector) | Same |
| Topbar | Navy `#0d1f3c`, 64px, logo + "User Management" subtitle, bell, avatar | Same; logo from `/perceptiv.svg` |
| Subheader | White band, border `#e8ecf0`, breadcrumbs left, tenant selector right | Same |
| Breadcrumbs | ChevronRight separators; link green `#22c55e`; current page gray-600 | Same; labels from route (User Management > [page]) |
| Tenant selector | System Admin: dropdown (Building2, tenant name, ChevronDown); Tenant Admin: fixed/read-only | Same; System Admin uses GET /api/v1/tenants; Tenant Admin sees "Your tenant" |
| Sidebar | Navy `#0d1f3c`, nav items with icons; active green `#22c55e` (bg/10, border-r) | Same |
| Nav items | Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs | Same; shown by permission |
| Back to Platform | Bottom of sidebar, links out of UM | Same; links to `/platform` |
| User menu | Name, email, role label, Sign Out | Same; name/email/role from auth; Sign Out clears session |
| Main area | Flex-1, overflow-y-auto, background #f1f5f9 | Same |

---

## Shell — Allowed differences (per spec)

- **Logo**: From project assets (e.g. `frontend/public/perceptiv.svg`), not design-only art.
- **User menu**: Name, email, role label, Sign Out only (no Profile/Settings in build).
- **Tenant list**: Real data from GET /api/v1/tenants; selection persisted in TenantScopeContext for session.
- **Tenant Admin**: No dropdown; read-only "Your tenant" (backend /users/me has `tenant_id` but not tenant name in response; optional future enhancement to show tenant name).
- **No Demo Mode**: Design may show a toggle; build explicitly omits it per spec.
- **Breadcrumbs**: Derived from current route (User Management > Dashboard, etc.) when design does not define every label.

---

## Dashboard — Replicated (matches Figma Make)

| Element | Figma Make | Build |
|--------|------------|--------|
| Page header | "Dashboard" h1; welcome/overview subtitle | Same; welcome line uses user name from auth |
| Stat cards | 4 cards: Active Tenants, Active Users, User Groups, Roles; grid 1/2/4 cols | Same |
| Stat card style | White bg, rounded-xl, border-gray-100, p-5; icon w-10 h-10 rounded-lg; value bold, label 13px | Same |
| Stat icons/colors | Building2 (blue), Users (emerald), UsersRound (purple), ShieldCheck (amber) | Same |
| Stat links | Card links to list page (tenants, users, user-groups, roles) | Same |
| Recent Activity | Section title 14px; list of audit entries with action badge, entity, time, user | Same; data from GET /api/v1/audit-logs (pageSize 5, optional tenantId) |
| System Health | Section title; progress bars; "All systems operational" (emerald) | Same; placeholder bars (Active Users, Tenant Coverage) + status text |
| Tenant Overview | Full-width card; tenant list with initials, name, code (green), Users/Groups counts | Same; first 5 active tenants; counts from listUsers/listUserGroups per tenant |
| Layout | `p-6 space-y-5`; grid for stats and for Recent Activity + System Health | Same |

---

## Dashboard — Allowed differences (per spec)

- **Data**: Real data from 007 APIs (listTenants, listUsers, listUserGroups, listRoles, listAuditLogs); no mock data.
- **Loading**: Layout-first; per-widget skeleton/placeholder (e.g. "…" in stats, skeleton in Recent Activity / Tenant Overview) while loading.
- **Errors**: Per-section inline error or empty state on API failure; rest of dashboard remains usable.
- **System Health**: No dedicated health API; placeholder bars and "All systems operational" to match layout.
- **Tenant Overview**: Counts derived from listUsers/listUserGroups filtered by tenantId; first 5 active tenants from listTenants.
- **Welcome line**: Uses authenticated user name (e.g. "Welcome, {first_name}") from AuthContext; design may say "Overview of your CMMS user management system" as subtitle — both can be present.

---

## How to validate

1. Run backend and frontend; log in as System Admin or Tenant Admin.
2. Navigate to User Management (e.g. `/usermanagement/dashboard`).
3. **Shell**: Compare with Figma MCP `get_screenshot` for MainLayout (fileKey `v8mznlVYCEG66BxD6UVqK2`). Check two-band header (navy topbar, white subheader), sidebar (navy, nav items, Back to Platform), breadcrumbs, tenant selector (System Admin vs Tenant Admin), user menu (name, email, role, Sign Out). Confirm no Demo Mode.
4. **Dashboard**: Compare with Figma MCP screenshot for Dashboard. Check page title, stat cards (4), Recent Activity (audit list), System Health (placeholder), Tenant Overview (tenant list with counts).
5. As System Admin: select a tenant in subheader; navigate to Tenants/Users; confirm list is scoped to selected tenant where applicable.
6. Sign Out from user menu; confirm redirect to login and session cleared.
