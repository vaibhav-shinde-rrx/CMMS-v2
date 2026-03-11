# Data Model: 011-platform-hub-figma

**Feature**: Platform Hub — Figma Make Design Fidelity  
**Branch**: `011-platform-hub-figma`

This feature does not introduce any server-side entities or database changes. The following describes **client-side / UI state** only.

---

## 1. Current user (from AuthContext / GET /api/v1/users/me)

| Field / concept   | Source        | Description |
|-------------------|---------------|-------------|
| displayName       | users/me or AuthContext | Used in greeting: "Welcome back, {name}". First name or full name per project convention. |
| permissions / role| users/me or AuthContext | Drives whether User Management card shows real metrics + "Manage" or "Coming Soon". |
| isAuthenticated   | AuthContext   | Gate for showing /platform; unauthenticated users redirected per app routing. |

No new persistence; existing auth context and users/me response shape.

---

## 2. Module card (UI entity)

Four fixed modules; data varies by permission and API.

| Attribute    | Type     | Description |
|-------------|----------|-------------|
| id          | string   | user-management | asset-monitoring | reports | alerts |
| title       | string   | User Management, Asset Monitoring, Reports & Analytics, Alerts & Notifications |
| description | string   | Copy per Figma Make design |
| icon        | component| Lucide icon per design (Users, Monitor, BarChart3, Bell) |
| iconBg / iconColor | string | Tailwind classes per design (e.g. bg-blue-50, text-blue-500) |
| stats       | array    | List of { label, value }; value from API or "—" / "0" for Coming Soon or loading |
| cta         | string   | "Manage" (User Management when permitted) or "View …" / "Manage …" per design |
| available   | boolean  | True only for User Management when user has permission; else false for that card; always false for other three |
| path        | string   | /usermanagement/dashboard (or equivalent) for User Management when available; # or no nav for Coming Soon |

Validation: order of cards fixed: (1) User Management, (2) Asset Monitoring, (3) Reports and Analytics, (4) Alerts and Notifications. "Coming Soon" treatment: disabled-style button + pill/badge when available === false.

---

## 3. Quick stats row (UI entity)

| Attribute | Type   | Description |
|-----------|--------|-------------|
| label     | string | e.g. Active Tenants, Total Users, User Groups, Active Roles |
| value     | number | From API (totalCount or users/me); placeholder (e.g. 0 or skeleton) while loading |
| icon      | component | Lucide icon per design (Building2, Users, Activity, ShieldCheck) |
| color / bg| string | Tailwind classes per design |

Layout: grid per Figma Make (e.g. 2 cols mobile, 4 cols desktop); spacing and styling from implementation note.

---

## 4. Loading and error state (ephemeral)

| State     | Description |
|-----------|-------------|
| loading   | users/me or metric APIs in progress: show placeholders in greeting and in metric slots (e.g. "Welcome back, …", "0" or skeleton). |
| error     | API failure: greeting fallback (e.g. "Welcome back"); metrics may show 0 or placeholder; layout and cards remain. |

No new server-side entities. All data comes from existing 007 APIs and auth context.
