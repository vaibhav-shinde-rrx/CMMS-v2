# Tasks: Platform Hub — Figma Make Design Fidelity

**Input**: Design documents from `specs/011-platform-hub-figma/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/platform-hub-api-consumption.md  
**Design source**: [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`). **PlatformDashboard** screen = UI source of truth; replicate layout and visuals as-is (allowed changes: wire auth/APIs, project logo, route/permissions per spec).

**Organization**: Single user story (US1). Tasks ordered so design reference and implementation note are in place before UI implementation. Follow the same design aesthetic from the Figma Make design.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[US1]**: User Story 1 — View Platform Hub Matching Design (P1)
- All paths are under repository root; frontend work under `frontend/`

## Path Conventions

- **Frontend**: `frontend/src/` (pages, components, contexts, assets), `frontend/tests/`
- **Platform hub page**: `frontend/src/pages/PlatformHubPage.tsx` (or equivalent component rendering route `/platform` per project)
- **Assets**: `frontend/src/assets/` (project logo per spec)

---

## Phase 1: Setup (Design reference & assets)

**Purpose**: Ensure design source is available so implementation can match Figma Make PlatformDashboard UI as-is.

- [x] T001 Obtain and document the Figma Make platform dashboard reference for implementation: use Figma MCP `get_design_context` and `get_screenshot` for the platform dashboard (fileKey `v8mznlVYCEG66BxD6UVqK2`; for Make files use nodeId `0:1` and reference PlatformDashboard from the design context). Save or reference the screenshot so implementers can replicate the UI as-is in `frontend/src/pages/PlatformHubPage.tsx` (or equivalent platform hub page).
- [x] T002 [P] Ensure project logo is available: verify `frontend/src/assets/` contains the logo asset(s) used for branding on the hub (if the design includes it); add or link per project convention if missing. See spec Allowed Changes and plan.

---

## Phase 2: Foundational (Implementation note)

**Purpose**: Single reference for layout, colors, typography, spacing, and content order so the hub replicates the Figma Make design aesthetic.

**⚠️ CRITICAL**: User story implementation (Phase 3) depends on this phase.

- [x] T003 Using the Figma Make PlatformDashboard design context and screenshot (fileKey `v8mznlVYCEG66BxD6UVqK2`), produce `specs/011-platform-hub-figma/FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md` documenting: layout structure (header, four-card grid, quick stats row), colors (card borders, icon backgrounds, button states, Coming Soon treatment), typography (sizes, weights for title, description, stats, CTA), spacing (padding, gaps, margins), responsive behavior (grid breakpoints), and content order (header copy, card order, quick stats labels). Reference `ref_docs/speckit + figma mcp learnings/HOW_LOGIN_PHASE_010_WORKED.md` and `specs/010-login-landing/FIGMA_MAKE_LOGIN_IMPLEMENTATION_NOTE.md` for format. This note is the primary reference for implementing the hub to match the Figma Make design aesthetic.

---

## Phase 3: User Story 1 — View Platform Hub Matching Design (Priority: P1) — MVP

**Goal**: Authenticated user sees the platform hub at `/platform` that replicates the Figma Make PlatformDashboard: greeting "Welcome back, {name}", four module cards in order (User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications), quick stats row below; User Management card shows real metrics and "Manage" for permitted users and "Coming Soon" for others; other three cards always "Coming Soon"; layout-first loading with placeholders. No changes to login, shell, or entity screens.

**Independent Test**: Log in, open `/platform`. Confirm four cards in order and quick stats row; layout, spacing, typography, card style match Figma Make screenshot. Greeting uses current user name. As System Admin or Tenant Admin: User Management card shows real metrics and "Manage" → /usermanagement/dashboard. As user without UM permission: all four cards visible, User Management in "Coming Soon" treatment. Quick stats show real values when loaded. Compare implemented page to Figma MCP screenshot for visual fidelity.

### Implementation for User Story 1

