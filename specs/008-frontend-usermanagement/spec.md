# Feature Specification: CMMS User Management Frontend (Login, Shell, Dashboard, Entity Screens)

**Feature Branch**: `008-frontend-usermanagement`  
**Created**: 2026-03-10  
**Status**: Draft  
**Input**: User description: "CMMS User Management frontend from Figma Make design; login, shell, dashboard, Tenant/User/Group/Role/Permission/Audit screens; own auth only; routes per platform hub and module prefix; branding from project assets; wire all screens to real APIs; remove demo mode and mock data."

## Clarifications

### Session 2026-03-10

- Q: After login, where does the user land? Who can see and access the User Management module (platform card, routes, shell, dashboard)? → A: Redirect to /platform (platform hub with module cards). User clicks “User Management” to go to /usermanagement/dashboard. The User Management module (card on platform, routes under /usermanagement, shell, dashboard, entity screens) is only for System Admin and Tenant Admin. Standard Users do not see the User Management card or access User Management routes; they see the platform hub with only the modules they have access to (e.g. future Asset Monitoring, Reports, etc.).
- Q: When a Standard User lands on the platform hub with no accessible modules, what do they see? How are non–User-Management modules shown? → A: The platform hub shows the same four module cards as in the Figma Make design: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications. User Management card is visible only to System Admin and Tenant Admin (with "Manage" and real metrics). The other three modules are shown to all users with a "Coming Soon" treatment that matches the Figma Make design (e.g. grey button, "Coming Soon" pill/badge). Standard Users see the three Coming Soon cards and do not see the User Management card; the hub is never empty.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Authenticated Login and Redirect (Priority: P1)

An administrator or user opens the application and signs in with email and password. The system validates credentials and, on success, stores the session and redirects to the **platform hub** (/platform), where the user sees module entry cards (e.g. User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications). Only when the user clicks the User Management card do they go to the User Management dashboard (/usermanagement/dashboard). No role or user-type selection is presented at login; the user’s authority (System Admin, Tenant Admin, or Standard User) is determined by the system based on the authenticated identity. The User Management module (card and routes) is visible and accessible only to System Admin and Tenant Admin; Standard Users do not see the User Management card and cannot access User Management routes.

**Why this priority**: Without login, no other screens are reachable. This is the entry point for all flows and establishes the correct platform-first navigation (Figma Make design).

**Independent Test**: Can be fully tested by loading the login page, entering valid credentials, and confirming redirect to the platform hub (module cards); as System Admin or Tenant Admin, clicking User Management and confirming the User Management dashboard and shell; as Standard User, confirming the User Management card is not shown. Delivers secure, single-identity access and correct role-based module visibility.

**Acceptance Scenarios**:

1. **Given** the user is unauthenticated, **When** they open the login page, **Then** they see a form with email and password fields and a Sign In action; no demo credentials box or role selector is shown; branding uses the project’s logo assets.
2. **Given** valid email and password, **When** the user submits the form, **Then** the system authenticates them, stores the session, and redirects to the **platform hub** (/platform) showing module cards (e.g. User Management, Asset Monitoring).
3. **Given** a System Admin or Tenant Admin on the platform hub, **When** they click the User Management card, **Then** they are taken to the User Management dashboard (/usermanagement/dashboard) with the User Management shell (sidebar, header).
4. **Given** a Standard User on the platform hub, **When** they view the hub, **Then** they do not see the User Management card; they see the other three module cards (Asset Monitoring, Reports and Analytics, Alerts and Notifications) with the "Coming Soon" treatment per the Figma Make design.
5. **Given** invalid credentials, **When** the user submits the form, **Then** the system shows a generic message that does not reveal whether the email or password was wrong (per security requirements).
6. **Given** the user is authenticated, **When** they open the login URL, **Then** they are redirected to the platform hub (or appropriate default) rather than seeing the login form.

---

### User Story 2 - Platform Hub and User Management Shell (Priority: P1)

