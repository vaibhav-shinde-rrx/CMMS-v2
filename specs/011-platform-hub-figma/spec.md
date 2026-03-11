# Feature Specification: Platform Hub — Figma Make Design Fidelity

**Feature Branch**: `011-platform-hub-figma`  
**Created**: 2026-03-11  
**Status**: Draft  
**Input**: User description: "I am updating only the platform hub (/platform) to match the Figma Make design. Do not change login, User Management shell, or any entity screens in this spec. Design (source of truth): Figma Make PlatformDashboard. Four module cards in layout and order: (1) User Management, (2) Asset Monitoring, (3) Reports and Analytics, (4) Alerts and Notifications. User Management card for System Admin and Tenant Admin with real metrics; other three cards 'Coming Soon' for all users. Match spacing, typography, card style, and visual hierarchy from the design. Use Figma MCP get_design_context and get_screenshot; treat screenshot as visual source of truth. Allowed changes only: wire to auth context and APIs (GET /api/v1/users/me, GET /api/v1/tenants for metrics); use project logo from frontend/src/assets/; keep existing route /platform and permission-based visibility."

## Clarifications

### Session 2026-03-11

- Q: For users without permission to access User Management, should the User Management card be hidden entirely or shown with "Coming Soon" treatment? → A: Show with "Coming Soon" — the User Management card is visible to all users but shows the same "Coming Soon" treatment (disabled-style button, pill/badge) for users without permission; permitted users see real metrics and "Manage".
- Q: Should the platform hub include the quick stats row below the four module cards (as in the Figma Make PlatformDashboard)? → A: Include — implement the quick stats row below the four cards and match the Figma Make design (layout, labels, styling); wire values to real APIs where applicable (e.g. tenant/user/group/role counts).
- Q: While the platform hub is loading (e.g. users/me or tenants in progress), how should the page behave? → A: Layout first, placeholders — render the full hub layout (header, four cards, quick stats row) immediately; show placeholders (e.g. "Welcome back, …", "0" or skeleton) for greeting and metrics until APIs resolve, then replace with real data.
- Q: Where should the User Management card and quick stats row get their counts (e.g. Total Users, Active Tenants, User Groups, Active Roles)? → A: Implementation choice — no spec mandate; implementer uses existing 007 APIs (list totalCount, users/me, or codebase convention) to supply the counts.
- Q: Should this spec call out any accessibility requirement for the platform hub? → A: Defer to application — no new accessibility requirement in this spec; follow existing application or project standards for the platform hub.

## Design Source of Truth

- **Figma Make file**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (file key: `v8mznlVYCEG66BxD6UVqK2`).
- **Screen**: The **PlatformDashboard** screen in this file (source in Make app: `src/app/pages/PlatformDashboard.tsx`) is the **source of truth** for layout and visuals. Implementation MUST **replicate** the layout and visuals from the design; it must not merely "adapt."
- **Visual reference**: During implementation, use Figma MCP **get_design_context** and **get_screenshot** for the platform dashboard (fileKey `v8mznlVYCEG66BxD6UVqK2`; for Make files use nodeId `0:1` and reference PlatformDashboard from the design context). The screenshot SHALL be treated as the visual source of truth. Spacing, typography, card style, and visual hierarchy MUST match the design.

## Scope Boundaries

- **In scope**: Only the platform hub page at route `/platform`. The page must show four module cards in the layout and order defined in the design, a quick stats row below the cards (per Figma Make PlatformDashboard), permission-based behavior for the User Management card, and "Coming Soon" treatment for the other three cards. Layout and aesthetics must replicate the Figma Make PlatformDashboard.
- **Out of scope**: Login page, User Management shell, dashboard, and any entity screens (tenants, users, groups, roles, permissions, audit). No changes to those areas in this spec.

## Allowed Changes From the Design

