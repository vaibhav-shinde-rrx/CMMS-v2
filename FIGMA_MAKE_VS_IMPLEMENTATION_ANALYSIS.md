# Why the Implemented UI Didn’t Match the Figma Make Design — Root Cause Analysis & Fixes

**Design:** [Figma Make — User-Management-Admin-Interface](https://www.figma.com/make/v8mznlVYCEG66BxD6UVqK2/User-Management-Admin-Interface)  
**Result:** Login and User Management dashboard (and rest of UI) came out minimal and functional instead of matching the Figma Make layout and aesthetics (split login with left panel, metric cards, Recent Activity, etc.).

This document explains what went wrong and how to get design fidelity next time. It does **not** blame a single tool; several factors combined.

---

## 1. What the Figma MCP Actually Supports for Figma Make

From [Figma MCP Tools and Prompts](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/):

| Tool | Figma Design | Figma Make |
|------|----------------|------------|
| **get_design_context** | ✅ | ✅ |
| **get_screenshot** | ✅ | ✅ (Figma Design, FigJam listed; Make supported for get_design_context) |
| **get_variable_defs** | ✅ | ❌ **Not supported** |
| **get_metadata** | ✅ | ❌ **Not supported** |

So for **Figma Make** you only have `get_design_context` (and likely `get_screenshot`). You do **not** get:

- **Variables and styles** (colors, spacing, typography tokens) — `get_variable_defs` is “Figma Design” only.
- **Sparse node outline** (layer IDs, names, types, position, size) for breaking down large screens — `get_metadata` is “Figma Design” only.

Implications:

- The MCP can return *some* design context for Make, but not the same rich, token-based data as for a normal Figma design file.
- Your [FIGMA_MAKE_DESIGN_INVENTORY.md](./FIGMA_MAKE_DESIGN_INVENTORY.md) lists **code-style structure** (e.g. `src/app/pages/auth/LoginPage.tsx`, “left panel (branding, stats, chart)”). That looks like **Figma Make’s generated app structure** (file tree, component names, short descriptions), not the usual Figma layer tree with layout, variables, and exact styling.
- So the model likely received **high-level structure and intent**, not pixel-level layout (e.g. “left 50% / right 50%”, exact metrics cards, chart, spacing). With that, it “filled in the blanks” in a minimal way (simple centered form, plain list) instead of replicating the full layout.

**Conclusion:** Using a **Figma Make** URL (figma.com/make/...) likely gave the MCP **weaker, code-oriented context** than a **Figma Design** file (figma.com/design/...) would. Design tokens and metadata are not available for Make, so the model had no authoritative spacing, colors, or hierarchy for your stack.

---

## 2. The Prompt Said “Adapt,” Not “Replicate”

Your speckit/specify input included:

> “**Adapt** the Figma design to our stack (Vite, React, TanStack Router/Query, shadcn/ui) and wire every screen to real APIs.”

And:

> “Remove it demo credentials box on login; remove ‘Demo Mode’ from sidebar.”

So the model was explicitly told to:

- **Adapt** (reinterpret, fit to stack), not “replicate” or “match pixel-for-pixel.”
- Remove demo UI and wire real APIs.

That frames the Figma Make design as **reference/inspiration**, not as **source of truth**. Under that framing, a minimal but correct implementation (working login, correct routes, real API wiring) is a valid outcome; “beautiful” layout and extra panels are optional. So the MCP did not “fail” in isolation—the **spec and prompts** authorized a functional adaptation instead of visual fidelity.

---

## 3. No Measurable Visual Fidelity in Spec or Tasks

From the spec and plan:

- **Spec:** Focus is on auth, redirects, permissions, routes, API contracts, no mock data, “layout and structure align with the reference **where applicable**.”
- **Plan / tasks:** Acceptance criteria are about “login form,” “platform hub with four cards,” “sidebar with nav,” “dashboard shows name and permission keys.” There is **no** explicit requirement like:
  - “Login page MUST use a two-column layout: left panel (branding, headline, metrics, chart), right panel (form).”
  - “Dashboard MUST show four metric cards (e.g. Active Tenants, Active Users, User Groups, Roles) and a Recent Activity section.”

So:

- **Nothing fails** when the login is a single centered form or the dashboard is a bullet list of permissions.
- The implementer checklist is about auth, API wiring, and route guards—**not** “match Figma screenshot for login/dashboard.”

Visual fidelity was **undefined** in the spec and tasks, so the model optimized for what was specified: correct behavior and APIs, not layout and aesthetics.

---

## 4. Scope and Priority

You asked for, in one go:

- Auth and session
- Platform hub with four cards and role-based visibility
- Full User Management shell and ~7 areas (Dashboard, Tenants, Users, Groups, Roles, Permissions, Audit Logs)
- List/create/edit/status for four entity types, permissions read-only, audit with filters
- Real APIs, no mocks, updatedAt handling, error handling

That’s 15+ routes and many screens. With:

- No visual acceptance criteria,
- Strong emphasis on “wire to real APIs” and “remove mocks,”

the natural outcome is **functionality-first**: get routes, auth, and CRUD right; treat layout as secondary. Under that pressure, “match the Figma Make look” is the first thing that gets dropped because it’s not in the task list and doesn’t break any test.

---

## 5. What Was Intentionally Removed vs. What Was Never Required

Some of the “missing” UI was **by design** from your instructions:

- **Demo credentials box** — explicitly removed.
- **Demo Mode toggle** — explicitly removed.
- **Sign up** — replace with “Contact your administrator.”

So the implemented login is *consistent* with those choices. What was **not** specified was:

- Keep the **split layout** (left panel + right form).
- Keep the **left panel content** (headline, metrics, chart, checkmarks) as static or placeholder.
- Dashboard **metric cards** (3 Tenants, 6 Users, etc.) and **Recent Activity** section.

So the gap is partly “we didn’t ask for those elements in the spec,” not only “the MCP didn’t see them.”

---

## 6. External Take: Figma Make vs. MCP on “Real” Figma Files

From [Sergei Chyrkov’s comparison](https://sergeichyrkov.com/blog/how-to-turn-figma-designs-into-code-figma-make-vs-figma-mcp-(with-cursor)):

- **Figma Make** “works by analyzing **screenshots**” and generates HTML/CSS from that.
- **Figma MCP** “lets the AI read your **actual Figma file** — including layers, variables, and auto layouts.”

So:

- For **standard Figma design files**, MCP can read structure, variables, and layout and produce closer, more faithful code.
- For **Figma Make**, the MCP may be reading Make’s *output* (e.g. generated app/code structure), which is not the same as a designer’s Figma file with layers and tokens. So even when “get_design_context” works on Make, the *kind* of context (file names + short descriptions vs. layout + variables) is different and weaker for pixel-level fidelity.

---

## 7. Root Causes — Summary

| Cause | Explanation |
|-------|-------------|
| **Figma Make vs. Figma Design** | MCP supports Make only for `get_design_context`; `get_variable_defs` and `get_metadata` are Design-only. The design context you get for Make looks like code/structure, not full layout and tokens, so the model had a vague signal and filled in minimally. |
| **“Adapt” in the prompt** | The spec explicitly said “adapt” and “wire to real APIs” and “remove demo UI.” That frames the design as inspiration, not source of truth, and encourages a functional adaptation. |
| **No visual acceptance criteria** | Spec and tasks never required “two-column login,” “four metric cards,” “Recent Activity,” or “match screenshot.” So the implementation was never wrong by the written criteria. |
| **Single large scope** | One big pass over 15+ routes and many screens, with priority on auth and APIs, so visual polish was deprioritized and dropped. |
| **Intentional removals** | Demo box and Demo Mode were removed on purpose; the rest of the “missing” UI (left panel, dashboard cards) was never written down as requirements. |

So: **it wasn’t only the MCP.** The combination of (1) Figma Make giving weaker context than a Design file, (2) “adapt” and “wire real APIs” in the prompt, (3) no visual acceptance criteria, and (4) large scope led to a correct-but-minimal UI.

---

## 8. What You Can Do Next Time — Practical Fixes

### 8.1 Design source: Prefer Figma Design over Figma Make when possible

- If the same UI exists (or can be recreated) in a **Figma Design file** (figma.com/design/...), use that URL with the MCP.
- Then you get `get_design_context` **and** `get_variable_defs` and `get_metadata`, so the model gets real layout and tokens.
- If you must stay on Figma Make, treat it as “structure and intent only” and add **explicit visual requirements** (see below) so the model doesn’t guess.

### 8.2 Change the wording in the spec/prompt

- **Avoid:** “Adapt the Figma design to our stack.”
- **Prefer:** “Replicate the layout and visuals of [the design]; only change: (1) remove demo credentials and Demo Mode, (2) wire to our real APIs and auth, (3) use our stack (Vite, React, …).”
- Or: “Treat the Figma Make design as **source of truth** for layout and structure; match it screen-by-screen. Only substitute: real auth, real APIs, no demo UI.”

That keeps “match the design” as the default and limits “adaptation” to the few things you explicitly list.

### 8.3 Add explicit visual acceptance criteria per screen

Add to the spec (or a design appendix) **concrete** layout requirements, for example:

- **Login:** “Two-column layout: left panel (branding, headline, metrics cards, Asset Health Trend chart, footer checkmarks), right panel (Welcome back, email, password, Sign In, ‘Contact your administrator’). No demo credentials box.”
- **Dashboard:** “Four metric cards in a 2×2 grid (e.g. Active Tenants, Active Users, User Groups, Roles) with icons and short descriptions; below that, a Recent Activity section with at least one sample row. Match Figma Make layout and spacing.”

Then reference these in **tasks** (e.g. “T009: Implement login page; **must** match two-column layout and left-panel content from design”).

### 8.4 Implement in small batches and validate visually

- **Option A — Screen-by-screen:** Implement and **validate** one screen at a time: e.g. login only → compare to Figma/screenshot → then platform hub → then shell → then dashboard → then each entity screen.
- **Option B — Bite-sized batches:** e.g. (1) Login + platform hub, (2) Shell + dashboard, (3) Tenants, (4) Users, (5) Groups + Roles, (6) Permissions + Audit. After each batch, check against the design and fix before moving on.

This prevents “everything works but nothing looks right” at the end.

### 8.5 Use get_design_context + get_screenshot per frame and validate

- Follow the [Figma “Implement Design” skill](https://developers.figma.com/docs/figma-mcp-server/skill-implement-design/): for **each** screen/frame, call `get_design_context` and `get_screenshot` with the **specific node ID** for that frame.
- In the task, say: “Implement this screen; use the attached screenshot as source of truth; validate layout and styling against it before marking done.”
- For Figma Make you may still get limited tokens, but the **screenshot** gives a clear visual target so the model can match layout and structure even without full metadata.

### 8.6 One screen per implement run (or very small scope)

- Run the implement flow for **one** screen at a time (e.g. “Implement only the login page to match the Figma Make design; two-column layout, left panel with branding and metrics, right panel form”).
- That keeps context focused and makes it easier for the model to prioritize visual fidelity instead of “get all 15 routes working.”

---

## 9. Short Checklist for “Design Fidelity” Next Time

- [ ] Prefer **Figma Design** URL over Figma Make when you need tokens and metadata.
- [ ] Prompt says **“replicate / match”** the design, with a short list of **allowed** changes (no demo UI, real APIs, our stack).
- [ ] Spec or design doc has **per-screen layout requirements** (e.g. “Login: two-column, left panel …, right panel …”).
- [ ] Tasks reference those requirements (e.g. “Login page **must** match two-column layout”).
- [ ] Implementation is **incremental** (one screen or one small batch) with a **visual check** (screenshot or Figma) before moving on.
- [ ] Each screen uses **get_design_context** (and **get_screenshot**) for that screen’s **node ID**, not only the root Make node.

---

## 10. References

- [Figma MCP — Tools and prompts](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/) (get_design_context supports Figma Make; get_variable_defs / get_metadata are Figma Design only).
- [Figma MCP — Implement Design skill](https://developers.figma.com/docs/figma-mcp-server/skill-implement-design/) (workflow: node ID → get_design_context → get_screenshot → translate → validate).
- [Figma Make vs. Figma MCP (with Cursor)](https://sergeichyrkov.com/blog/how-to-turn-figma-designs-into-code-figma-make-vs-figma-mcp-(with-cursor)) (Make = screenshot-based; MCP = file structure/variables; better fidelity with Design files).
- Your [FIGMA_MAKE_DESIGN_INVENTORY.md](./FIGMA_MAKE_DESIGN_INVENTORY.md) (what the MCP returned for the Make file: code-style paths and one-line descriptions).
- Your [specs/008-frontend-usermanagement/spec.md](./specs/008-frontend-usermanagement/spec.md) and conversation (original “adapt” prompt and scope).

---

*This analysis is in the repo root so you can reuse it for the next design-to-implementation flow (speckit + Figma/Make + MCP) and adjust prompts, spec, and process to get the visual result you want.*
