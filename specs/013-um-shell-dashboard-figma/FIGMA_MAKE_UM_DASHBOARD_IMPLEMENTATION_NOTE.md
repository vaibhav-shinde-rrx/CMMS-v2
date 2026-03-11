# Figma Make UM Dashboard — Implementation Note (013)

**Source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`), `src/app/pages/Dashboard.tsx`. Use Figma MCP `get_screenshot` for Dashboard as visual source of truth.

## Layout structure

- **Root**: `p-6 space-y-5`; font Inter or project body.
- **Page header**: h1 "Dashboard" (18px, gray-900 font-semibold); subtitle "Overview of your CMMS user management system" (13px, gray-500, mt-0.5).
- **Stat cards**: `grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4`. Four cards: Active Tenants, Active Users, User Groups, Roles. Each: icon (w-10 h-10 rounded-lg, bg + color), ArrowRight on hover, value (22px bold), label (13px font-medium), sub (12px gray-400). Card: `bg-white rounded-xl border border-gray-100 p-5`, shadow 0 1px 3px rgba(0,0,0,0.06), clickable.
- **Recent Activity + System Health**: `grid grid-cols-1 xl:grid-cols-3 gap-4`. Recent Activity spans 2 cols: "Recent Activity" (14px font-semibold), subtitle (12px gray-400), list of audit entries (icon, badge action type, changes, tenant/user/time). System Health 1 col: "System Health" (14px), subtitle green; progress bars per metric; "All systems operational" (emerald-50 bg, #22c55e text).
- **Tenant Overview**: Full width card. "Tenant Overview" (14px), subtitle (12px gray-400). List of tenants: avatar (tenant code initials), name, code (#22c55e), Users/Groups counts.

## Data sources (existing APIs only)

- **Stat cards**: Active Tenants / Users / User Groups / Roles — from GET /api/v1/tenants, /users, /user-groups, /roles (totalCount or items.length); filter isActive where applicable.
- **Recent Activity**: GET /api/v1/audit-logs (last N entries); tenant-scoped for Tenant Admin; use selectedTenantId from TenantScopeContext when applicable.
- **System Health**: Placeholder or GET /health if project exposes it; otherwise empty state / "All systems operational" placeholder.
- **Tenant Overview**: GET /api/v1/tenants (active); per-tenant user/group counts from list APIs or derived.

## Loading and error (per spec)

- Full layout visible; per-widget placeholder or skeleton while loading.
- On section API failure: inline error or empty state for that section; rest of dashboard usable.

## Colors (from design)

- Card border: border-gray-100; shadow light.
- Accent: #22c55e (green).
- Stat icon backgrounds: blue-50/blue-600, emerald-50/#22c55e, purple-50/purple-600, amber-50/amber-600.
- Action type badges: emerald, amber, blue, purple (100/700).

## Icons (lucide-react)

- Stats: Building2, Users, UsersRound, ShieldCheck (20).
- Recent Activity: Activity (13).
- System Health: CheckCircle2 (13).
- Card CTA: ArrowRight (13).

## Allowed changes (per spec)

- Real data from 007 APIs; no mock data.
- Per-widget loading (skeleton/placeholder) and per-widget error state.
- Sections without backend (e.g. health): placeholder or empty state.