1. **Wire** to existing auth context: greeting ("Welcome back, {name}") and user display name from the current user (e.g. via GET /api/v1/users/me or equivalent provided by the project).
2. **Wire** metrics on the User Management card to real APIs where applicable (e.g. GET /api/v1/tenants for tenant counts; user/group/role counts from existing 007 APIs or users/me response as defined by the codebase).
3. **Use** project logo from `frontend/src/assets/` (e.g. for any branding on the hub if present in the design).
4. **Keep** existing route `/platform` and permission-based behavior: User Management card shows real metrics and "Manage" only to users with permission (e.g. System Admin and Tenant Admin per FRD); for others it shows "Coming Soon" treatment; other three cards shown to all users with "Coming Soon" treatment per Figma Make.
5. **Navigate** from the User Management card to the existing User Management entry point (e.g. `/usermanagement/dashboard` or equivalent per project routes).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View Platform Hub Matching Design (Priority: P1)

An authenticated user navigates to the platform hub (`/platform`). The page displays a welcome greeting using their name and four module cards in the exact layout and order of the Figma Make PlatformDashboard: (1) User Management, (2) Asset Monitoring, (3) Reports and Analytics, (4) Alerts and Notifications. Spacing, typography, card style, and visual hierarchy match the design. All four cards are visible to all users who can access the hub. If the user is a System Admin or Tenant Admin, the User Management card shows real metrics (e.g. tenant count, user count) and an actionable "Manage" (or equivalent) control that navigates to the User Management area; if the user does not have that permission, the User Management card shows the same "Coming Soon" treatment as the other three (e.g. disabled-style button and "Coming Soon" pill/badge). The other three cards always show "Coming Soon" to all users. Below the four cards, a quick stats row (e.g. Active Tenants, Total Users, User Groups, Active Roles) matches the Figma Make design in layout, labels, and styling; values are wired to real APIs where applicable. No other application areas (login, shell, entity screens) are modified.

**Why this priority**: This is the sole deliverable of the feature; it delivers a platform hub that replicates the Figma Make design and correctly applies permission-based visibility.

**Independent Test**: Log in as a user with platform hub access; open `/platform`. Confirm four cards in the correct order and the quick stats row below them; confirm layout, spacing, typography, and card styling match the Figma Make PlatformDashboard screenshot. Confirm greeting uses the current user's name. As System Admin or Tenant Admin, confirm User Management card shows real metrics and working "Manage" navigation; confirm the other three cards show "Coming Soon." As a user without User Management access, confirm all four cards are visible with the User Management card in "Coming Soon" treatment (no real metrics or actionable Manage). Confirm quick stats row shows values from real APIs where applicable. Compare the implemented page to the Figma MCP screenshot to validate visual fidelity.

**Acceptance Scenarios**:

1. **Given** the user is authenticated and has access to the platform hub, **When** they navigate to `/platform`, **Then** they see a page that replicates the layout and visuals of the Figma Make PlatformDashboard (spacing, typography, card style, visual hierarchy), with four module cards in order: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications, and a quick stats row below the cards matching the design.
2. **Given** the platform hub is displayed, **When** the user views the header area, **Then** they see a greeting that includes their name (e.g. "Welcome back, {name}") derived from the current user (auth context or GET /api/v1/users/me).
3. **Given** the user is a System Admin or Tenant Admin (or has permission to access User Management), **When** they view the platform hub, **Then** the User Management card is visible, shows real metrics (e.g. from GET /api/v1/tenants and/or users/me or existing 007 APIs as defined in the codebase), and provides an actionable control (e.g. "Manage") that navigates to the User Management entry point (e.g. /usermanagement/dashboard).
4. **Given** the user views the platform hub, **When** they look at the Asset Monitoring, Reports and Analytics, and Alerts and Notifications cards, **Then** those three cards are shown to all users with the "Coming Soon" treatment as in the Figma Make design (e.g. grey/disabled-style button and "Coming Soon" pill or badge).
5. **Given** the user does not have permission to access User Management, **When** they view the platform hub, **Then** the User Management card is visible but shows the "Coming Soon" treatment (disabled-style button, pill/badge) like the other three cards; the other three cards remain visible with "Coming Soon" treatment. (Permitted users see the User Management card with real metrics and "Manage.")
6. **Given** the implemented platform hub, **When** compared to the Figma MCP screenshot of the PlatformDashboard, **Then** layout, spacing, typography, card style, and visual hierarchy match the design, with only the allowed changes (real user name, real metrics, project logo, existing route and permissions).