After login, the user first sees the **platform hub** (/platform) with the same four module cards as in the Figma Make design: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications. Only System Admin and Tenant Admin see the User Management card (with "Manage" and real metrics); they click it to enter the User Management module. The other three modules are shown to all users with a **"Coming Soon"** treatment that matches the Figma Make design (e.g. grey action button with a "Coming Soon" pill/badge). Standard Users therefore see three Coming Soon cards and do not see the User Management card. When a user with access clicks User Management, they enter the **User Management module** and see its shell: a sidebar with navigation links (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs), a header with branding and user menu, breadcrumbs, and a scrollable content area. Those nav entries are visible only when the user has the corresponding permissions. System Admins see a tenant selector in the header; Tenant Admins do not. A “Back to Platform” link takes the user back to the platform hub. The user menu shows name, email, role label (from the system), and Sign Out.

**Why this priority**: The platform hub and shell define where users land and how they reach module screens; they establish platform-vs-module navigation and role-based visibility (per FRD and Figma Make).

**Independent Test**: Can be tested by logging in as System Admin, Tenant Admin, and Standard User; verifying platform hub shows the correct cards per role; entering User Management (admins only) and verifying nav items, tenant selector, “Back to Platform”, and user menu and Sign Out.

**Acceptance Scenarios**:

1. **Given** an authenticated user, **When** they land after login, **Then** they see the platform hub with the four module cards per Figma Make; System Admin and Tenant Admin see the User Management card (with Manage and metrics) plus the three Coming Soon cards; Standard Users see only the three Coming Soon cards (Asset Monitoring, Reports and Analytics, Alerts and Notifications) and do not see the User Management card.
2. **Given** a System Admin or Tenant Admin who has entered the User Management module, **When** they view the User Management shell, **Then** they see a sidebar with only those navigation items for which they have permission; no “Demo Mode” toggle is present.
3. **Given** a System Admin in the User Management shell, **When** they view the header, **Then** they see a tenant selector populated with tenant data from the system; selecting a tenant scopes subsequent list views where applicable.
4. **Given** a Tenant Admin in the User Management shell, **When** they view the header, **Then** they do not see a tenant selector (or see only their fixed tenant context).
5. **Given** any authenticated user in the User Management shell, **When** they use “Back to Platform”, **Then** they are taken to the platform hub; when they use Sign Out, **Then** the session is cleared and they are redirected to the login page.

---

### User Story 3 - User Management Dashboard (Priority: P2)

The User Management dashboard is the home view inside the User Management module (at /usermanagement/dashboard or /usermanagement). It is available only to **System Admin and Tenant Admin** (Standard Users do not have access to the User Management module). The dashboard shows the current user’s name and the effective permission keys granted to them by the system, in a layout consistent with the design reference (Figma Make). Content and layout may differ by role (e.g. System Admin vs Tenant Admin) where the design or permissions imply it.

**Why this priority**: Confirms identity and permissions in one place for admins; supports troubleshooting and clarity within the User Management module.

**Independent Test**: Can be tested by logging in as System Admin or Tenant Admin, opening the User Management module, and verifying the dashboard shows correct name and permission list from the session/backend; Standard Users never see this screen (no access to the module).

**Acceptance Scenarios**:

1. **Given** a System Admin or Tenant Admin who has entered the User Management module, **When** they open the User Management dashboard, **Then** they see their display name and the list of effective permission keys returned by the system.
2. **Given** the design reference (Figma Make), **When** the dashboard is implemented, **Then** layout and structure align with the reference where applicable within the project’s design system; role-specific variations (e.g. for System Admin vs Tenant Admin) follow the design and FRD.

---

### User Story 4 - Tenant, User, User Group, Role, and Permission Screens (Priority: P1)

