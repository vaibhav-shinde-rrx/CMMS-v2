# Figma Make UM Shell — Implementation Note (013)

**Source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`), `src/app/components/layout/MainLayout.tsx`. Use Figma MCP `get_design_context` and `get_screenshot` (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1`; reference MainLayout) as the visual source of truth.

## Layout structure

- **Root**: `flex flex-col h-screen overflow-hidden`; background `#f1f5f9` (or surface).
- **Topbar (band 1)**: Full-width header, `bg-[#0d1f3c]` (navy), height 64px, `borderBottom: 1px solid rgba(255,255,255,0.08)`. Left: Logo + "User Management" subtitle (text white/40, uppercase, ~9px). Right: Bell icon (16px, white/60, hover white) + Avatar/name/email dropdown (opens user menu).
- **Subheader (band 2)**: White background, `borderBottom: 1px solid #e8ecf0`, minHeight 60px, `px-6 py-2`. Left: Breadcrumbs (ChevronRight separators, link color #22c55e, current page gray-600). Right: Tenant selector dropdown (System Admin only) + optional role badge.
- **Body**: Flex row — sidebar + main.
- **Sidebar**: `bg-[#0d1f3c]`, width 220px (or 56 in project), `borderRight: 1px solid rgba(255,255,255,0.08)`. Nav items with icons; active: `bg-[#22c55e]/10 text-[#22c55e] border-r-2 border-[#22c55e]`. Bottom: Back to Platform link (no Demo Mode in our build).
- **Main**: `flex-1 overflow-y-auto`, background #f1f5f9; contains subheader then scrollable content (Outlet).

## Two-band header (spec)

1. **Topbar**: logo (from project assets), bell (notifications placeholder), avatar that opens user menu (name, email, role label, Sign Out).
2. **Subheader**: breadcrumbs (User Management > [page name] or match Figma), tenant selector dropdown (System Admin only; GET /api/v1/tenants).

## Colors (from design)

- Topbar/sidebar navy: `#0d1f3c`.
- Accent/link green: `#22c55e`, hover `#16a34a`.
- Subheader border: `#e8ecf0`.
- Breadcrumb link: `#22c55e`.
- User menu dropdown: white bg, border gray-100, shadow.

## Typography

- Topbar subtitle: ~9px, white/40, uppercase.
- Breadcrumbs: 13px, fontWeight 500 (current) / 400.
- Tenant selector: 13px.
- Sidebar nav: 13px, fontWeight 500 active / 400.

## User menu dropdown (Figma Make)

- Header: name (13px font-semibold), email (12px text-gray-400), role label (badge #22c55e/10, 10px).
- Items: Profile, Settings (we can omit or keep Sign Out only per spec: name, email, role label, Sign Out).
- Sign Out: text-red-600, hover:bg-red-50.

## Tenant selector (subheader)

- System Admin: button with Building2 icon (13px), selected tenant name, ChevronDown; dropdown list with selected checkmark (green dot).
- Tenant Admin: read-only display (tenant name, no dropdown).

## Sidebar nav items (Figma Make)

- Dashboard (LayoutDashboard), Tenants (Building2), Users (Users), User Groups (UsersRound), Roles (ShieldCheck), Permissions (KeyRound), Audit Logs (FileText).
- Back to Platform at bottom (ArrowLeft 11px); no Demo Mode toggle.

## Allowed changes (per spec)

- Logo from `frontend/src/assets/` (e.g. perceptiv.svg, perceptiv-icon.svg).
- Tenant list from GET /api/v1/tenants; selection persisted in TenantScopeContext.
- User menu: name, email, role label, Sign Out only (Profile/Settings optional or omitted).
- Breadcrumbs: derive from route (User Management > [page name]) if design pattern not explicit.
- No Demo Mode toggle.
