# Phase 8 — Docker Stack: Windows Port 80 & Adminer (Final Speckit Flow)

**Feature:** Fix the two remaining Docker stack issues so the full stack starts and stays up on Windows without code/spec drift: (1) frontend cannot bind to host port 80 on Windows (access forbidden); (2) Adminer login uses the wrong username. This phase is **spec-as-source-of-truth**: minimal code touch, document root cause and contract in one place, run one Speckit flow to verify and close the loop.

**Dependencies:** Spec 001 (foundation), 003 (Docker + Adminer), 004-docker-stack-startup (or equivalent) in place. Repository has `compose.yml`, `compose.override.yml`, `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`, `.env.example`, and constitution at `.specify/memory/constitution.md`.

**Output artifacts:** This document (explanation + plan); optionally a small spec under `specs/` if you create a new branch; updates only to compose/env/docs as needed. No change to constitution, `backend/pyproject.toml`, or application logic.

---

## 1. Deep-dive: what was wrong

### 1.1 Frontend container: “ports are not available … port 80 … access forbidden”

**Observed:**  
`Error response from daemon: ports are not available: exposing port TCP 0.0.0.0:80 -> 127.0.0.1:0: listen tcp 0.0.0.0:80: bind: An attempt was made to access a socket in a way forbidden by its access permissions.`

**Root cause:**  
On Windows, **host port 80** is often:

- **Reserved** (e.g. by Windows HTTP.sys or IIS), or  
- **Restricted** so only processes with elevated (admin) rights can bind to it.

Docker Desktop runs containers that bind to host ports; when the frontend service in `compose.yml` was set to `80:80`, the daemon tried to bind to host port 80 and hit that Windows restriction, so the frontend container never started. Postgres, backend, and Adminer use other ports (5432 internal, 8000, 8080) and were unaffected.

**Fix (already applied in codebase):**  
In `compose.yml`, the frontend host port is **configurable and no longer defaults to 80**:

- Use `"${FRONTEND_PORT:-8081}:80"` so the default host port is **8081** (container still listens on 80).
- Add `FRONTEND_PORT=8081` (or desired port) to `.env.example` and document that on Windows, port 80 may require admin or be reserved.

Result: `docker compose up -d --build` can bring the frontend up on http://localhost:8081 (or whatever `FRONTEND_PORT` is set to) without needing port 80 on the host.

**Contract (source of truth):**  
- Base stack: frontend is reachable at **host port** given by `FRONTEND_PORT` (default 8081), container port 80.  
- `compose.override.yml` may override (e.g. `5173:80` for dev); then frontend is at 5173 when override is used.

---

### 1.2 Adminer: “password authentication failed for user postgres”

**Observed:**  
Adminer login with **Server:** `postgres`, **Username:** `postgres`, **Password:** (empty or wrong) →  
`FATAL: password authentication failed for user "postgres"`.

**Root cause:**  
The Compose stack defines Postgres with **custom user/database** via env:

- `POSTGRES_USER=cmms`  
- `POSTGRES_DB=cmms`  
- `POSTGRES_PASSWORD=changethis` (or value from `.env`)

Postgres does **not** create a user named `postgres` with that password; the primary DB user is **cmms**. Using Username **postgres** in Adminer is therefore wrong and causes authentication failure.

**Fix (documentation / contract):**  
- In docs (README, quickstart, or this phase doc): state that for Adminer, **Username** must be the same as `POSTGRES_USER` (default **cmms**), **Password** = `POSTGRES_PASSWORD` (default `changethis`), **Database** = `POSTGRES_DB` (default **cmms**), **Server** = `postgres`.  
- No code change required; only clear instructions so developers use the correct credentials.

---

## 2. Relationship to repo and constitution