Users with the appropriate permissions can open list views for Tenants, Users, User Groups, and Roles with pagination, search, and active/inactive filters. They can create, edit, view details, and change status (activate/deactivate) for each entity type where permitted. Permission matrix is read-only and visible only to System Admin. All data is loaded from the backend; list and detail payloads and field names align with the authoritative data model and API contracts. Create/Edit use forms or drawers consistent with the design. Optimistic locking (e.g. updatedAt) is respected on updates and status changes. API errors (e.g. 400, 403, 409) are shown with structured error code and message.

**Why this priority**: Core value of the User Management module is managing these entities through the UI.

**Independent Test**: Can be tested per entity (e.g. list tenants, create a tenant, edit, change status) using the real backend and verifying permission-based visibility and error handling.

**Acceptance Scenarios**:

1. **Given** a user with list permission for an entity (e.g. TENANT_VIEW), **When** they open the entity list, **Then** they see a paginated list with search and isActive filter; data comes from the backend; Tenant Admin sees only their tenant’s data where applicable.
2. **Given** a user with create permission, **When** they submit a valid create form, **Then** the entity is created via the backend and the UI reflects success or shows structured errors (e.g. 409 for duplicate).
3. **Given** a user with update permission and the latest entity version, **When** they submit an edit with the correct concurrency token (e.g. updatedAt), **Then** the entity is updated; if the token is stale, **Then** the system shows a conflict error (e.g. 409).
4. **Given** a user with status permission, **When** they activate or deactivate an entity, **Then** the request includes the concurrency token; success or conflict is shown accordingly.
5. **Given** a System Admin, **When** they open the Permissions screen, **Then** they see the read-only permission matrix; users without System Admin authority receive a forbidden response and do not see the screen.
6. **Given** any API error (400, 403, 409), **When** the response includes an error code and message, **Then** the UI displays them in a structured way to the user.

---

### User Story 5 - Audit Logs (Priority: P2)

Users with the required permission can open the Audit Logs screen. The list is paginated and supports filters (e.g. entity, action type, date range, actor). Tenant Admins see only their tenant’s logs; System Admins see all tenants or can filter by tenant. Action types displayed are those returned by the API (canonical values from the data model).

**Why this priority**: Audit visibility supports compliance and troubleshooting; secondary to core CRUD.

**Independent Test**: Can be tested by performing actions (e.g. create tenant, create user), then opening Audit Logs and verifying filters and tenant scoping.

**Acceptance Scenarios**:

1. **Given** an authenticated user with audit-view permission, **When** they open Audit Logs, **Then** they see a paginated list with filters; Tenant Admin sees only their tenant’s records; System Admin sees all or can filter by tenant.
2. **Given** the API returns action type values (e.g. TENANT_CREATE, USER_ACTIVATE), **When** the list is displayed, **Then** those values are shown as returned, without remapping to design-only labels.

---

### Edge Cases

