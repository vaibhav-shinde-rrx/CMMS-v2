# Figma Make Design Inventory — User-Management-Admin-Interface

**Source:** Figma MCP `get_design_context` (fileKey `v8mznlVYCEG66BxD6UVqK2`, nodeId `0:1`).  
**Design URL:** https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface

This document lists everything accessible in the design: app entry, routes, pages (screens), layout, shared components, UI primitives, data, context, styles, config, and image assets — one line per item.

---

## App & routing

- **src/app/App.tsx** — Root component; renders RouterProvider with router.
- **src/app/routes.tsx** — React Router config: RootLayout (AuthProvider), /login (LoginPage), / (ProtectedRoute) with /platform (PlatformLayout → PlatformDashboard) and MainLayout children (Dashboard, tenants, users, groups, roles, permissions, audit-logs).

---

## Screens (pages)

- **src/app/pages/auth/LoginPage.tsx** — Login screen: email + password form, left panel (branding, stats, chart), demo credentials box, Sign In → navigate to /platform.
- **src/app/pages/PlatformDashboard.tsx** — Platform hub: module entry cards (e.g. User Management, Asset Management); route /platform.
- **src/app/pages/Dashboard.tsx** — User Management dashboard: home view inside MainLayout (e.g. user summary, permissions).
- **src/app/pages/tenants/TenantList.tsx** — Tenant list screen with table, filters, create/open actions.
- **src/app/pages/tenants/TenantForm.tsx** — Tenant create/edit form.
- **src/app/pages/tenants/TenantDetails.tsx** — Tenant detail view.
- **src/app/pages/users/UserList.tsx** — User list screen with table, filters, create/open actions.
- **src/app/pages/users/UserForm.tsx** — User create/edit form.
- **src/app/pages/users/UserDetails.tsx** — User detail view.
- **src/app/pages/groups/GroupList.tsx** — User group list screen.
- **src/app/pages/groups/GroupForm.tsx** — User group create/edit form.
- **src/app/pages/groups/GroupDetails.tsx** — User group detail view.
- **src/app/pages/roles/RoleList.tsx** — Role list screen.
- **src/app/pages/roles/RoleForm.tsx** — Role create/edit form.
- **src/app/pages/roles/RoleDetails.tsx** — Role detail view.
- **src/app/pages/permissions/PermissionMatrix.tsx** — Permission matrix (read-only) screen.
- **src/app/pages/audit/AuditLogs.tsx** — Audit logs list screen with filters.

---

## Layout components

