# Sub-Spec: Docker Runtime Fixes (Backend Uvicorn + Frontend Port)

**Parent spec**: [003-docker-build-adminer](../../spec.md)  
**Created**: 2026-03-06  
**Status**: Draft  
**Input**: Fix two runtime failures so that a single command `docker compose up --build` successfully starts all services: backend (FastAPI/uvicorn), frontend (Vite build via nginx), PostgreSQL, and Adminer. Current failures: (1) Backend container — uvicorn executable not found in PATH. (2) Frontend container — port 80 not available on Windows (reserved or blocked).

## Clarifications

### Session 2026-03-06

- Q: Where should the frontend port fix live — main compose (change default from 80) or override only for Windows? → A: Override for Windows only: keep port 80 in main compose; provide compose.override.yml or documented override that maps frontend to an alternative port (e.g. 3000) for Windows.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Backend Container Starts and Serves API (Priority: P1)

As a developer or operator, I run `docker compose up --build` so that the backend container starts and the application server runs correctly. The backend must respond to HTTP requests on its configured port (e.g. 8000).

**Why this priority**: Without the backend running, the API is unavailable and the stack is incomplete.

**Independent Test**: After `docker compose up --build`, the backend container stays running (no exit); a request to the backend health or API endpoint (e.g. http://localhost:8000/health) returns a successful response.

**Acceptance Scenarios**:

1. **Given** the Compose stack is started, **When** the backend container runs, **Then** the application server process (e.g. uvicorn) is available in the container and does not fail with "executable file not found".
2. **Given** the backend is running, **When** I open the backend API URL in a browser or curl, **Then** I receive a valid response (e.g. health or docs).
3. **Given** a clean build, **When** I run `docker compose up --build`, **Then** the backend service starts and remains running without crashing.

---

### User Story 2 - Frontend Container Starts and Is Reachable (Priority: P1)

As a developer or operator, I run `docker compose up --build` so that the frontend container starts and the built application is served (e.g. via nginx). I must be able to open the frontend in a browser. On Windows, if port 80 is unavailable or forbidden, the frontend must use a different host port so that the service can start and be reachable.

**Why this priority**: Without the frontend serving, users cannot access the UI; port binding must work on the target environment (including Windows).

**Independent Test**: After `docker compose up --build`, the frontend container stays running; opening the configured frontend URL (host port) in a browser loads the application or a valid response.

**Acceptance Scenarios**:

1. **Given** the Compose stack is started, **When** the frontend container runs, **Then** it does not fail with "ports are not available" or "access forbidden" on the configured host port.
2. **Given** the frontend is running, **When** I open the frontend URL in a browser, **Then** I can reach the served application (or nginx response).
3. **Given** the host environment reserves or blocks port 80 (e.g. Windows), **When** I use the provided override (e.g. compose.override.yml) or documented override, **Then** the frontend service binds to an alternative port (e.g. 3000) and the URL is documented so that users know which port to use.

---

### User Story 3 - Full Stack Up with One Command (Priority: P2)

As a developer or operator, I run a single command (`docker compose up --build`) so that all four services — backend, frontend, PostgreSQL, and Adminer — start successfully and are reachable at their documented URLs.

**Why this priority**: Delivers the parent spec goal: one command brings up the entire stack.

**Independent Test**: Run `docker compose up --build`; all four services start; backend API, frontend, and Adminer (http://127.0.0.1:8080) are reachable; PostgreSQL is running and used by the backend.

**Acceptance Scenarios**:

1. **Given** a clean clone and configured environment, **When** I run `docker compose up --build`, **Then** no service fails to start due to missing executable (backend) or port binding (frontend).
2. **Given** the stack is up, **When** I open the documented URLs, **Then** backend API, frontend, and Adminer (http://127.0.0.1:8080) respond; PostgreSQL is available to the backend.
3. **Given** Windows as the host, **When** port 80 is unavailable, **Then** the override (e.g. compose.override.yml) or documented override allows the frontend to use another port and the change is documented.

---

### Edge Cases

- What if the host has no port available in a chosen range? Document the port mapping and how to override it (e.g. via env or override file).
- What if the backend runtime image has a different layout (e.g. venv not at /app/.venv)? The fix must ensure the application server executable is on PATH or invoked by absolute path in the container.
- What if multiple Compose overrides exist? The default or documented setup must work on Windows with port 80 blocked.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The backend container MUST start successfully and run the application server (e.g. uvicorn) so that the API responds on the configured port; the executable MUST be available in the container (PATH or explicit invocation).
- **FR-002**: The frontend container MUST start successfully and serve the built application (e.g. via nginx). The main Compose file MUST keep port 80 as the default. When port 80 is reserved or forbidden on the host (e.g. Windows), an override (e.g. compose.override.yml) or documented override MUST map the frontend to an alternative host port (e.g. 3000) and this MUST be documented.
- **FR-003**: A single command (`docker compose up --build`) MUST start all four services — backend, frontend, PostgreSQL, Adminer — without runtime errors from missing executables or port binding failures.
- **FR-004**: Adminer MUST remain available at http://127.0.0.1:8080 (or the configured ADMINER_PORT) as in the parent spec.
- **FR-005**: The backend API MUST be reachable on its configured port (e.g. 8000); the frontend MUST be reachable on the configured host port (documented in quickstart or Compose).
- **FR-006**: The override (or documented override) that changes the frontend host port for Windows MUST be documented so that users know which URL to use when port 80 is unavailable; the main compose keeps port 80.

### Key Entities

- **Backend container**: Runtime image that must have the application server executable on PATH or runnable so that the process does not exit with "executable file not found".
- **Frontend container**: Serves the built app; main compose keeps port 80; an override (e.g. compose.override.yml) provides an alternative host port when 80 is blocked on Windows.
- **Compose configuration**: Defines or overrides port mappings and service commands so that one command starts the full stack successfully on the target host.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Running `docker compose up --build` completes without the backend container exiting with "uvicorn" (or application server) not found in PATH.
- **SC-002**: Running `docker compose up --build` completes without the frontend container failing due to port 80 binding; when port 80 is blocked (e.g. Windows), the override uses an alternative port and the URL is documented.
- **SC-003**: After the stack is up, the backend API responds (e.g. http://localhost:8000/health returns 200); the frontend is reachable at its documented URL; Adminer is reachable at http://127.0.0.1:8080; PostgreSQL is running.
- **SC-004**: The same Compose configuration (or documented override for Windows) works so that a developer on Windows can start the full stack with one command and access all services.

## Assumptions

- The parent spec (003) has already addressed frontend build (lock file) and Adminer in compose; this sub-spec addresses only runtime failures: backend executable in container and frontend port binding on Windows.
- The backend uses a virtual environment (e.g. .venv) in the builder stage; the fix will ensure the runtime stage has the correct PATH or invocation so that uvicorn (or the chosen server) is found.
- Port 80 on Windows may be reserved by the OS, IIS, or another service; the solution will provide an override (e.g. compose.override.yml) that maps the frontend to an alternative host port and document it; main compose keeps port 80.
- No change to the application code (FastAPI, Vite) is required; only Docker and Compose configuration.

## Dependencies

- Depends on parent spec 003-docker-build-adminer (Compose with backend, frontend, postgres, adminer; frontend build and Adminer already in place). This sub-spec fixes runtime issues only.