---

### Edge Cases

- **User name unavailable**: If the current user's name cannot be resolved (e.g. API not yet loaded or error), show a fallback greeting (e.g. "Welcome back" or "Welcome back, Guest") without breaking the layout.
- **Loading (APIs in progress)**: While users/me or tenants (or other metric APIs) are in progress, the hub shows the full layout immediately with placeholders for the greeting and metrics (e.g. "Welcome back, …", "0" or skeleton); once data arrives, replace placeholders with real values. No full-page loading spinner required.
- **Metrics API failure**: If GET /api/v1/tenants or other metric APIs fail, the User Management card and/or quick stats row may show placeholder or zero values, or a neutral state; the page layout and other cards remain correct and the hub remains usable.
- **Permission boundary**: Users without access to User Management see the User Management card with the same "Coming Soon" treatment (disabled-style button, pill/badge) as the other three cards; they do not see real metrics or an actionable "Manage" control. Behavior must be consistent with FRD role-based visibility.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The platform hub at route `/platform` MUST replicate the layout and visuals of the Figma Make PlatformDashboard screen (spacing, typography, card style, visual hierarchy). The Figma MCP screenshot for the platform dashboard SHALL be used as the visual source of truth during implementation.
- **FR-002**: The platform hub MUST display exactly four module cards in this order: (1) User Management, (2) Asset Monitoring, (3) Reports and Analytics, (4) Alerts and Notifications, and a quick stats row below the cards (layout, labels, styling per Figma Make PlatformDashboard). Values for the User Management card and quick stats row MUST come from real data; the choice of which existing 007 APIs to use (e.g. list totalCount, users/me) is left to the implementation.
- **FR-003**: The User Management card MUST be visible to all users who can access the platform hub. For users who have permission to access User Management (e.g. System Admin and Tenant Admin per FRD), it MUST show real metrics and an actionable control that navigates to the User Management entry point (e.g. /usermanagement/dashboard). For users without that permission, the card MUST show the same "Coming Soon" treatment (disabled-style button, pill/badge) as the other three cards. The source of metrics (e.g. list API totalCount, GET /api/v1/users/me, or other existing 007 APIs) is left to the implementation.
- **FR-004**: The Asset Monitoring, Reports and Analytics, and Alerts and Notifications cards MUST be shown to all users who can access the platform hub and MUST display the "Coming Soon" treatment as in the Figma Make design (e.g. disabled-style button and "Coming Soon" pill/badge).
- **FR-005**: The platform hub MUST display a greeting that includes the current user's name (e.g. "Welcome back, {name}"), using data from the existing auth context or GET /api/v1/users/me (or equivalent). While that data is loading, the full hub layout MUST be shown with a placeholder in the greeting (e.g. "Welcome back, …"); metrics and quick stats MAY show placeholders (e.g. "0" or skeleton) until their APIs resolve.
- **FR-006**: Implementation MUST use Figma MCP get_design_context and get_screenshot for the platform dashboard (fileKey `v8mznlVYCEG66BxD6UVqK2`; reference PlatformDashboard) and treat the screenshot as the visual source of truth. An implementation note (e.g. FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md) MAY be produced to document layout structure, colors, typography, spacing, and content order for implementers.
- **FR-007**: Only the platform hub page MAY be changed; login, User Management shell, and all entity screens (tenants, users, groups, roles, permissions, audit) MUST NOT be modified as part of this feature.
- **FR-008**: Allowed deviations from the design are limited to: wiring to auth context and APIs (GET /api/v1/users/me, GET /api/v1/tenants for metrics), using the project logo from `frontend/src/assets/`, and keeping the existing route `/platform` and permission-based visibility rules.

