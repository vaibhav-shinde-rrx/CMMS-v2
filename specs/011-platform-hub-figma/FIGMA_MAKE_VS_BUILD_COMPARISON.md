# Figma Make vs Build — Platform Dashboard Comparison

**Purpose**: Record how the implemented platform hub compares to the Figma Make PlatformDashboard so design fidelity can be verified. Use Figma MCP `get_screenshot` (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1`; reference PlatformDashboard) to compare visually.

## Design source

- **Figma Make**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) — `src/app/pages/PlatformDashboard.tsx` (Make app).
- **Implementation note**: `FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md`.
- **Built page**: `frontend/src/pages/PlatformHubPage.tsx` at route `/platform`.

## Replicated (matches Figma Make)

| Element | Figma Make | Build |
|--------|------------|--------|
| Root | `max-w-5xl mx-auto px-6 py-8` | Same |
| Header | "Dashboard" h1; "Welcome back, {name}. Here's an overview of your platform." | Same; name from auth/users/me |
| Card grid | `grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4` | Same |
| Card container | `rounded-2xl border border-gray-100 shadow-sm p-5` | Same |
| Card icon | `w-10 h-10 rounded-xl` + iconBg/iconColor (blue, emerald, purple, amber) | Same |
| Card title/description | `text-sm` title, `text-xs text-gray-400` description | Same |
| Card stats | `flex flex-wrap gap-x-4 gap-y-1`; value `font-semibold text-gray-800` | Same |
| CTA available | `bg-[#22c55e] hover:bg-[#16a34a]` + ArrowRight 13 | Same |
| CTA unavailable | `bg-gray-100 text-gray-400` + "Coming Soon" pill `text-[10px] rounded-full` | Same |
| Card order | User Management, Asset Monitoring, Reports & Analytics, Alerts & Notifications | Same |
| Quick stats row | `mt-6 grid grid-cols-2 md:grid-cols-4 gap-4`; tiles with icon + value + label | Same |
| Quick stats labels | Active Tenants, Total Users, User Groups, Active Roles | Same |
| Quick stats icons/colors | Building2 (blue), Users (emerald), Activity (purple), ShieldCheck (amber) | Same |

## Allowed differences (per spec)

- **Greeting**: Real user name from AuthContext / GET /api/v1/users/me (first name preferred); placeholder "…" while loading; fallback "Welcome back" or "Welcome back, Guest" on error.
- **User Management card**: Real metrics from 007 list APIs (totalCount); when user lacks permission, card still visible with "Coming Soon" treatment (not hidden).
- **Quick stats**: Values from same 007 APIs; "…" or 0 while loading; 0 when user has no UM permission.
- **Layout-first loading**: Full layout shown immediately; no full-page spinner.
- **Logo**: Figma Make dashboard content does not show a logo in the main area; shell may have logo elsewhere. No logo added in hub content.
- **Navigation**: "Manage" links to `/usermanagement/dashboard` (project route).

## How to validate

1. Run backend and frontend; log in as System Admin or Tenant Admin.
2. Open `/platform`.
3. Call Figma MCP `get_screenshot` for the PlatformDashboard (fileKey `v8mznlVYCEG66BxD6UVqK2`).
4. Compare side-by-side: layout, spacing, typography, card style, quick stats row, and hierarchy should match, with only the allowed changes above.
5. Log in as a user without User Management permission; confirm all four cards are visible and User Management shows "Coming Soon".
