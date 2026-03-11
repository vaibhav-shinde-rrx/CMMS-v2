# Tasks: User Management Shell and Dashboard — Figma Make Alignment

**Input**: Design documents from `specs/013-um-shell-dashboard-figma/`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md  
**References**: Figma Make [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`); 007 API contracts `specs/007-user-management-api/contracts/`; updatedAt rules `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`

**Organization**: Tasks are grouped by user story (US1 Shell layout, US2 Topbar/Subheader content, US3 Dashboard page) so each story can be implemented and tested independently.

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Frontend**: `frontend/src/` — components under `frontend/src/components/layout/`, pages under `frontend/src/pages/usermanagement/`, assets under `frontend/src/assets/`
- **Spec/docs**: `specs/013-um-shell-dashboard-figma/` for implementation notes and references

---

## Phase 1: Setup (Design Reference and Implementation Notes)

**Purpose**: Capture Figma Make shell and dashboard as visual source of truth and document layout so implementation can replicate the design.

- [ ] T001 [P] Run Figma MCP get_design_context and get_screenshot for MainLayout (shell) in Figma Make file (fileKey v8mznlVYCEG66BxD6UVqK2); use nodeId that corresponds to MainLayout/shell in the Make app
- [ ] T002 [P] Run Figma MCP get_design_context and get_screenshot for Dashboard page in Figma Make file (fileKey v8mznlVYCEG66BxD6UVqK2); use nodeId that corresponds to Dashboard in the Make app
- [ ] T003 [US1] Create FIGMA_MAKE_UM_SHELL_IMPLEMENTATION_NOTE.md in specs/013-um-shell-dashboard-figma/ documenting shell layout: two-band header (topbar: logo, bell, avatar; subheader: breadcrumbs, tenant selector), navy sidebar, nav items, main content area, Back to Platform, plus colors, typography, spacing, content order from design/screenshot
- [ ] T004 [US3] Create FIGMA_MAKE_UM_DASHBOARD_IMPLEMENTATION_NOTE.md in specs/013-um-shell-dashboard-figma/ documenting dashboard layout: content sections (e.g. recent activity, system health, tenant overview), structure, colors, typography, spacing from design/screenshot
- [ ] T005 Verify project logo exists in frontend/src/assets/ or ref_docs/svg/ and is usable from frontend (copy to frontend/src/assets/ if needed per spec FR-006)

---

## Phase 2: Foundational (Entry Points and Prerequisites)

**Purpose**: Confirm frontend runs and UM shell/dashboard files exist so user story work can start.

**Checkpoint**: Foundation ready — user story implementation can begin

- [ ] T006 Verify frontend/src/components/layout/UserManagementShell.tsx and frontend/src/pages/usermanagement/DashboardPage.tsx exist; run `cd frontend && npm run dev` and confirm /usermanagement/dashboard loads with existing 008 shell and dashboard

---

## Phase 3: User Story 1 — User Management Shell Matches Design (Priority: P1) — MVP

**Goal**: Shell has navy sidebar, topbar band, subheader band, breadcrumbs area, main content, Back to Platform, logo; nav by permission; no Demo Mode; layout replicates Figma Make per implementation note.

**Independent Test**: Log in as System Admin or Tenant Admin, open User Management module; verify navy sidebar, topbar (logo, bell, avatar), subheader (breadcrumbs, tenant selector area), main content, Back to Platform → /platform, logo from assets; no Demo Mode; nav entries only for permitted screens.

### Implementation for User Story 1

- [ ] T007 [US1] Refactor frontend/src/components/layout/UserManagementShell.tsx to two-band header: add topbar row (logo, bell icon, avatar) and subheader row (breadcrumbs, tenant selector slot) per FIGMA_MAKE_UM_SHELL_IMPLEMENTATION_NOTE.md; keep sidebar and main content area
- [ ] T008 [US1] Apply navy sidebar styling to the sidebar in frontend/src/components/layout/UserManagementShell.tsx (e.g. bg-primary or design-system navy #0d1f3c) and ensure nav links (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs) and Back to Platform link are present; remove any Demo Mode toggle if present
- [ ] T009 [US1] Implement breadcrumbs in the subheader in frontend/src/components/layout/UserManagementShell.tsx: labels from Figma Make or derived from current route (e.g. User Management > [page name]) using TanStack Router location; document in implementation note if pattern differs
- [ ] T010 [US1] Ensure logo in topbar is sourced from frontend/src/assets/ (or project-designated ref) in frontend/src/components/layout/UserManagementShell.tsx; no placeholder or design-only art (FR-006)
- [ ] T011 [US1] Ensure main content area in frontend/src/components/layout/UserManagementShell.tsx is scrollable and renders route outlet; layout matches Figma Make shell structure from implementation note

**Checkpoint**: User Story 1 complete — shell layout (two-band header, navy sidebar, breadcrumbs, Back to Platform, logo) matches design; can validate visually against screenshot

---

## Phase 4: User Story 2 — Topbar and Subheader: User Menu, Tenant Selector (Priority: P1)

**Goal**: Topbar has working logo, bell (icon; placeholder behaviour ok), avatar that opens user menu (name, email, role label, Sign Out); subheader has breadcrumbs and tenant selector dropdown (System Admin only, GET /api/v1/tenants, selection persisted in TenantScopeContext); Sign Out clears session and redirects to login.

**Independent Test**: As System Admin: topbar shows logo, bell, avatar; subheader shows breadcrumbs and tenant selector populated from API; select tenant and navigate to Tenants/Users and confirm scoping. As Tenant Admin: no tenant selector (or fixed tenant). As any admin: open avatar menu → name, email, role label, Sign Out; Sign Out → redirect to login.

### Implementation for User Story 2

- [ ] T012 [US2] Implement user menu (avatar dropdown) in frontend/src/components/layout/UserManagementShell.tsx: show current user name, email, role label from AuthContext (GET /api/v1/users/me); include Sign Out that calls logout and redirects to /login; use shadcn/ui DropdownMenu or equivalent
- [ ] T013 [US2] Add bell (notifications) icon in topbar in frontend/src/components/layout/UserManagementShell.tsx; behaviour: placeholder (icon only) or link to future route; no new backend APIs (research §6)
- [ ] T014 [US2] Implement tenant selector dropdown in subheader in frontend/src/components/layout/UserManagementShell.tsx: visible only when user is System Admin (user?.is_system_user); populate options via GET /api/v1/tenants using generated client (frontend/src/client/); contract specs/007-user-management-api/contracts/tenants-api.md
- [ ] T015 [US2] Wire tenant selector selection to TenantScopeContext in frontend/src/components/layout/UserManagementShell.tsx: on change call setSelectedTenantId; ensure selected value is persisted for session so list views and dashboard stay scoped (FR-003)
- [ ] T016 [US2] Handle tenant list load failure in frontend/src/components/layout/UserManagementShell.tsx: show empty or error state in tenant selector dropdown; rest of shell remains usable (spec edge case)
- [ ] T017 [US2] For Tenant Admin and Standard User in frontend/src/components/layout/UserManagementShell.tsx: do not render tenant selector (or show only fixed tenant context); reuse existing permission/role checks from AuthContext

**Checkpoint**: User Story 2 complete — user menu and tenant selector work; Sign Out and tenant persistence verified

---

## Phase 5: User Story 3 — User Management Dashboard Page Matches Design (Priority: P1)

**Goal**: Dashboard page at /usermanagement/dashboard replicates Figma Make layout and content structure (e.g. recent activity, system health, tenant overview); data from existing 007 APIs only; per-widget loading (placeholder/skeleton) and per-widget error/empty state; layout-first, no full-page spinner.

**Independent Test**: Open User Management dashboard as System Admin or Tenant Admin; layout and sections match Figma Make; data loads from APIs (audit-logs, tenants, health if any); loading shows per-widget placeholder; on API failure one section shows error/empty, rest usable; Standard User cannot access dashboard.

### Implementation for User Story 3

- [ ] T018 [US3] Refactor frontend/src/pages/usermanagement/DashboardPage.tsx to match layout and content structure from FIGMA_MAKE_UM_DASHBOARD_IMPLEMENTATION_NOTE.md (sections e.g. recent activity, system health, tenant overview); use same shell topbar/subheader (already in UserManagementShell)
- [ ] T019 [US3] Implement dashboard sections in frontend/src/pages/usermanagement/DashboardPage.tsx: source data from existing APIs only — recent activity from GET /api/v1/audit-logs (contract specs/007-user-management-api/contracts/audit-logs-api.md), tenant overview from GET /api/v1/tenants (contract tenants-api.md), system health from GET /health if project exposes it; sections without backend show placeholder or empty state (FR-010)
- [ ] T020 [US3] Add per-widget loading and error handling in frontend/src/pages/usermanagement/DashboardPage.tsx: full layout visible; each section shows placeholder or skeleton while loading; on section API failure show inline error or empty state for that section only; rest of dashboard usable (FR-011)
- [ ] T021 [US3] Ensure dashboard uses TenantScopeContext for tenant-scoped data (e.g. audit-logs, users) where applicable in frontend/src/pages/usermanagement/DashboardPage.tsx; use generated client frontend/src/client/ for all API calls
- [ ] T022 [US3] Validate dashboard page against Figma Make Dashboard screenshot: layout, spacing, typography, section order match; no changes to login, platform hub, or entity screens (FR-008)

**Checkpoint**: User Story 3 complete — dashboard replicates design and wires to 007 APIs; per-widget loading/error in place

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation and scope guardrails.

- [ ] T023 Confirm login page (frontend route /login), platform hub (frontend route /platform), and entity screens (e.g. frontend/src/pages/usermanagement/ for tenants, users, groups, roles, permissions, audit-logs) are unchanged in layout and behaviour; only UserManagementShell and DashboardPage were modified (FR-008, SC-004)
- [ ] T024 Run quickstart validation from specs/013-um-shell-dashboard-figma/quickstart.md: login as System Admin and Tenant Admin, verify shell (topbar, subheader, sidebar, user menu, tenant selector), dashboard layout and data, Back to Platform, Sign Out; confirm permission-based nav and tenant selector visibility (SC-005)
- [ ] T025 [P] Code cleanup: remove any obsolete single-header or demo-mode remnants in frontend/src/components/layout/UserManagementShell.tsx; ensure ESLint and TypeScript pass for modified files

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies — start immediately; T001–T002 can run in parallel; T003–T004 after screenshots; T005 any time
- **Phase 2 (Foundational)**: Depends on Phase 1 (implementation notes optional but recommended before coding); blocks Phases 3–5
- **Phase 3 (US1)**: Depends on Phase 2; blocks US2 and US3 (shell structure must exist before wiring topbar/subheader and before dashboard content)
- **Phase 4 (US2)**: Depends on Phase 3 (topbar and subheader bands exist); can run after T007–T011
- **Phase 5 (US3)**: Depends on Phase 3 (main content area exists); can run in parallel with Phase 4 after Phase 3 complete
- **Phase 6 (Polish)**: Depends on Phases 3, 4, 5 complete

### User Story Dependencies

- **US1 (Shell layout)**: No dependency on US2/US3; must complete before US2 and US3 (they add content to shell)
- **US2 (Topbar/Subheader content)**: Depends on US1; independent of US3
- **US3 (Dashboard page)**: Depends on US1; independent of US2

### Parallel Opportunities

- T001 and T002 (Figma design context/screenshot for shell and dashboard) can run in parallel
- T003 and T004 (implementation notes) can run in parallel after T001–T002
- After Phase 3 complete: Phase 4 (US2) and Phase 5 (US3) can be done in parallel by different implementers
- T025 (cleanup) can run in parallel with T023–T024

---

## Parallel Example: After Phase 3

```text
# Developer A: User Story 2 (topbar/subheader content)
T012–T017: User menu, bell, tenant selector, TenantScopeContext, error handling, Tenant Admin visibility

# Developer B: User Story 3 (dashboard page)
T018–T022: Dashboard layout, API-wired sections, per-widget loading/error, TenantScope, screenshot validation
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup (design capture + implementation notes + assets)
2. Complete Phase 2: Foundational (verify entry points)
3. Complete Phase 3: User Story 1 (shell layout)
4. **STOP and VALIDATE**: Compare shell to Figma Make screenshot; Back to Platform, logo, navy sidebar, two-band header, breadcrumbs present
5. Demo shell-only increment if needed

### Incremental Delivery

1. Setup + Foundational → design reference and notes ready
2. Add US1 → shell matches design → validate (MVP shell)
3. Add US2 → user menu and tenant selector working → validate
4. Add US3 → dashboard matches design and APIs → validate
5. Polish → quickstart and scope check

### References (No Missing Details)

- **Figma Make**: https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface (fileKey `v8mznlVYCEG66BxD6UVqK2`)
- **007 API contracts**: `specs/007-user-management-api/contracts/` (tenants-api.md, users-api.md, user-groups-api.md, roles-api.md, permissions-api.md, audit-logs-api.md)
- **updatedAt / request schemas**: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`
- **013 contracts**: `specs/013-um-shell-dashboard-figma/contracts/um-shell-dashboard-api-consumption.md`
- **Design system**: `.specify/memory/design-system.md`
- **Existing shell**: `frontend/src/components/layout/UserManagementShell.tsx`
- **Existing dashboard**: `frontend/src/pages/usermanagement/DashboardPage.tsx`
- **Auth**: `frontend/src/contexts/AuthContext`; **Tenant scope**: `frontend/src/contexts/TenantScopeContext`; **Client**: `frontend/src/client/`

---

## Notes

- [P] tasks = different files or independent steps; safe to run in parallel
- [USn] label maps task to user story for traceability
- Each user story is independently testable per spec acceptance scenarios
- No new backend APIs; all data from existing 007 and project endpoints via generated client
- Tests not generated (spec does not explicitly request test tasks)