### Key Entities

- **Current user**: The authenticated user viewing the platform hub; name and permissions are used for the greeting and for showing or hiding the User Management card.
- **Module card**: A card representing a platform module (User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications); each has a title, description, optional metrics, and an action (Manage vs Coming Soon) per the design.
- **Quick stats row**: A row of stat tiles below the four module cards (e.g. Active Tenants, Total Users, User Groups, Active Roles); layout, labels, and styling per Figma Make PlatformDashboard; values from real APIs where applicable.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A stakeholder comparing the implemented platform hub to the Figma Make PlatformDashboard (via Figma MCP screenshot) can confirm that layout, spacing, typography, card style, quick stats row, and visual hierarchy match the design, with only the allowed changes (real user name, real metrics, project logo, existing route and permissions).
- **SC-002**: The platform hub displays four module cards in the correct order and a quick stats row below them; for permitted users the User Management card shows real metrics and working navigation; for users without permission it shows "Coming Soon" treatment; the other three cards show "Coming Soon" to all users; quick stats values are from real APIs where applicable.
- **SC-003**: The greeting on the platform hub uses the current user's name from the auth context or users/me API under normal conditions.
- **SC-004**: No changes are made to the login page, User Management shell, or any entity screens (tenants, users, groups, roles, permissions, audit); the only modified surface is the platform hub page at `/platform`.
- **SC-005**: Implementers have used (or can use) Figma MCP get_design_context and get_screenshot for the platform dashboard to validate visual fidelity during implementation.

## Assumptions

- The route `/platform` already exists and is protected per existing application routing; this feature updates only the content of that page.
- GET /api/v1/users/me (or equivalent) and GET /api/v1/tenants (or equivalent) are available; the implementation may use these or other existing 007 APIs (e.g. list endpoints with totalCount) to supply the greeting and User Management/quick stats metrics. Permission checks for User Management access align with the FRD (e.g. System Admin, Tenant Admin).
- The project uses an auth context that exposes the current user (e.g. name, permissions or roles) for the greeting and visibility rules.
- Figma MCP get_design_context and get_screenshot can be used with the Figma Make file (fileKey `v8mznlVYCEG66BxD6UVqK2`) to obtain the PlatformDashboard design and screenshot; for Make files, nodeId `0:1` returns resource links including PlatformDashboard.
- Logo and assets under `frontend/src/assets/` are available for use on the platform hub if the design includes branding.
- Accessibility for the platform hub follows existing application or project standards; this spec does not introduce a new accessibility requirement.

## References

- **FRD**: CMMS User Management Module FRD (`ref_docs/frd + ldm/CMMS_User_Management_FRD.md`, `ref_docs/frd + ldm/CMMS – User Management Module – FRD 1.pdf`) — platform hub behaviour, role-based visibility.
- **Figma Make design**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) — PlatformDashboard screen (`src/app/pages/PlatformDashboard.tsx` in Make app) as source of truth.
- **API contracts**: `specs/007-user-management-api/contracts/` (users-api.md, tenants-api.md, audit-logs-api.md, roles-api.md, user-groups-api.md, permissions-api.md); request-schema updates: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`. Current codebase for latest GET /api/v1/users/me and GET /api/v1/tenants usage.
- **Pattern**: `ref_docs/speckit + figma mcp learnings/HOW_LOGIN_PHASE_010_WORKED.md` — replicate-not-adapt; implementation note; get_design_context and get_screenshot.
- **Frontend plan**: `ref_docs/prompts phase wise/frontend plans/01-platform-dashboard-figma-make.md`.