- What happens when the session expires or the token is invalid? The user is treated as unauthenticated and redirected to login; no sensitive data is shown.
- What happens when the user has no permission for a screen or action? Navigation to that screen is hidden or blocked; if they reach it (e.g. via URL), the UI shows a forbidden state or the backend returns 403 and the UI shows the structured error.
- What happens when the backend returns 409 (e.g. duplicate email, concurrency conflict)? The UI shows the error code and message and does not leave the user in an inconsistent state; they can refresh or correct and retry.
- What happens when the user signs out? Session (e.g. in-memory token) is cleared; optional revoke of refresh token is performed if the system supports it; redirect to login.
- What happens when a Standard User attempts to open /usermanagement (e.g. via URL)? The system MUST not show the User Management module to Standard Users; redirect to the platform hub or return 403 and show a forbidden state, and do not expose User Management UI.
- What does the platform hub show for modules not yet implemented (Asset Monitoring, Reports and Analytics, Alerts and Notifications)? Those cards are shown to all users with a "Coming Soon" treatment that matches the Figma Make design (e.g. grey button with "Coming Soon" pill/badge); layout and styling align with the design reference so the hub is consistent across roles.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST provide a single login page at a dedicated login route (e.g. /login) with email and password fields and a Sign In action; no role or user-type dropdown at login; user authority is determined solely by the authenticated identity (e.g. token and current user endpoint).
- **FR-002**: The system MUST authenticate the user via the supported login mechanism; on success it MUST store the access token and attach it to all subsequent API requests; on invalid credentials it MUST return a generic message that does not disclose account status (per security requirements).
- **FR-003**: The system MUST redirect the user to the **platform hub** (/platform) after successful login; from the platform hub, the user may click a module card (e.g. User Management) to enter that module. Unauthenticated access to protected routes MUST redirect to the login page.
- **FR-004**: The system MUST NOT show a demo credentials box or demo-mode toggle in the delivered application (or MUST restrict such to a dev-only build).
- **FR-005**: The system MUST remove or replace any “Sign up” link on the login page with guidance that users are created by administrators (e.g. “Contact your administrator”).
- **FR-006**: The system MUST provide an application shell with a sidebar, header (e.g. 64px), breadcrumbs, and scrollable content; layout MUST align with the design reference (e.g. navy sidebar, header, structure) within the project design system.
- **FR-007**: The system MUST provide a platform hub route (e.g. /platform) showing the same four module cards as in the Figma Make design: User Management, Asset Monitoring, Reports and Analytics, Alerts and Notifications. The User Management card is visible only to System Admin and Tenant Admin (with "Manage" and real metrics). The other three modules MUST be shown to all users with a "Coming Soon" treatment that matches the Figma Make design (e.g. grey action button with a "Coming Soon" pill/badge). The system MUST expose User Management routes under a module prefix (e.g. /usermanagement) with sub-routes for Dashboard, Tenants, Users, User Groups, Roles, Permissions, and Audit Logs. “Back to Platform” from within User Management MUST link to /platform.
- **FR-008**: The User Management module (the User Management card on the platform hub and all routes under /usermanagement) MUST be visible and accessible only to **System Admin and Tenant Admin**; Standard Users MUST NOT see the User Management card and MUST NOT access User Management routes; Standard Users see the platform hub with the three other module cards (Asset Monitoring, Reports and Analytics, Alerts and Notifications) shown with the "Coming Soon" treatment per Figma Make, so the hub layout is consistent and never empty. Within the User Management module, sidebar navigation and screen visibility MUST be driven by the user’s effective permissions (e.g. permission keys from the backend); entries for which the user lacks permission MUST be hidden or inaccessible.
- **FR-009**: The tenant selector in the header (within the User Management shell) MUST be shown only to System Admin; it MUST be populated with tenant data from the backend; Tenant Admin and Standard User MUST NOT see a tenant selector (or MUST see only their fixed tenant context).
- **FR-010**: The user menu MUST display the current user’s name, email, and role label (from the backend); it MUST offer Sign Out, which clears the session and redirects to login; optional refresh-token revoke MUST be performed if supported.
- **FR-011**: Branding (logo and assets) MUST use the project’s designated assets (e.g. from a specified ref_docs/svg or frontend assets folder); the application MUST NOT hardcode design-only or placeholder branding.
- **FR-012**: The User Management dashboard (within the User Management module) MUST show the current user’s name and effective permission keys as returned by the backend (e.g. current-user endpoint); layout MUST match the design reference where applicable. This dashboard is only reachable by System Admin and Tenant Admin.
- **FR-013**: List screens for Tenants, Users, User Groups, and Roles MUST support server-side pagination, search, and active/inactive filters; data MUST come from the backend; no mock or in-memory data for these entities.
- **FR-014**: Create and Edit flows (drawers or forms per design) MUST call the backend create/update endpoints; validation and duplicate rules (e.g. 409) MUST be reflected in the UI with structured error code and message.
- **FR-015**: Status (activate/deactivate) MUST use the backend status endpoint and MUST send the concurrency token (e.g. updatedAt) when required; 409 on conflict MUST be shown with structured error.
- **FR-016**: The Permissions screen MUST be read-only and visible only to System Admin; users without the required authority MUST receive a forbidden response and MUST NOT see the screen.
- **FR-017**: The Audit Logs screen MUST support pagination and filters per the audit API; Tenant Admin MUST see only their tenant’s logs; System Admin MUST see all tenants or filter by tenant; action types MUST be displayed as returned by the API (canonical data model values).
- **FR-018**: All entity list/detail payloads and field names MUST align with the authoritative data model and API contracts; optimistic locking (e.g. updatedAt) MUST be respected on update and status requests (value from last GET or null if never updated).
- **FR-019**: The application MUST remove all mock data (e.g. mock user DB, mock entity lists); authentication and user/permission data MUST come from the login and current-user endpoints; role label MUST be derived from backend (e.g. is_system_user and permissions).

