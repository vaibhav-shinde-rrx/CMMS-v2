# Research: 011-platform-hub-figma

**Feature**: Platform Hub — Figma Make Design Fidelity  
**Branch**: `011-platform-hub-figma`  
**Date**: 2026-03-11

## 1. Design-to-code (Figma Make PlatformDashboard)

**Decision**: Use Figma MCP `get_design_context` and `get_screenshot` for the platform dashboard in the Figma Make file (fileKey `v8mznlVYCEG66BxD6UVqK2`). For Make files, `get_metadata` is not supported; call `get_design_context` with nodeId `0:1` to obtain resource links, then use the design context and screenshot that reference **PlatformDashboard** (`src/app/pages/PlatformDashboard.tsx` in the Make app). Treat the screenshot as the visual source of truth during implementation. Produce an **implementation note** (e.g. `FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md`) documenting layout structure, colors, typography, spacing, responsive behavior, and content order (header, four cards, quick stats row) so implementers replicate the UI as-is.

**Rationale**: Spec FR-001 and FR-006 require replicating the Figma Make PlatformDashboard and using the screenshot as visual source of truth. The same pattern as 010 (HOW_LOGIN_PHASE_010_WORKED.md): implementation note reduces drift and gives a single reference for layout, spacing, and styling. Principle XV: use get_design_context and get_screenshot for new screen from Figma Make.

**Alternatives considered**: (1) Implement from spec text only — rejected because spec explicitly requires design fidelity and screenshot validation. (2) Design system only — rejected; spec names Figma Make PlatformDashboard as source of truth.

---

## 2. 007 API consumption for metrics and greeting

**Decision**: Consume existing 007 APIs only; no new backend endpoints. **Greeting**: use current user's display name from AuthContext or GET /api/v1/users/me (or equivalent already used by the app). **Metrics** (User Management card and quick stats row): implementation may use (a) GET /api/v1/users/me if it exposes summary counts, (b) list endpoints with totalCount (e.g. GET /api/v1/tenants?pageSize=1&pageNumber=1 for totalCount; GET /api/v1/users, GET /api/v1/user-groups, GET /api/v1/roles with minimal pageSize to obtain totalCount), or (c) any combination that fits the codebase. Follow `specs/007-user-management-api/contracts/` and `contract-updates.md` for request/response shapes (e.g. updatedAt null handling on PUT/PATCH). Permission for “User Management” access follows FRD (e.g. System Admin, Tenant Admin); use existing permission check (e.g. TENANT_VIEW or module permission) as defined in the codebase.

**Rationale**: Spec clarification: metrics source is implementation choice. 007 contracts define list responses with totalCount; users/me shape is project-defined. Referencing contracts and contract-updates ensures correct usage (e.g. pagination, updatedAt when extending to other screens later).

**Alternatives considered**: (1) New “dashboard summary” API — rejected; spec limits to existing APIs. (2) Hard-code one API per metric — rejected; spec leaves choice to implementation.

---

## 3. Loading and placeholders

**Decision**: Render the full hub layout (header, four cards, quick stats row) immediately. Show placeholders for greeting (e.g. "Welcome back, …") and for metrics (e.g. "0" or skeleton) until GET /api/v1/users/me and metric APIs resolve; then replace with real data. No full-page spinner. On API failure, User Management card and/or quick stats may show placeholder or zero values; page remains usable (spec edge case).

**Rationale**: Spec FR-005 and clarification: layout first, placeholders. Aligns with good UX (stable layout, no flash of empty then full content) and spec’s explicit loading behavior.

**Alternatives considered**: (1) Full-page loading until users/me — rejected per spec. (2) Empty state then populate — rejected; spec requires layout with placeholders.

---

## 4. Permission-based card behavior

**Decision**: All four module cards are visible to all users who can access the platform hub. **User Management card**: if the user has permission to access User Management (e.g. System Admin, Tenant Admin per FRD), show real metrics and actionable "Manage" button linking to /usermanagement/dashboard (or equivalent); if not, show the same "Coming Soon" treatment (disabled-style button, pill/badge) as the other three cards. **Other three cards** (Asset Monitoring, Reports and Analytics, Alerts and Notifications): always "Coming Soon" for everyone. Use existing auth context and permission checks (e.g. role or permission list) as already used elsewhere in the app.

**Rationale**: Spec clarification: show with "Coming Soon" for users without permission (not hide the card). Keeps four-card layout consistent and avoids layout shift; FRD role-based visibility is preserved by varying content, not visibility.

**Alternatives considered**: (1) Hide User Management card for non-permitted users — rejected per spec clarification. (2) Different treatment per role beyond Coming Soon — not in spec; use design’s Coming Soon treatment only.

---

## 5. Quick stats row and design fidelity

**Decision**: Include the quick stats row below the four module cards as in the Figma Make PlatformDashboard. Match layout, labels (e.g. Active Tenants, Total Users, User Groups, Active Roles), and styling from the design. Wire values to real data from the same API choices as the User Management card metrics (implementation choice). Responsive behavior (grid columns, spacing) should match the design; document in the implementation note.

**Rationale**: Spec clarification: include quick stats row. Design fidelity (replicate, not adapt) and spec FR-002 require it. Same data sources as card metrics keep implementation simple.

**Alternatives considered**: (1) Omit quick stats — rejected per spec. (2) Different labels — rejected; match design labels.
