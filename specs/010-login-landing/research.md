# Research: 010-login-landing

**Feature**: CMMS Login / Landing Page Only  
**Branch**: `010-login-landing`  
**Date**: 2026-03-10

## 1. Design-to-code (Figma Make login frame)

**Decision**: Use Figma MCP `get_design_context` and `get_screenshot` for the login frame in the Figma Make file (fileKey `v8mznlVYCEG66BxD6UVqK2`) as the visual source of truth during implementation. Replicate layout, spacing, typography, and visual hierarchy; match responsive behavior: left (marketing) panel visible on large viewports, hidden on small (form-only on small). Breakpoint should match the design (e.g. Tailwind `lg` if the design uses a similar breakpoint).

**Rationale**: Spec and Principle XV require design fidelity from the Figma Make design. `get_metadata` is not supported for Figma Make files; `get_design_context` and `get_screenshot` are supported. The Make file exposes source (e.g. `LoginPage.tsx`) and assets; the screenshot and design context for the login frame provide the reference for layout and styling.

**Alternatives considered**: (1) Implementing from written spec only — rejected because spec explicitly requires replicating the design as-is. (2) Using design system only — rejected for this feature because the spec names Figma Make as source of truth for this screen.

---

## 2. Auth context and token storage

**Decision**: Use the existing `AuthContext` and `@/client/auth` for login. On successful POST /api/v1/auth/login, store both `access_token` and `refresh_token` when the API returns them. Current code stores only `access_token` in sessionStorage; extend storage to persist `refresh_token` (e.g. separate key or same session object) so that existing auth context behavior can use it for future refresh flows. Redirect to `/platform` after successful login and user fetch.

**Rationale**: Spec FR-004 and FR-005 require using the existing auth context and storing both tokens when returned. The 006 auth contract returns optional `refresh_token`. Storing it now avoids a second change later when refresh is implemented.

**Alternatives considered**: (1) Store only access_token — rejected per spec clarification. (2) New auth module — rejected per FR-005 (no new auth mechanism).

---

## 3. Branding assets

**Decision**: Use logo and assets from `ref_docs/svg/` (e.g. `perceptiv.svg`, `perceptiv-icon.svg`). Ensure they are available to the frontend build: either copy or reference from `frontend/src/assets/` or `frontend/public/` so that the login page can render them. Prefer existing project pattern (e.g. `frontend/src/assets/perceptiv.svg` if already present).

**Rationale**: Spec FR-006 and Design Source of Truth require branding from the project’s designated location. The repo has `ref_docs/svg/perceptiv.svg` and `perceptiv-icon.svg`; frontend may already have copies under `frontend/src/assets/` or `frontend/public/`. Use those; if not, add references or copies as per project convention.

**Alternatives considered**: (1) Inline SVG — acceptable if design system allows; asset files are preferred for consistency. (2) External URL — rejected; use project assets only.

---

## 4. Loading state and error message

**Decision**: During the login request (from form submit until success or error), show a loading state: disable the submit button and show a spinner (or equivalent) so the user cannot double-submit and receives clear feedback. On invalid credentials or API/network failure, show a single generic message (e.g. "Invalid email or password." or "Something went wrong. Please try again.") that does not reveal which field was wrong.

**Rationale**: Spec FR-007 and FR-009; edge cases in spec. Aligns with 006 auth contract (generic 401 message) and SOC 2 (no information leakage).

**Alternatives considered**: (1) Per-field errors — rejected for login failure per security good practice. (2) No loading state — rejected per spec clarification.

---

## 5. Responsive breakpoint

**Decision**: Match the Figma Make design’s responsive behavior: left panel visible on large viewports, hidden on small. The design source (Make app `LoginPage.tsx`) uses `hidden lg:flex` for the left panel and shows a mobile logo in the form area on small screens. Use Tailwind `lg` (1024px) as the breakpoint unless the design context from Figma suggests a different value.

**Rationale**: Spec requires matching the design as-is. The Make source uses `lg`; no need to introduce a custom breakpoint.

**Alternatives considered**: (1) Custom breakpoint — rejected unless design context specifies otherwise. (2) Always show both panels (stacked) — rejected per spec (match design).