### Key Entities

- **Session**: The authenticated user’s access token and derived user identity (name, email, role label, permissions, tenant context); stored in memory and attached to API requests; cleared on logout.
- **User**: Identity and profile as returned by the current-user endpoint; includes effective permissions and tenant association(s); used for nav visibility, tenant selector, and role label.
- **Tenant, User, User Group, Role**: Managed entities with list, create, edit, detail, and status flows; payloads and field names align with the data model and API contracts.
- **Permission**: Read-only matrix visible to System Admin; represents module/action permissions from the backend.
- **Audit log entry**: Immutable record (entity, action type, actor, timestamp, etc.) displayed in the Audit Logs screen; scoped by tenant for Tenant Admin; filterable by entity, action type, date range, and actor.

## Assumptions

- The backend exposes a versioned auth API (e.g. login, logout, refresh) and a current-user endpoint that returns identity and effective permissions; JWT or equivalent is used for authorization.
- The backend exposes APIs for tenants, users, user groups, roles, permissions, and audit logs as defined in the 007 API contracts; request/response shapes and error formats (errorCode, message) are stable.
- Permission keys (e.g. TENANT_VIEW, USER_CREATE) and role semantics (System Admin, Tenant Admin, User) are defined by the backend and FRD; the frontend only consumes and displays them.
- Design reference (Figma Make) is used for layout and structure; the project design system (e.g. colors, typography, components) takes precedence for tokens and components; logo assets are provided under ref_docs/svg or equivalent and may be copied to the frontend assets folder.
- Route structure follows the constitution: platform hub at /platform (four module cards per Figma Make). Post-login redirect is to **/platform**. The User Management card and routes are accessible only to System Admin and Tenant Admin; the other three cards (Asset Monitoring, Reports and Analytics, Alerts and Notifications) are shown to all users with a "Coming Soon" treatment matching the Figma Make design. Standard Users therefore always see a non-empty hub (three Coming Soon cards).
- The frontend uses the auto-generated API client from the backend OpenAPI schema; no hand-written wrappers duplicate the generated client for the same endpoints.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A user with valid credentials can complete login and reach the platform hub in under 30 seconds (from load of login page to visible platform hub with module cards); System Admin and Tenant Admin can then open the User Management module and its dashboard within the same session.
- **SC-002**: Navigation and screen visibility correctly reflect the user’s permissions (no access to screens or actions for which the user lacks permission); 100% of permission-gated routes and actions are enforced in line with backend permissions.
- **SC-003**: All entity list and detail data is loaded from the backend; zero reliance on mock or in-memory entity data in the delivered application.
- **SC-004**: API errors (400, 403, 409) are displayed with structured error code and message so the user can correct input or understand denial/conflict; no silent failures for these cases.
- **SC-005**: Concurrency conflicts (e.g. stale updatedAt) result in a clear conflict message and allow the user to refresh and retry; no data loss or overwrite without user awareness.
- **SC-006**: Tenant Admins see only their tenant’s data on list and audit screens; System Admins can see all tenants or filter by tenant where the API supports it.
- **SC-007**: Sign Out clears the session and redirects to the login page; subsequent requests to protected routes require re-authentication.
- **SC-008**: Layout and structure of login, shell, dashboard, and entity screens align with the design reference and project design system so that stakeholders can recognize the intended flows and branding.