- [x] T004 [US1] Implement platform hub page shell in `frontend/src/pages/PlatformHubPage.tsx` (or equivalent): root container (max-width, padding per implementation note), header area with title and greeting placeholder ("Welcome back, …"), grid for four module cards (order: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications), and quick stats row placeholder below. Use layout and spacing from `specs/011-platform-hub-figma/FIGMA_MAKE_PLATFORM_DASHBOARD_IMPLEMENTATION_NOTE.md` to match Figma Make design aesthetic.
- [x] T005 [US1] Apply Figma Make card styling in `frontend/src/pages/PlatformHubPage.tsx`: card container (e.g. rounded-2xl, border, shadow per note), icon area (size, rounded-xl, iconBg/iconColor per design), title and description typography, stats row layout, and CTA button styles (primary green for "Manage", grey disabled + "Coming Soon" pill for unavailable). Match colors and typography from the implementation note so the design aesthetic is preserved.
- [x] T006 [US1] Wire greeting in `frontend/src/pages/PlatformHubPage.tsx`: use AuthContext or GET /api/v1/users/me to get current user display name; show "Welcome back, {name}" (first name or full name per project). While loading show "Welcome back, …"; on error/unavailable show "Welcome back" or "Welcome back, Guest" per spec edge case. See `specs/011-platform-hub-figma/contracts/platform-hub-api-consumption.md`.
- [x] T007 [US1] Implement four module cards in `frontend/src/pages/PlatformHubPage.tsx`: fixed order (1) User Management, (2) Asset Monitoring, (3) Reports and Analytics, (4) Alerts and Notifications; titles, descriptions, and Lucide icons (Users, Monitor, BarChart3, Bell) per data-model.md and implementation note. For User Management: derive `available` from permission check (System Admin / Tenant Admin or existing app permission). For all four: render "Coming Soon" treatment (disabled-style button, pill/badge) when `available === false`; render "Manage" and link to /usermanagement/dashboard (or equivalent) for User Management when `available === true`. Other three cards always `available === false`. Do not change login, shell, or entity screens.
- [x] T008 [US1] Wire User Management card metrics and navigation in `frontend/src/pages/PlatformHubPage.tsx`: when user has permission, fetch counts from existing 007 APIs (e.g. GET /api/v1/tenants, GET /api/v1/users, user-groups, roles for totalCount per implementation choice in `specs/011-platform-hub-figma/contracts/platform-hub-api-consumption.md`). Display real values in the User Management card stats; show placeholders (e.g. "0" or skeleton) while loading. "Manage" button navigates to `/usermanagement/dashboard` or project equivalent. On API failure show placeholder or zero; page remains usable.
- [x] T009 [US1] Implement quick stats row in `frontend/src/pages/PlatformHubPage.tsx`: layout and labels (Active Tenants, Total Users, User Groups, Active Roles) per Figma Make design and implementation note; icons and styling (Building2, Users, Activity, ShieldCheck and color/bg classes). Wire values from same 007 API choice as User Management card (totalCount or users/me); show placeholders (e.g. 0 or skeleton) while loading. Grid responsive (e.g. 2 cols mobile, 4 cols desktop) per implementation note.
- [x] T010 [US1] Enforce layout-first loading in `frontend/src/pages/PlatformHubPage.tsx`: render full hub layout (header, four cards, quick stats row) immediately; greeting and all metrics show placeholders until users/me and metric APIs resolve, then replace with real data. No full-page spinner. Per spec FR-005 and research.md.
- [x] T011 [US1] If the Figma Make PlatformDashboard design includes branding (logo) on the hub, add it in `frontend/src/pages/PlatformHubPage.tsx` using the project logo from `frontend/src/assets/` per spec Allowed Changes. If the design does not show a logo on the hub, skip or omit.
- [x] T012 [US1] Validate platform hub against Figma Make: compare `frontend/src/pages/PlatformHubPage.tsx` output to the Figma MCP screenshot of the PlatformDashboard (fileKey `v8mznlVYCEG66BxD6UVqK2`). Confirm layout, spacing, typography, card style, quick stats row, and visual hierarchy match the design aesthetic, with only the allowed changes (real user name, real metrics, project logo, existing route and permissions). Fix any drift.

**Checkpoint**: User Story 1 is complete. Platform hub at `/platform` matches Figma Make PlatformDashboard design aesthetic, shows four cards in order and quick stats row, greeting from auth/users/me, permission-based User Management card (real metrics + Manage vs Coming Soon), layout-first loading, and no changes to login, shell, or entity screens.

---

## Phase 4: Polish & Cross-Cutting

