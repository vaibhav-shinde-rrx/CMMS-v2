# Feature Specification: CMMS Login / Landing Page Only

**Feature Branch**: `010-login-landing`  
**Created**: 2026-03-10  
**Status**: Draft  
**Input**: User description: "Am building only the login/landing page for the CMMS. Do not build platform hub, shell, dashboard, or any other screens in this spec. Design (source of truth for layout and visuals): Figma Make [User-Management-Admin-Interface]. Replicate the UI as-is from the Figma Make design; allowed changes: remove demo credentials box, replace Sign up with Contact your administrator or remove, wire form to POST /api/v1/auth/login, store token, redirect on success (e.g. /platform). Use stack (Vite, React, TanStack Router, Tailwind/shadcn) and existing auth context/API client; use logo/assets from ref_docs/svg (e.g. perceptiv.svg). Match spacing, typography, and visual hierarchy from the design; use Figma MCP get_design_context and get_screenshot for the login frame as visual source of truth."

## Clarifications

### Session 2026-03-10

- Q: Post-login redirect — fixed path, configurable, or placeholder? → A: Fixed path `/platform` only; the route may be a placeholder until the platform hub exists.
- Q: Sign-up line — "Contact your administrator" or remove entirely? → A: Show the text "Contact your administrator" only (no link).
- Q: Token storage — store only access_token or also refresh_token? → A: Store both access_token and refresh_token when the API returns them (use existing auth context behavior).
- Q: Loading state during login — required or optional? → A: Yes — show a loading state (e.g. disabled submit button and/or spinner) during the login request.
- Q: Responsive behavior (left panel) — match design or defer? → A: Match the Figma Make design as-is: left panel visible on large viewports, hidden on small (form-only on small).

## Design Source of Truth

- **Figma Make file**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) (file key: `v8mznlVYCEG66BxD6UVqK2`).
- **Login screen**: The login/landing frame in this file is the **source of truth** for layout and visuals. Implementation MUST replicate the layout and visuals from the design; the screenshot from Figma MCP `get_design_context` or `get_screenshot` for the login frame SHALL be used as the visual reference during implementation. Spacing, typography, and visual hierarchy MUST match the design. Responsive behavior MUST follow the Figma Make design as-is: the left (marketing) panel is visible on large viewports and hidden on small viewports so that on small screens only the form panel is shown.
- **Branding assets**: Use logo and assets from `ref_docs/svg/` (e.g. `perceptiv.svg`, `perceptiv-icon.svg`) for branding on the login page.

## Scope Boundaries

- **In scope**: A single login/landing page that matches the Figma Make login design, with the allowed changes listed below. No platform hub, shell, dashboard, or any other application screens are part of this feature.
- **Out of scope**: Platform hub, application shell, dashboard, tenant/user/group/role/permission/audit screens, and any post-login navigation or module UI.

## Allowed Changes From the Design

1. **Remove** the demo credentials box (the callout that lists test accounts).
2. **Replace** the "Sign up" link with the text "Contact your administrator" only (no link).
3. **Wire** the form to the real auth API: submit to `POST /api/v1/auth/login`; on success, store the returned tokens (access_token and refresh_token when the API returns them) per existing auth context behavior, and redirect to `/platform`. Use the existing auth context and API client. (The `/platform` route may be a placeholder until the platform hub is implemented.)
4. **Use** the project stack (Vite, React, TanStack Router, Tailwind CSS, shadcn/ui if present) and existing auth context/API client; do not introduce new auth mechanisms.
5. **Use** logo/assets from `ref_docs/svg/` (e.g. `perceptiv.svg`) for branding; match spacing, typography, and visual hierarchy from the Figma Make login frame.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Sign In on Login Page (Priority: P1)

A user opens the application and is presented with the login/landing page. The page matches the Figma Make login design (layout, spacing, typography, visual hierarchy). The user enters email and password and submits the form. The system validates credentials against the auth API; on success it stores the session and redirects to `/platform` (the route may be a placeholder until the platform hub exists). On failure it shows a generic error message. The page does not show a demo credentials box. The "Sign up" action is replaced by the text "Contact your administrator" (no link).

**Why this priority**: This is the only user-facing flow in this feature; it delivers the ability to authenticate and reach the rest of the application.

**Independent Test**: Open the login page, verify it matches the design (no demo box; sign-up replaced by "Contact your administrator" as plain text, no link). Submit valid credentials and confirm redirect and session; submit invalid credentials and confirm generic error message.

**Acceptance Scenarios**:

1. **Given** the user is unauthenticated, **When** they open the application, **Then** they see the login/landing page with layout and visuals that replicate the Figma Make login design (spacing, typography, hierarchy); the demo credentials box is not present; the sign-up line shows the text "Contact your administrator" only (no link).
2. **Given** the login page is displayed, **When** the user enters a valid email and password and submits, **Then** the system sends the credentials to `POST /api/v1/auth/login`, stores the returned tokens (access_token and, when present, refresh_token) per existing auth context, and redirects to `/platform`.
3. **Given** the user submits invalid credentials, **When** the API returns an error, **Then** the user sees a generic error message that does not reveal whether the email or password was wrong.
4. **Given** the user is already authenticated, **When** they open the login URL, **Then** they are redirected to `/platform` and do not see the login form.
5. **Given** the login page, **When** the user views branding, **Then** the logo/asset comes from the project’s designated assets (e.g. `ref_docs/svg/perceptiv.svg` or equivalent) and matches the visual hierarchy of the design.
6. **Given** the user has submitted the login form, **When** the request is in progress, **Then** a loading state is shown (e.g. disabled submit button and/or spinner) until success or error.
7. **Given** the login page, **When** viewed on a large viewport, **Then** the left (marketing) panel and the right (form) panel are visible per the design; when viewed on a small viewport, **Then** only the form panel is shown (left panel hidden), matching the Figma Make design as-is.

