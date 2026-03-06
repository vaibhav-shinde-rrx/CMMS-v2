# Phase 5b — Frontend: User Management UI from Figma (Speckit + MCP)

**Feature:** Build User Management admin UI from the Figma Make design (or provided Figma file). Use Figma MCP `get_design_context` to read the design (fileKey + nodeId). Wire layout and components to backend APIs (Phase 4). Design system + FRD §5.1–5.5 for behaviour; generated API client. Speckit + MCP integration: spec references Figma; implement uses MCP to pull design context and adapt to project stack.

**Dependencies:** Phase 4 (Tenant, User, Group, Role, Permission APIs) done. Phase 5a (login, shell) done or in progress.

**Output artifacts:** `.specify/specs/005b-frontend-figma/spec.md`, `plan.md`, `tasks.md`.

**Reference:** Constitution. **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1–5.5 screens, permission keys). **Design system:** `.specify/memory/design-system.md`. **Figma:** Provide canonical URL and fileKey/nodeId (e.g. Figma Make User-Management-Admin-Interface or your design). **MCP:** Figma MCP server; use get_design_context with fileKey and nodeId.

---

## Input reference

| Step    | FRD | Data model | Constitution | Design system | Figma | Other |
|---------|-----|------------|--------------|---------------|-------|-------|
| Specify | **Yes** (§5.1–5.5) | No | **Yes** | **Yes** | **Yes** (link or MCP) | Generated client |
| Clarify | Yes (behaviour) | No | Yes | Yes (UI) | Yes (layout) | **Spec** |
| Plan    | Optional | No | **Yes** | **Yes** | Optional | **Spec** |
| Tasks   | No | No | Optional | Optional | Optional | **Spec**, **Plan** |
| Implement | No | No | No | **Yes** | **Yes** (MCP) | **Tasks**, **Spec** |

---

## Step 1: Specify

**Command:** `/speckit.specify`  
**When:** After Phase 4 (APIs available). Paste prompt and provide Figma URL/fileKey/nodeId (or instruct agent to use Figma MCP).

**Prompt to paste (customize Figma URL/nodeId as needed):**

> /speckit.specify
>
> I am building the frontend screens for the CMMS User Management module from the **Figma** design. [If using Figma Make: design is at https://www.figma.com/make/&lt;fileKey&gt;/User-Management-Admin-Interface — fileKey and nodeId 0:1 or per-screen; use Figma MCP get_design_context. If using a design file: provide the figma.com/design/ URL and nodeId.] The constitution is at `.specify/memory/constitution.md`; the design system at `.specify/memory/design-system.md`; the FRD at `ref_docs/CMMS – User Management Module – FRD 1.pdf` (§5.1–5.5). Backend APIs from Phase 4; use the auto-generated API client in `frontend/src/client/`. Adapt layout and components to our stack (Vite, React, TanStack Router/Query, shadcn/ui) and wire to real APIs. Ensure this specification aligns with the design system and FRD screen behaviour. **Figma MCP:** When specifying or implementing, use get_design_context with the design's fileKey and nodeId to reference layout and structure; adapt generated/exported code to project conventions and replace any mock data with API client calls.
>
> ### What I'm Building
>
> User Management UI: Tenant List/Form/Details, User List/Form/Details, User Group List/Form/Details, Role List/Form/Details, Permission list (read-only), Audit Logs if in design; Login and Dashboard per Phase 5a. Layout and visual hierarchy from Figma (get_design_context); behaviour (validation, errors, permission-based visibility) from FRD. Use existing shell (navy sidebar, header) and own auth. Replace mock data with calls to the generated API client.
>
> ### Goals for This Feature
>
> **1. Design fidelity**  
> Match Figma for layout, spacing, typography, components. Use design system tokens. Use Figma MCP get_design_context to reference the design; adapt to project and wire to backend.
>
> **2. Tenant screens**  
> List (pagination, search, isActive); Create/Update; Status. GET/POST/PUT/PATCH /api/v1/tenants. Permissions: TENANT_VIEW, TENANT_CREATE, TENANT_UPDATE, TENANT_STATUS. FRD §5.1.
>
> **3. User screens**  
> List (search, filter by group); Create/Update with groupIds; Status. User APIs. Permission-based visibility per §5.2.
>
> **4. User Group and Role screens**  
> List, Create/Update with roleIds (groups) or permissionIds (roles); Status. Group and Role APIs. Permission keys per §5.3, §5.4.
>
> **5. Permission and Audit**  
> Permission list (read-only); System Admin only. Audit Logs screen if in design; wire to audit API if available. FRD §5.5.
>
> **6. Behaviour**  
> Pagination (pageNumber, pageSize max 100); validation and structured errors (errorCode, message); 409/400/403 handling; optimistic locking (updatedAt) on update/status.
>
> ### User Stories
>
> - **As a Tenant Admin**, I open Tenant/User/Group/Role screens from the nav, see lists with pagination and filters, create and update entities, and change status where allowed; I do not see controls I lack permission for.
> - **As a System Admin**, I can access the Permission list and manage tenants across the system.
> - **As a user**, I see UI that matches the Figma design and get clear errors when validation or dependency checks fail.
>
> ### Success Criteria
>
> - [ ] Screens in scope match Figma layout and design system.
> - [ ] List screens call correct list APIs with pagination and filters.
> - [ ] Create/Update/Status flows call correct APIs and show success/error feedback.
> - [ ] Permission-based visibility; 409/400/403 show structured error message.
> - [ ] Figma MCP used to pull design context; implementation adapted to project and APIs.
>
> ### Out of Scope
>
> - Backend API implementation (Phase 4).
> - Screens or flows not in the provided Figma design.
> - Other modules (work orders, assets).
>
> ### Figma MCP notes
>
> - For Figma Make files use get_design_context only (get_metadata not supported).
> - Provide fileKey and nodeId in the spec or prompt; agent should use MCP during specify/implement to align with design.

---

## Steps 2–7 (summary)

- **Clarify:** FRD + design system + Figma (or MCP) + Spec when scope or permission rules are unclear.
- **Plan:** Constitution + design system + Spec; list screens from Figma and map to FRD §5.x and API routes.
- **Tasks:** Spec + Plan; order by screen: Tenant → User → Group → Role → Permission (and Audit if scoped).
- **Implement:** Tasks + Spec; keep design system and Figma (or MCP) available; reference when building each screen.

---

## Verification

- [ ] Screens match Figma layout and design system.
- [ ] List screens use correct APIs with pagination and filters.
- [ ] Create/Update/Status call correct APIs; success/error feedback.
- [ ] Permission-based visibility; structured errors for 409/400/403.
- [ ] Figma MCP used where applicable for design context.