- **src/app/components/layout/MainLayout.tsx** — User Management shell: navy sidebar (#0d1f3c), header (64px), breadcrumbs, nav (Dashboard, Tenants, Users, User Groups, Roles, Permissions, Audit Logs), tenant dropdown (System Admin), user menu, Demo Mode toggle, Back to Platform link.
- **src/app/components/layout/PlatformLayout.tsx** — Wrapper for platform-level views (e.g. PlatformDashboard).
- **src/app/components/layout/ProtectedRoute.tsx** — Auth guard; redirects unauthenticated users to /login.

---

## Shared / feature components

- **src/app/components/shared/Logo.tsx** — Logo component (size/theme variants).
- **src/app/components/shared/PageHeader.tsx** — Page title and actions header.
- **src/app/components/shared/DataTable.tsx** — Generic data table (columns, rows, pagination).
- **src/app/components/shared/FormField.tsx** — Labeled form field wrapper.
- **src/app/components/shared/MultiSelect.tsx** — Multi-select dropdown.
- **src/app/components/shared/StatusBadge.tsx** — Active/Inactive (or similar) status badge.
- **src/app/components/shared/ConfirmModal.tsx** — Confirmation dialog.
- **src/app/components/shared/ErrorBanner.tsx** — Error message banner.
- **src/app/components/shared/TenantDrawer.tsx** — Drawer for tenant create/edit.
- **src/app/components/shared/UserDrawer.tsx** — Drawer for user create/edit.
- **src/app/components/shared/GroupDrawer.tsx** — Drawer for user group create/edit.
- **src/app/components/shared/RoleDrawer.tsx** — Drawer for role create/edit.
- **src/app/components/shared/CreateRolePanel.tsx** — Panel for creating a role (e.g. permission picker).
- **src/app/components/shared/CreateTenantModal.tsx** — Modal for creating a tenant.
- **src/app/components/shared/CreateUserModal.tsx** — Modal for creating a user.
- **src/app/components/shared/CreateGroupModal.tsx** — Modal for creating a user group.
- **src/app/components/figma/ImageWithFallback.tsx** — Image component with fallback.

---

## UI primitives (shadcn-style)

- **src/app/components/ui/accordion.tsx** — Accordion.
- **src/app/components/ui/alert-dialog.tsx** — Alert dialog.
- **src/app/components/ui/alert.tsx** — Alert message.
- **src/app/components/ui/aspect-ratio.tsx** — Aspect ratio container.
- **src/app/components/ui/avatar.tsx** — Avatar.
- **src/app/components/ui/badge.tsx** — Badge.
- **src/app/components/ui/breadcrumb.tsx** — Breadcrumb.
- **src/app/components/ui/button.tsx** — Button.
- **src/app/components/ui/calendar.tsx** — Calendar.
- **src/app/components/ui/card.tsx** — Card.
- **src/app/components/ui/carousel.tsx** — Carousel.
- **src/app/components/ui/chart.tsx** — Chart.
- **src/app/components/ui/checkbox.tsx** — Checkbox.
- **src/app/components/ui/collapsible.tsx** — Collapsible.
- **src/app/components/ui/command.tsx** — Command palette.
- **src/app/components/ui/context-menu.tsx** — Context menu.
- **src/app/components/ui/dialog.tsx** — Dialog.
- **src/app/components/ui/drawer.tsx** — Drawer.
- **src/app/components/ui/dropdown-menu.tsx** — Dropdown menu.
- **src/app/components/ui/form.tsx** — Form (e.g. react-hook-form).
- **src/app/components/ui/hover-card.tsx** — Hover card.
- **src/app/components/ui/input-otp.tsx** — OTP input.
- **src/app/components/ui/input.tsx** — Text input.
- **src/app/components/ui/label.tsx** — Label.
- **src/app/components/ui/menubar.tsx** — Menubar.
- **src/app/components/ui/navigation-menu.tsx** — Navigation menu.
- **src/app/components/ui/pagination.tsx** — Pagination.
- **src/app/components/ui/popover.tsx** — Popover.
- **src/app/components/ui/progress.tsx** — Progress bar.
- **src/app/components/ui/radio-group.tsx** — Radio group.
- **src/app/components/ui/resizable.tsx** — Resizable panels.
- **src/app/components/ui/scroll-area.tsx** — Scroll area.
- **src/app/components/ui/select.tsx** — Select.
- **src/app/components/ui/separator.tsx** — Separator.
- **src/app/components/ui/sheet.tsx** — Sheet.
- **src/app/components/ui/sidebar.tsx** — Sidebar.
- **src/app/components/ui/skeleton.tsx** — Skeleton loader.
- **src/app/components/ui/slider.tsx** — Slider.
- **src/app/components/ui/sonner.tsx** — Toast (sonner).
- **src/app/components/ui/switch.tsx** — Switch.
- **src/app/components/ui/table.tsx** — Table.
- **src/app/components/ui/tabs.tsx** — Tabs.
- **src/app/components/ui/textarea.tsx** — Textarea.
- **src/app/components/ui/toggle-group.tsx** — Toggle group.
- **src/app/components/ui/toggle.tsx** — Toggle.
- **src/app/components/ui/tooltip.tsx** — Tooltip.
- **src/app/components/ui/use-mobile.ts** — Mobile breakpoint hook.
- **src/app/components/ui/utils.ts** — UI utilities (e.g. cn).

---

## Data & context

- **src/app/data/mockData.ts** — Mock data: tenants, users, userGroups, roles, modulePermissions, auditLogs; getUserEffectivePermissions helper.
- **src/app/context/AuthContext.tsx** — Auth context: MOCK_USER_DB (email/password → user with role), login, logout, user, isDemoMode, setDemoMode; UserRole = system_admin | tenant_admin | user.

---

## Styles

- **src/styles/tailwind.css** — Tailwind base and config.
- **src/styles/index.css** — Global styles entry.
- **src/styles/fonts.css** — Font imports/definitions.
- **src/styles/theme.css** — Theme variables (e.g. colors #0d1f3c, #22c55e).

---

## Config & tooling

- **package.json** — Dependencies and scripts (React, Vite, React Router, etc.).
- **vite.config.ts** — Vite build config.
- **postcss.config.mjs** — PostCSS (Tailwind).

---

## Docs & guidelines

- **guidelines/Guidelines.md** — Project/design guidelines.
- **ATTRIBUTIONS.md** — Attributions (e.g. libraries, assets).

---

## Image assets

The design includes **80+ PNG image assets** (hash-named, e.g. 024574c0d184ac4344a87339621ce9f62ec3b459.png) served via Figma MCP image URIs; used for icons, illustrations, or imagery in the UI (login left panel, charts, avatars, etc.).

---

## Summary

| Category            | Count |
|---------------------|-------|
| App & routing       | 2     |
| Pages (screens)     | 17    |
| Layout              | 3     |
| Shared components  | 17    |
| UI primitives       | 46    |
| Data & context      | 2     |
| Styles              | 4     |
| Config              | 3     |
| Docs                | 2     |
| Image assets        | 80+   |

**Total source files listed:** 97. All of the above were accessible via Figma MCP `get_design_context` for the User-Management-Admin-Interface Figma Make design.