---

### Edge Cases

- **Network or API failure**: When the login request fails (e.g. network error or 5xx), the user sees a clear, non-technical message and can retry.
- **Empty or invalid format**: Email and password are validated (e.g. non-empty, email format); invalid input shows appropriate inline or summary messages before submission where applicable.
- **Session already present**: If the user has a valid session and navigates to the login page, they are redirected to `/platform` without being shown the form.
- **Loading**: While the login request is in progress, the form shows a loading state (e.g. disabled submit button and/or spinner) to prevent double submit and provide feedback.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST present a single login/landing page that replicates the layout and visuals of the Figma Make login frame (spacing, typography, visual hierarchy), using the design screenshot/context as the visual source of truth. Responsive behavior MUST match the design: left panel visible on large viewports, hidden on small (form-only on small).
- **FR-002**: The login page MUST NOT display a demo credentials box.
- **FR-003**: The login page MUST show the text "Contact your administrator" in place of "Sign up," as plain text only (no link).
- **FR-004**: The login form MUST submit credentials to `POST /api/v1/auth/login`; on success, the system MUST store the returned tokens (access_token and refresh_token when the API returns them) per existing auth context behavior and redirect the user to `/platform`. The `/platform` route may be a placeholder until the platform hub is implemented.
- **FR-005**: The system MUST use the existing auth context and API client for login and token storage; no new auth mechanism MAY be introduced for this feature.
- **FR-006**: Branding on the login page MUST use logo/assets from the project’s designated location (e.g. `ref_docs/svg/perceptiv.svg`).
- **FR-007**: On failed login (invalid credentials or API error), the user MUST see a generic or user-friendly error message that does not reveal whether the email or password was incorrect.
- **FR-008**: When the user already has a valid session and visits the login page, the system MUST redirect them to `/platform` without showing the login form.
- **FR-009**: During the login request (from submit until success or error), the system MUST show a loading state (e.g. disabled submit button and/or spinner) so the user cannot submit again and receives clear feedback.
- **FR-010**: This feature MUST NOT implement or link to platform hub, shell, dashboard, or any other application screens; only the login/landing page is in scope.

### Key Entities

- **Session / token**: The artifacts returned by the auth API on successful login (access_token and, when present, refresh_token); stored by the client per existing auth context behavior and used for authenticated requests; scope of this feature is limited to obtaining and storing them and redirecting on success.
- **User (actor)**: The person entering credentials on the login page; no user management UI (lists, create, edit) is in scope.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A stakeholder comparing the implemented login page to the Figma Make login frame (screenshot/design context) can confirm that layout, spacing, typography, visual hierarchy, and responsive behavior (left panel visible on large, hidden on small) match the design, with only the allowed changes (no demo box; sign-up replaced by "Contact your administrator" as plain text, no link).
- **SC-002**: Users can complete sign-in with valid credentials and be redirected to `/platform` within a typical web response time (e.g. under 5 seconds under normal conditions).
- **SC-003**: Invalid credentials or API failure results in a clear, generic error message and does not leak information about which field was wrong.
- **SC-004**: Authenticated users who navigate to the login URL are redirected to `/platform` without seeing the login form.
- **SC-005**: No platform hub, shell, dashboard, or other application screens are delivered as part of this feature; the deliverable is only the login/landing page and its wiring to the auth API and redirect.

## Assumptions

- The auth API (`POST /api/v1/auth/login`) and contract (e.g. request body: email, password; response: access_token, token_type, expires_in, optional refresh_token) are as defined in the existing auth contract (e.g. 006/007).
- The post-login redirect target is the fixed path `/platform`; if the platform hub does not yet exist, the `/platform` route may be a placeholder until it is implemented.
- The project already has an auth context and API client capable of calling the login endpoint and storing the token; this feature uses them and does not replace them.
- Logo and asset paths (e.g. `ref_docs/svg/perceptiv.svg`) are available and appropriate for use in the frontend build.
- Figma MCP `get_design_context` and `get_screenshot` can be used for the login frame in the Figma Make file to obtain the visual source of truth during implementation.

## References

- **FRD**: CMMS User Management Module FRD (`ref_docs/CMMS_User_Management_FRD.md`, `ref_docs/CMMS – User Management Module – FRD 1.pdf`).
- **Auth API**: `specs/006-own-auth-authorization/contracts/auth-api.md` (POST /api/v1/auth/login).
- **User Management API contracts**: `specs/007-user-management-api/contracts/` (audit-logs, permissions, roles, tenants, user-groups, users); latest request-schema updates: `specs/007-user-management-api/subspecs/updatedat-null-request-schemas/contract-updates.md`.
- **Figma Make design**: [User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface) — login frame as source of truth for layout and visuals.
