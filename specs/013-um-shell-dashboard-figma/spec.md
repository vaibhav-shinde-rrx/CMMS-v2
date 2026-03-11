# Feature Specification: User Management Shell and Dashboard — Figma Make Alignment

**Feature Branch**: `013-um-shell-dashboard-figma`  
**Created**: 2026-03-11  
**Status**: Draft  
**Input**: User description: "I am updating only the User Management shell (sidebar, header, breadcrumbs, nav, tenant selector, user menu) and the User Management dashboard page to match the Figma Make design. Do not change login, platform hub, or entity screens (tenants, users, groups, roles) in this spec."

## Design source

- **Figma Make**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (fileKey `v8mznlVYCEG66BxD6UVqK2`).
- **Scope**: Main layout (shell) and dashboard content for the User Management module. Layout and visuals must **replicate** the design; implementation must not merely "adapt" but match the design reference. Screenshots from the design (obtained via design-context and screenshot tools) are the visual source of truth during implementation.

## In scope vs out of scope

| In scope | Out of scope |
|----------|--------------|
| User Management **shell**: sidebar, header, subheader, breadcrumbs, side navigation, main content area | Login page |
| Tenant selector in header (System Admin only) | Platform hub page |
| User menu: name, email, role label, Sign Out | Entity screens: Tenants, Users, User Groups, Roles, Permissions, Audit Logs |
| "Back to Platform" link to /platform | |
| Logo from project assets | |
| User Management **dashboard** page: layout, topbar, content (e.g. recent activity, system health, tenant overview) | |
| No "Demo Mode" toggle | |

## Clarifications

### Session 2026-03-11

- Q: How should "recent activity," "system health," and "tenant overview" dashboard sections be defined and implemented? → A: Figma Make defines which sections/widgets exist and their layout; data for each section comes from existing backend APIs that fit (e.g. audit, tenants, health if any); no new APIs; sections without a backend equivalent show placeholder or empty state so layout still matches the design.
- Q: What should the user see while dashboard data is loading, and when a section's data fails to load? → A: Match Figma Make if it shows loading/error; otherwise layout-first with per-widget placeholder or skeleton while loading, and inline error or empty state on failure so the rest of the dashboard remains usable.
- Q: Should the selected tenant be persisted across navigation within the User Management module? → A: Yes; persist for the session (e.g. context/state) so list views and dashboard stay scoped when navigating within User Management.
- Q: How should breadcrumb labels be determined? → A: Match Figma Make exactly; if the design does not define a pattern, derive from current route (e.g. User Management > [page name]).
- Q: How should the header and subheader be defined relative to the design? → A: Two bands. Topbar: logo + bell + avatar/user menu. Subheader: breadcrumbs + tenant selector dropdown.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - User Management Shell Matches Design (Priority: P1)

An administrator (System Admin or Tenant Admin) who has access to the User Management module opens the module and sees the shell: a navy sidebar with navigation (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs), a topbar/header with branding, breadcrumbs, and a main content area. The sidebar, header, subheader, breadcrumbs, and layout match the Figma Make design. There is no "Demo Mode" toggle. "Back to Platform" is present and links to the platform hub. The logo comes from the project’s designated assets.

**Why this priority**: The shell defines the frame for all User Management screens; alignment with the design establishes consistency and trust.

**Independent Test**: Log in as System Admin or Tenant Admin, navigate to the User Management module, and verify that the shell’s layout, colors (e.g. navy sidebar), structure (topbar, subheader, sidebar, main content), branding, and "Back to Platform" match the design reference; confirm no Demo Mode toggle is visible.

**Acceptance Scenarios**:

1. **Given** an authenticated System Admin or Tenant Admin, **When** they open the User Management module, **Then** they see a shell with a navy sidebar, topbar (logo, bell, avatar), subheader (breadcrumbs, tenant selector for System Admin), and main content area that replicate the Figma Make layout and visuals.
2. **Given** the same user, **When** they view the sidebar, **Then** navigation entries (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs) are shown only for which they have permission; no "Demo Mode" toggle is present.
3. **Given** the same user, **When** they use "Back to Platform", **Then** they are taken to the platform hub route (e.g. /platform).
4. **Given** the same user, **When** they view the shell, **Then** the logo is sourced from the project’s designated assets (e.g. frontend or ref assets), not placeholder or design-only art.

---

### User Story 2 - Topbar and Subheader: User Menu, Tenant Selector (Priority: P1)

In the User Management shell, the topbar contains the logo, bell (notifications), and avatar/user menu; the subheader contains breadcrumbs and a tenant selector dropdown. The tenant selector is visible only to System Admin and is populated with tenant data from the system. The user menu shows the current user’s name, email, role label (from the system), and Sign Out. Selecting a tenant scopes subsequent list views where applicable. Sign Out clears the session and redirects to the login page.