**Purpose**: Optional E2E and final validation.

- [ ] T013 [P] Optional: Add a Playwright E2E test in `frontend/tests/` that loads `/platform` (authenticated), asserts four cards and quick stats row are present, greeting contains user name, and (as permitted user) User Management card has "Manage" and navigates to User Management. Run against running backend per `specs/011-platform-hub-figma/quickstart.md`.
- [ ] T014 Run quickstart validation: start backend and frontend per `specs/011-platform-hub-figma/quickstart.md`, open `/platform` after login, verify layout matches Figma Make PlatformDashboard (four cards, quick stats, greeting, permission-based card content, loading placeholders), and confirm no changes to login, shell, or entity screens.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately. T001 and T002 can be done in parallel.
- **Phase 2 (Foundational)**: Depends on Phase 1 (design reference available). T003 uses screenshot and design context from T001.
- **Phase 3 (US1)**: Depends on Phase 2. T004–T012 use the implementation note from T003. T004 (shell) before T005 (styling); T005 before T006–T009 (wiring); T010 (loading) can be done with T006–T009; T011 and T012 after main content and wiring.
- **Phase 4 (Polish)**: Depends on Phase 3. T013 is optional; T014 runs last.

### User Story Dependencies

- **User Story 1 (P1)** is the only story. It depends on Phase 1 and Phase 2. No other user stories in this feature.

### Within User Story 1

- T004 (shell) before T005 (styling); T005 before content and wiring so styling is consistent.
- T006 (greeting), T007 (cards), T008 (UM metrics), T009 (quick stats), T010 (loading) can be sequenced: T007 then T006, T008, T009, T010 in parallel or small batches.
- T011 (logo) and T012 (screenshot validation) after T004–T010.

### Parallel Opportunities

- **Phase 1**: T001 and T002 can run in parallel.
- **Phase 3**: After T004–T005, T006 (greeting), T008 (UM metrics), T009 (quick stats) can progress in parallel where they touch different parts of the same file; T010 (loading) ties them together. T011 and T012 can run in parallel after core implementation.

---

## Parallel Example: User Story 1

```text
# After T004 (shell) and T005 (styling):
T006: Greeting wiring in frontend/src/pages/PlatformHubPage.tsx
T007: Four cards structure and Coming Soon treatment in frontend/src/pages/PlatformHubPage.tsx
T008: User Management card metrics and Manage link in frontend/src/pages/PlatformHubPage.tsx
T009: Quick stats row in frontend/src/pages/PlatformHubPage.tsx

# After T006–T009:
T010: Layout-first loading placeholders in frontend/src/pages/PlatformHubPage.tsx
T011: Logo in frontend/src/pages/PlatformHubPage.tsx (if in design)
T012: Screenshot validation
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Complete Phase 1: Setup (design reference + assets).
2. Complete Phase 2: Foundational (implementation note so design aesthetic is documented).
3. Complete Phase 3: User Story 1 (hub page matching Figma Make design).
4. **STOP and VALIDATE**: Compare hub to Figma MCP screenshot; run quickstart verification.
5. Optionally add T013 (E2E) and run T014.

### Incremental Delivery

- This feature has one user story. Delivering Phase 1 + 2 + 3 completes the MVP (platform hub with Figma Make design fidelity). Phase 4 adds optional E2E and final validation.

### Design Aesthetic (Figma Make)

- Every UI task (T004, T005, T007, T009, T011, T012) MUST reference the [Figma Make PlatformDashboard](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) and the implementation note so spacing, typography, card style, and visual hierarchy match the design. Use `get_design_context` and `get_screenshot` (fileKey `v8mznlVYCEG66BxD6UVqK2`) as the visual source of truth.

---

## Notes

- [P] tasks = different files or independent subtasks; no dependencies on incomplete work.
- [US1] labels map tasks to User Story 1 for traceability.
- Paths assume platform hub page lives at `frontend/src/pages/PlatformHubPage.tsx` or the project’s equivalent file for route `/platform`; adjust name if the codebase uses a different file.
- Spec and plan: only the platform hub page is changed; do not modify login, User Management shell, or entity screens (tenants, users, groups, roles, permissions, audit).
- API usage: follow `specs/007-user-management-api/contracts/` and `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md` when calling users/me or list endpoints.