| Item | Role |
|------|------|
| **Constitution** (`.specify/memory/constitution.md`) | Principle VII (Docker & build reproducibility): stack must come up with `docker compose up --build`; no change to Principle VII required; this phase satisfies it on Windows by avoiding port 80. |
| **compose.yml** | Defines services and ports; frontend host port must be configurable (e.g. `FRONTEND_PORT:-8081`). |
| **compose.override.yml** | May override frontend port (e.g. 5173:80); must not mount full `./backend:/app` (override rule from 004). |
| **.env.example** | Must document `FRONTEND_PORT` and `POSTGRES_*` (and Adminer login hint). |
| **backend/pyproject.toml** | No change; backend remains uv + pyproject.toml per constitution. |
| **docker/** | No change unless a future spec requires it. |

Specs remain source of truth: this phase only adjusts compose/docs and the **contract** for ports and Adminer login; no new application behaviour.

---

## 3. Input reference (what to use at each step)

| Step      | FRD | Data model | Constitution | Other |
|-----------|-----|------------|--------------|-------|
| Specify   | No  | No         | **Yes** (Principle VII) | compose.yml, compose.override.yml, .env.example, 001/003/004 |
| Clarify   | No  | No         | Yes          | Spec |
| Plan      | No  | No         | **Yes**       | Spec |
| Tasks     | No  | No         | Optional     | Spec, Plan |
| Implement | No  | No         | No           | Tasks, Spec |

---

## 4. Step 1: Specify (optional — only if you want a formal spec)

**Command:** `/speckit.specify`  
**When:** If you want a dedicated spec branch (e.g. `00X-docker-windows-port-adminer`). Otherwise, treat this document as the spec and go to **Step 5 (Verification)**.

**Prompt to paste (if running specify):**

> /speckit.specify
>
> Docker stack on Windows: frontend must not require host port 80 (Windows often forbids or reserves it). The spec must require that the frontend service use a configurable host port (e.g. FRONTEND_PORT, default 8081) in compose.yml so `docker compose up --build` starts all services including frontend. Adminer login must be documented: use POSTGRES_USER (default cmms), POSTGRES_PASSWORD, POSTGRES_DB; Server = postgres. No change to constitution, backend pyproject.toml, or application code. Align with Principle VII (Docker & build reproducibility).

---

## 5. Step 2–4: Clarify → Plan → Tasks

- **Clarify:** `/speckit.clarify` if you created a spec and anything is ambiguous.  
- **Plan:** `/speckit.plan` from the spec folder (Constitution + Spec).  
- **Tasks:** `/speckit.tasks` from the spec folder; keep tasks limited to compose, .env.example, and docs.

If you **did not** run specify (no new spec), skip to **Step 6** and use the checklist there as the only verification.

---

## 6. Step 5: Implement (minimal)

**Already done in codebase (no speckit needed for these):**

1. **compose.yml**  
   - Frontend ports: `"${FRONTEND_PORT:-8081}:80"` (default host 8081).

2. **.env.example**  
   - `FRONTEND_PORT=8081` and a short comment that on Windows, port 80 may be reserved or require admin.

**You should add (by hand or via implement):**

3. **Docs (README or quickstart)**  
   - State that frontend is at **http://localhost:8081** (or `FRONTEND_PORT`) when using base compose.  
   - Add an **Adminer** subsection: Server = `postgres`, Username = `POSTGRES_USER` (default **cmms**), Password = `POSTGRES_PASSWORD`, Database = `POSTGRES_DB` (default **cmms**).

4. **Optional:** In `specs/004-docker-stack-startup/contracts/compose-startup.md` (or equivalent), add:  
   - Frontend host port: `FRONTEND_PORT` (default 8081); on Windows, do not rely on port 80.  
   - Adminer login: use `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB`; Server = `postgres`.

---

## 7. Step 6: Verification (single Speckit + Cursor flow)

Run these in order so the whole flow completes in one go:

1. **Constitution**  
   - [ ] `.specify/memory/constitution.md` is unchanged; Principle VII still requires Docker stack to come up with one command.

2. **Compose and env**  
   - [ ] `compose.yml` frontend uses `"${FRONTEND_PORT:-8081}:80"`.  
   - [ ] `.env.example` contains `FRONTEND_PORT=8081` and Adminer/login hint (POSTGRES_USER = cmms, etc.).

3. **Start stack (detached)**  
   - [ ] From repo root: `docker compose up -d --build`.  
   - [ ] `docker compose ps -a`: all four services (postgres, backend, frontend, adminer) show **Up** (or healthy).  
   - [ ] No error about port 80 or “access forbidden”.

4. **Reachability**  
   - [ ] Backend: http://localhost:8000/health returns 200.  
   - [ ] Frontend: http://localhost:8081 (or your `FRONTEND_PORT`) loads the app.  
   - [ ] Adminer: http://127.0.0.1:8080 (or ADMINER_PORT); log in with **Username** = cmms, **Password** = changethis (or your `POSTGRES_PASSWORD`), **Database** = cmms, **Server** = postgres → connection succeeds.

5. **Docs**  
   - [ ] README or quickstart mentions frontend URL (port 8081 or FRONTEND_PORT) and Adminer login (cmms / POSTGRES_PASSWORD / cmms / postgres).

6. **Override (optional)**  
   - [ ] With `compose.override.yml` that maps e.g. 5173:80 for frontend, `docker compose up -d --build` still brings frontend up on 5173 and backend/venv rule is unchanged.

---

## 8. Summary: root cause and fix (one place)

| Issue | Root cause | Fix |
|-------|------------|-----|
| Frontend container won’t start | Host port 80 on Windows forbidden or reserved | Use configurable host port; default 8081 in compose (${FRONTEND_PORT:-8081}:80). Document in .env.example and README. |
| Adminer “password authentication failed for user postgres” | Wrong username: stack uses POSTGRES_USER=cmms, not postgres | Document Adminer login: Username = cmms (or POSTGRES_USER), Password = POSTGRES_PASSWORD, Database = cmms, Server = postgres. |

No new services, no change to backend tooling (uv + pyproject.toml), no API or app logic changes. Specs remain source of truth; this phase only fixes Windows port binding and Adminer usage via compose and docs.

---

## 9. Testing with Speckit and Cursor (single flow)

To complete everything in one Speckit flow without burning extra credits:

1. **Do not** create a new spec unless you need a branch for this phase. Use **this document** as the spec.  
2. **Implement** only the doc/contract updates (README or quickstart + optional compose-startup contract). Code changes (compose.yml, .env.example) are already applied.  
3. **Verify** by running the checklist in **Section 7** once:  
   - `docker compose up -d --build` → `docker compose ps -a` → health + frontend:8081 + Adminer (cmms/changethis/cmms/postgres).  
4. If anything fails, run `docker compose logs backend` and `docker compose logs frontend`; fix only compose or env (no broad code changes).

This keeps the solution in one place (this file + minimal compose/docs), aligned with the constitution and existing specs (001, 003, 004), and closes the loop with a single verification pass.