**Why this priority**: Correct role-based header behaviour and session handling are required for safe, multi-tenant use.

**Independent Test**: As System Admin, verify topbar (logo, bell, user menu) and subheader (breadcrumbs, tenant selector) are present and tenant selector is populated; as Tenant Admin, verify tenant selector is not shown (or only fixed tenant). As any admin, verify user menu shows name, email, role label, and Sign Out, and that Sign Out clears the session and redirects to login.

**Acceptance Scenarios**:

1. **Given** a System Admin in the User Management shell, **When** they view the topbar and subheader, **Then** they see the topbar (logo, bell, avatar) and subheader with breadcrumbs and a tenant selector dropdown populated with tenant data from the system; selecting a tenant scopes list views where applicable.
2. **Given** a Tenant Admin in the User Management shell, **When** they view the subheader, **Then** they do not see a tenant selector (or see only their fixed tenant context).
3. **Given** any authenticated user in the User Management shell, **When** they open the user menu (avatar in topbar), **Then** they see their name, email, role label (from the system), and Sign Out.
4. **Given** the same user, **When** they choose Sign Out, **Then** the session is cleared and they are redirected to the login page.

---

### User Story 3 - User Management Dashboard Page Matches Design (Priority: P1)

The User Management dashboard is the home view inside the User Management module. Its layout and content structure (e.g. topbar, subheader, recent activity, system health, tenant overview, or equivalent sections as in the Figma Make design) replicate the design. Data shown (e.g. counts, recent activity, tenant overview) is loaded from the existing backend; the dashboard uses the same topbar and shell as the rest of the module. Only System Admin and Tenant Admin can access this page.

**Why this priority**: The dashboard is the primary landing view after entering the module; visual and structural alignment with the design is required.

**Independent Test**: Log in as System Admin or Tenant Admin, open the User Management dashboard, and verify layout (topbar, subheader, content sections such as recent activity, system health, tenant overview) and data sourcing match the design and existing backend; confirm the topbar matches the shell design.

**Acceptance Scenarios**:

1. **Given** a System Admin or Tenant Admin who has entered the User Management module, **When** they open the User Management dashboard, **Then** the page layout (topbar, subheader, main content area) and content structure (e.g. recent activity, system health, tenant overview) replicate the Figma Make dashboard design.
2. **Given** the design reference, **When** the dashboard is implemented, **Then** layout and visuals are replicated (not merely adapted); screenshots from the design are used as the visual source of truth during implementation.
3. **Given** the same user, **When** dashboard content displays data (e.g. counts, recent activity, tenant overview), **Then** that data is loaded from the existing backend; permission-based visibility and routes are unchanged.
4. **Given** a Standard User, **When** they attempt to access the User Management dashboard, **Then** they do not see or access it (redirect or forbidden per existing behaviour).

---

### Edge Cases

