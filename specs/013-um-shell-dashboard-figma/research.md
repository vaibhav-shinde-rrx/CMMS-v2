# Research: 013-um-shell-dashboard-figma

**Feature**: User Management Shell and Dashboard — Figma Make Alignment  
**Branch**: `013-um-shell-dashboard-figma`  
**Date**: 2026-03-11

## 1. Design-to-code (Figma Make MainLayout and Dashboard)

**Decision**: Use Figma MCP `get_design_context` and `get_screenshot` for the User Management **shell** (MainLayout) and **dashboard** (Dashboard page) in the Figma Make file (fileKey `v8mznlVYCEG66BxD6UVqK2`). For Make files, call `get_design_context` with the appropriate nodeId(s) that correspond to MainLayout and Dashboard (e.g. from `src/app/components/layout/MainLayout.tsx` and `src/app/pages/Dashboard.tsx` in the Make app). Treat screenshots as the visual source of truth during implementation. Produce **implementation note(s)** (e.g. `FIGMA_MAKE_UM_SHELL_IMPLEMENTATION_NOTE.md` and `FIGMA_MAKE_UM_DASHBOARD_IMPLEMENTATION_NOTE.md`) documenting layout structure, two-band header (topbar: logo, bell, avatar; subheader: breadcrumbs, tenant selector), navy sidebar, nav items, main content area, and dashboard widgets (recent activity, system health, tenant overview or equivalent), plus colors, typography, spacing, and content order.

**Rationale**: Spec FR-001 and FR-007 require replicating the Figma Make shell and dashboard and using design/screenshots as visual source of truth. Same pattern as 011 (platform hub) and 010 (login): implementation notes reduce drift and give a single reference. Principle XV: use get_design_context and get_screenshot for screens from Figma Make.

**Alternatives considered**: (1) Implement from spec text only — rejected because spec explicitly requires design fidelity and screenshot validation. (2) Design system only — rejected; spec names Figma Make as source of truth.

---

## 2. Two-band header (topbar and subheader)

**Decision**: Implement the shell with two distinct bands as per spec clarification. **Topbar**: logo (from project assets), bell (notifications icon; behaviour can be placeholder or link to future notifications), avatar that opens a user menu dropdown (name, email, role label, Sign Out). **Subheader**: breadcrumbs (labels from Figma Make or derived from current route, e.g. User Management > [page name]) and tenant selector dropdown (System Admin only; data from GET /api/v1/tenants). Existing 008 shell has a single header; refactor to split into topbar and subheader so layout matches the design.

**Rationale**: Spec clarification Session 2026-03-11: "Two bands. Topbar: logo + bell + avatar/user menu. Subheader: breadcrumbs + tenant selector dropdown." FR-001 and FR-003/FR-004 encode this. Aligns with common admin UI patterns (topbar for global identity/actions, subheader for context and scoping).

**Alternatives considered**: (1) Single header with everything — rejected per spec. (2) Tenant selector in topbar — rejected; spec places it in subheader.

---

## 3. Dashboard sections and data sources

**Decision**: Dashboard sections/widgets are defined by the Figma Make Dashboard design. For each section (e.g. recent activity, system health, tenant overview), source data from **existing** 007 (and project) APIs only: e.g. recent activity from GET /api/v1/audit-logs (last N entries); tenant overview from GET /api/v1/tenants (counts or list summary); system health from existing health endpoint if the project exposes one (e.g. GET /health). No new backend APIs. Sections that have no corresponding backend data show a placeholder or empty state so the layout still replicates the design. Loading: full layout with per-widget placeholder or skeleton until data loads; on error, inline error or empty state for that section only (rest of dashboard usable).

**Rationale**: Spec FR-010 and FR-011 and clarifications: Figma defines sections; data from existing APIs; no new APIs; placeholders for gaps; per-widget loading/error. 007 contracts (audit-logs-api.md, tenants-api.md) and any existing health API are the only sources.

**Alternatives considered**: (1) New "dashboard summary" API — rejected; spec forbids new backend APIs. (2) Full-page loading until all data ready — rejected per spec (layout-first, per-widget loading).

---

## 4. Tenant selector persistence

**Decision**: Keep using the existing **TenantScopeContext** (or equivalent) so the selected tenant is persisted for the session. When a System Admin selects a tenant in the subheader dropdown, store the selection in that context; list views and dashboard that are tenant-scoped read from it. No URL persistence required unless the codebase already uses it; session-level persistence is sufficient per spec.

**Rationale**: Spec clarification: "Persist for the session (e.g. context/state) so list views and dashboard stay scoped when navigating within User Management." 008 already has TenantScopeProvider and useTenantScope; reuse and ensure all tenant-scoped views (lists, dashboard widgets) consume it.

**Alternatives considered**: (1) URL query param — not required by spec; can be added later if needed. (2) No persistence — rejected per spec.

---

## 5. Breadcrumbs and nav visibility

**Decision**: Breadcrumb labels: match Figma Make where the design defines them; otherwise derive from current route (e.g. "User Management" > "Dashboard", "User Management" > "Tenants"). Use TanStack Router location or route meta to build the breadcrumb trail. Sidebar nav: continue to show only entries for which the user has permission (from GET /api/v1/users/me); no "Demo Mode" toggle. Remove any existing demo-mode UI from the shell.

**Rationale**: Spec FR-001 (breadcrumbs) and FR-002 (nav by permission, no Demo Mode). 008 already filters nav by permission; preserve that and add breadcrumbs in the subheader.

**Alternatives considered**: (1) Static "User Management" only — acceptable fallback if design has no pattern. (2) Hide nav items without permission — already implemented in 008; keep.

---

## 6. Bell (notifications) behaviour

**Decision**: Implement the **bell icon** in the topbar for visual parity with the Figma Make design. Behaviour can be: (a) non-functional placeholder (icon only, no dropdown or link), or (b) link to a future notifications route/placeholder. Do not add new backend APIs for notifications in this feature. If the design shows a badge or count, use a placeholder (e.g. 0) or omit until a future feature defines notifications.

**Rationale**: Spec requires topbar to include "bell (notifications)" for layout replication. Scope is shell/dashboard alignment only; notifications are out of scope, so minimal behaviour is acceptable.

**Alternatives considered**: (1) Omit bell — rejected; spec lists it in topbar. (2) Full notifications API — out of scope; defer to future feature.
