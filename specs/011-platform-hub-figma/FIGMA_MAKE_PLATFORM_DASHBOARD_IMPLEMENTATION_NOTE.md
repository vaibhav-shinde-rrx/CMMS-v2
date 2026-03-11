# Figma Make Platform Dashboard — Implementation Note (T001 / T003)

**Source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`), `src/app/pages/PlatformDashboard.tsx`. Use Figma MCP `get_design_context` and `get_screenshot` (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1`; reference PlatformDashboard) as the visual source of truth.

## Layout structure

- **Root**: `max-w-5xl mx-auto px-6 py-8`.
- **Header**: `mb-8`; h1 "Dashboard" `text-2xl text-gray-900` fontWeight 700; subtitle `text-sm text-gray-500 mt-1` — "Welcome back, {name}. Here's an overview of your platform."
- **Module cards grid**: `grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4`.
- **Card**: `bg-white rounded-2xl border border-gray-100 shadow-sm p-5 flex flex-col transition-all duration-200`; when available add `hover:shadow-md hover:border-gray-200 cursor-pointer`; when unavailable `opacity-70`.
- **Card icon**: `w-10 h-10 rounded-xl {iconBg} flex items-center justify-center mb-4`; icon size 20, `{iconColor}`.
- **Card title**: `text-sm text-gray-900 mb-1` fontWeight 600.
- **Card description**: `text-xs text-gray-400 mb-4 leading-relaxed`.
- **Card stats**: `flex flex-wrap gap-x-4 gap-y-1 mb-5`; each stat `text-xs text-gray-500` with value `font-semibold text-gray-800`, label after.
- **Card CTA**: `mt-auto`; button `w-full py-2.5 text-sm rounded-xl` fontWeight 500 — available: `bg-[#22c55e] hover:bg-[#16a34a] text-white`; unavailable: `bg-gray-100 text-gray-400 cursor-not-allowed`. With available: ArrowRight size 13. With unavailable: "Coming Soon" pill `text-[10px] ml-1 bg-gray-200 text-gray-500 px-1.5 py-0.5 rounded-full`.
- **Quick stats row**: `mt-6 grid grid-cols-2 md:grid-cols-4 gap-4`; each tile `bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex items-center gap-3`; icon container `w-9 h-9 rounded-xl {bg} flex items-center justify-center shrink-0`; value `text-xl text-gray-900` fontWeight 700; label `text-xs text-gray-500`.

## Colors (from design)

- Card border: `border-gray-100`; hover border: `border-gray-200`.
- Primary CTA (Manage): `bg-[#22c55e]`; hover: `bg-[#16a34a]`.
- Coming Soon button: `bg-gray-100 text-gray-400`; pill: `bg-gray-200 text-gray-500`.
- Icon backgrounds: User Management `bg-blue-50` `text-blue-500`; Asset Monitoring `bg-emerald-50` `text-emerald-500`; Reports `bg-purple-50` `text-purple-500`; Alerts `bg-amber-50` `text-amber-500`.
- Quick stats: Active Tenants `text-blue-500` `bg-blue-50`; Total Users `text-emerald-500` `bg-emerald-50`; User Groups `text-purple-500` `bg-purple-50`; Active Roles `text-amber-500` `bg-amber-50`.

## Typography

- Header h1: `text-2xl text-gray-900`, fontWeight 700.
- Header subtitle: `text-sm text-gray-500 mt-1`.
- Card title: `text-sm text-gray-900`, fontWeight 600.
- Card description: `text-xs text-gray-400`.
- Card stats: `text-xs text-gray-500`; value `font-semibold text-gray-800`.
- CTA button: `text-sm`, fontWeight 500.
- Coming Soon pill: `text-[10px]`.
- Quick stats value: `text-xl text-gray-900`, fontWeight 700.
- Quick stats label: `text-xs text-gray-500`.

## Spacing

- Root: `px-6 py-8`.
- Header: `mb-8`; subtitle `mt-1`.
- Cards grid: `gap-4`.
- Card: `p-5`; icon `mb-4`; title `mb-1`; description `mb-4`; stats `mb-5`; CTA `mt-auto`.
- Stats row: `gap-x-4 gap-y-1`.
- Quick stats: `mt-6`, `gap-4`, tile `p-4`, `gap-3`.

## Content order

1. **Header**: "Dashboard" (h1); "Welcome back, {name}. Here's an overview of your platform." (subtitle).
2. **Four module cards** (order): (1) User Management, (2) Asset Monitoring, (3) Reports & Analytics, (4) Alerts & Notifications. Each: icon, title, description, stats (when available), CTA (Manage with ArrowRight when available; Coming Soon pill when not).
3. **Quick stats row**: Active Tenants (Building2), Total Users (Users), User Groups (Activity), Active Roles (ShieldCheck). Labels and values; icon + value/label per tile.

## Module card copy (from design)

- User Management: "Manage tenants, users, roles and permissions"; stats Total Users, Active Tenants, Roles, Groups; CTA "Manage".
- Asset Monitoring: "Monitor industrial equipment and sensors"; CTA "View Assets"; Coming Soon.
- Reports & Analytics: "Dashboards, trends, and custom reports"; CTA "View Reports"; Coming Soon.
- Alerts & Notifications: "Configure and manage alert rules"; CTA "Manage Alerts"; Coming Soon.

## Icons (lucide-react)

- Cards: Users, Monitor, BarChart3, Bell (size 20).
- CTA when available: ArrowRight size 13.
- Quick stats: Building2, Users, Activity, ShieldCheck (size 17).

## Responsive

- Cards: 1 col default, `sm:grid-cols-2`, `xl:grid-cols-4`.
- Quick stats: `grid-cols-2 md:grid-cols-4`.

## Allowed changes (per spec)

- Greeting uses real user name from auth/users/me; fallback "Welcome back" or "Welcome back, Guest" when loading/error.
- User Management card: real metrics from 007 APIs (tenants, users, user-groups, roles totalCount); "Manage" links to /usermanagement/dashboard; when user has no permission, show same "Coming Soon" treatment as other three.
- Quick stats: values from same 007 APIs; placeholders (0 or skeleton) while loading.
- Layout-first loading: full layout with placeholders until APIs resolve; no full-page spinner.
- Project logo from `frontend/src/assets/` if design shows it on hub (design does not show logo on dashboard content; shell may have it).
- Only the platform hub page is changed; login, shell, entity screens unchanged.