- What happens when the session expires or the token is invalid? The user is treated as unauthenticated and redirected to login; no sensitive data is shown.
- What happens when the user has no permission for a given nav item? That nav entry is hidden; behaviour is consistent with existing permission-based visibility.
- What happens when the tenant list fails to load for the tenant selector? The selector shows an appropriate empty or error state; the rest of the shell remains usable.
- What happens when the user signs out? Session is cleared; redirect to login; no change to existing sign-out behaviour.
- What happens when dashboard widget data is loading or fails to load? Follow Figma Make if it defines loading/error; otherwise show per-widget placeholder or skeleton while loading, and inline error or empty state for the failed section so the rest of the dashboard remains usable.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The User Management shell MUST use two header bands: (1) **Topbar**: logo, bell (notifications), and avatar/user menu; (2) **Subheader**: breadcrumbs and tenant selector dropdown. The rest of the shell (sidebar, side navigation, main content area) MUST replicate the layout and visuals of the Figma Make design (fileKey `v8mznlVYCEG66BxD6UVqK2`); implementation MUST use the design (and screenshots therefrom) as the visual source of truth, not merely adapt. Breadcrumb labels MUST match the Figma Make design where the design defines them; where the design does not define a pattern, breadcrumbs MUST be derived from the current route (e.g. User Management > [page name]).
- **FR-002**: The sidebar MUST use the navy styling defined in the design/system (e.g. navy sidebar); side navigation MUST show only entries for which the user has the corresponding permission; there MUST be no "Demo Mode" toggle.
- **FR-003**: The subheader MUST include a tenant selector dropdown visible only to System Admin; the tenant selector MUST be populated with data from the tenants list endpoint; Tenant Admin and Standard User MUST NOT see a tenant selector (or MUST see only their fixed tenant context). The selected tenant MUST be persisted for the session (e.g. in application state or context) so list views and dashboard remain scoped when the user navigates within the User Management module.
- **FR-004**: The topbar MUST include a user menu (avatar) showing the current user’s name, email, and role label (from the system); the user menu MUST offer Sign Out, which clears the session and redirects to the login page.
- **FR-005**: The shell MUST provide a "Back to Platform" control that links to the platform hub route (e.g. /platform).
- **FR-006**: Branding (logo) MUST use the project’s designated assets (e.g. from frontend assets or specified ref assets); MUST NOT use design-only or placeholder branding.
- **FR-007**: The User Management dashboard page MUST replicate the Figma Make dashboard layout and content structure (e.g. topbar, subheader, recent activity, system health, tenant overview); layout and visuals MUST match the design; data MUST be loaded from the existing backend; permission-based visibility and routes MUST be preserved.
- **FR-008**: Login, platform hub, and entity screens (tenants, users, groups, roles, permissions, audit logs) MUST NOT be changed by this feature; only the User Management shell and User Management dashboard page are updated.
- **FR-009**: The implementation MUST wire to the existing auth context and existing backend APIs (e.g. current user, tenants list, and any endpoints used for dashboard data); behaviour MUST remain consistent with existing permission-based visibility and routing.
- **FR-010**: Dashboard sections and widgets MUST be defined by the Figma Make design; data for each section MUST be sourced from existing backend APIs that fit (e.g. audit logs, tenants, health endpoint if available); no new backend APIs may be introduced for dashboard content; sections that have no corresponding backend data MUST show a placeholder or empty state so the layout still replicates the design.
- **FR-011**: Dashboard loading and error behaviour MUST follow the Figma Make design if it specifies it; otherwise the dashboard MUST show the full layout with per-widget placeholder or skeleton while data is loading, and MUST show an inline error or empty state for a section when its data fails to load, leaving the rest of the dashboard usable.

### Key Entities

- **Shell**: The User Management frame comprising sidebar (nav), topbar (logo, bell, avatar/user menu), subheader (breadcrumbs, tenant selector dropdown for System Admin only), "Back to Platform", and main content area; layout and visuals from Figma Make.
- **Dashboard**: The User Management dashboard page; layout and content structure (e.g. recent activity, system health, tenant overview) from Figma Make; data from existing backend.
- **Session / user identity**: Name, email, role label, and permissions from the existing auth/current-user mechanism; used for nav visibility, tenant selector visibility, and user menu.

## Assumptions

- The Figma Make design (fileKey `v8mznlVYCEG66BxD6UVqK2`) contains the main layout and dashboard for the User Management module; design-context and screenshot tools will be used during implementation to obtain layout and visuals as the source of truth.
- Existing auth context and backend APIs (e.g. current user, tenants list, and any dashboard-related endpoints) remain unchanged in contract and behaviour; this feature only changes the User Management shell and dashboard UI to match the design.
- Permission-based visibility and routes (e.g. who sees the tenant selector, who sees which nav items, who can access the dashboard) follow existing rules (e.g. FRD and 008); no change to those rules.
- Project assets (e.g. logo) are available in the designated location (e.g. frontend assets or ref_docs); the feature consumes them without introducing new asset sources.
- Entity screens (tenants, users, groups, roles, permissions, audit logs) are out of scope; their routes and behaviour stay as-is.
- Dashboard widget content (e.g. recent activity, system health, tenant overview) is determined by the Figma Make design; data comes only from existing APIs; sections without backend data use placeholder or empty state.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A stakeholder comparing the implemented User Management shell to the Figma Make design can confirm that the sidebar (nav, navy styling), topbar (logo, bell, avatar), subheader (breadcrumbs, tenant selector), main content area, "Back to Platform", and logo placement replicate the design without material deviation.
- **SC-002**: System Admin sees a tenant selector in the subheader populated from the system; Tenant Admin does not see a tenant selector (or sees only fixed tenant context); topbar user menu shows name, email, role label, and Sign Out for all admins; Sign Out clears the session and redirects to login.
- **SC-003**: The User Management dashboard page layout and content structure (e.g. topbar, subheader, recent activity, system health, tenant overview) match the Figma Make dashboard; data displayed is loaded from the existing backend; no "Demo Mode" toggle is present anywhere in the shell.
- **SC-004**: Login, platform hub, and all entity screens (tenants, users, groups, roles, permissions, audit logs) are unchanged in layout and behaviour; only the User Management shell and User Management dashboard page are updated.
- **SC-005**: Permission-based visibility and routing remain correct; Standard Users do not access the User Management module; nav entries and tenant selector visibility follow existing rules.
