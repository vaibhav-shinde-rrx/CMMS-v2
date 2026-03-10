# Phase-wise Speckit Prompts — CMMS User Management

This folder contains **phase-wise prompts** for building the CMMS system with Speckit. Each file is a self-contained guide: paste the **Step 1: Specify** prompt into your AI agent after `/speckit.specify`, then run clarify → plan → tasks → implement as in the Steps 2–7 summary.

**References:**  
- **FRD:** `ref_docs/CMMS – User Management Module – FRD 1.pdf`  
- **Logical Data Model:** `ref_docs/Logical+Data+Model 1.pdf`  
- **Constitution:** `.specify/memory/constitution.md` (you add this before or during Phase 1)

---

## Phase order

| Phase | File | Scope |
|-------|------|--------|
| **1** | `01-phase-1-foundation-scaffold-docker-health.md` | Project structure, backend/frontend scaffold, Docker Compose, FastAPI health/ready, CI baseline, MkDocs, ADR, scripts. No DB or auth. |
| **2** | `02-phase-2-data-layer-models-migrations.md` | LDM-aligned schema (Alembic), ORM models, ActionType/EntityName enums, repo layer, init_db/seed, GET /ready checks DB. |
| **3** | `03-phase-3-auth-module.md` | Own JWT: login API, get_current_user, require_permission, GET /users/me, audit for auth events, optional lockout/refresh. |
| **4** | `04-phase-4-backend-apis.md` | Tenant, User, User Group, Role, Permission REST APIs per FRD §5.1–5.5; permissions, tenant isolation, audit. |
| **5** | `05-phase-5-frontend-login-and-user-management-from-figma.md` | Frontend from Figma Make: login (email/password, own auth only), shell, Dashboard, Tenant/User/Group/Role/Permission/Audit screens; wire to Phase 3+4 APIs; Figma MCP get_design_context; no user switcher or demo mode. |
| **6** | `07-phase-6-ci-docs-and-backend-testing.md` | Complete CI/docs if needed; pytest suite for UM APIs (coverage ≥ 80%), permission/tenant/409/400/401; optional FRD/LDM alignment. |

---

## How to use

1. **Constitution:** Add `.specify/memory/constitution.md` before or during Phase 1 (per your plan).
2. **Phase 1:** Run `/speckit.specify` and paste the prompt from `01-phase-1-foundation-scaffold-docker-health.md`. Then clarify → plan → tasks → implement.
3. **Phase 2+:** For each phase, run specify with the prompt from the corresponding file; attach or @-mention FRD and LDM when the table says **Yes**.
4. **Phase 5 (Figma):** Use **`05-phase-5-frontend-login-and-user-management-from-figma.md`** (single plan: login + shell + User Management UI from Figma Make; own auth, no user switcher). For design context and gaps vs FRD/LDM, see project-root **`FRONTEND_FIGMA_ALIGNMENT.md`**. Provide Figma URL and fileKey/nodeId in the prompt; use Figma MCP get_design_context during specify/implement.

---

## Splitting specs

- Phase 4 can be split into sub-specs (e.g. 004a-tenants, 004b-users, …) if the agent or plan suggests it; the prompt defines the full scope.
- Phase 6 is optional if Phase 1 already includes full CI and you want backend testing in a separate pass.
