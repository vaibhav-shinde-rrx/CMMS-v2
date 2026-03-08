# Research: 003-docker-build-adminer

**Feature**: Docker Compose build fix and Adminer  
**Date**: 2026-03-06

## 1. Frontend lock file and Docker build

**Decision**: Regenerate `package-lock.json` by running `npm install` in the frontend directory (with the same Node version as the Docker image, i.e. Node 20), then commit the updated lock file. Keep the Dockerfile logic `if [ -f package-lock.json ]; then npm ci; else npm install; fi` so that CI and Docker use `npm ci` for reproducible installs.

**Rationale**: `npm ci` requires an exact match between `package.json` and `package-lock.json`. The current failure is due to the lock file being out of sync (e.g. after adding or updating dependencies without re-running `npm install`). Regenerating the lock file and committing it is the standard fix and satisfies FR-002 and SC-005.

**Alternatives considered**:
- Switching to `npm install` only in the Dockerfile: Rejected because it is less reproducible and can produce different dependency trees across runs.
- Using a different package manager (pnpm/yarn): Rejected; constitution specifies npm and a single lockfile for the frontend.

## 2. Node/npm version in the frontend Dockerfile

**Decision**: Pin the base image to a specific Node 20 LTS tag (e.g. `node:20-alpine` or `node:20.18-alpine`) and document in the Dockerfile or plan that the lock file must be generated with the same major Node version. Do not introduce a separate npm version override unless a concrete version skew issue appears.

**Rationale**: The existing Dockerfile already uses `node:20-alpine`, which aligns with the constitution (Node 20 LTS). Pinning to a full tag (e.g. `20.18-alpine`) improves reproducibility; generating the lock file locally with Node 20 ensures compatibility. This satisfies FR-008.

**Alternatives considered**:
- Pinning npm explicitly via `npm install -g npm@x`: Rejected for now; Node 20 ships with a compatible npm; add only if needed.
- Using a `.nvmrc` or `engines` in package.json: Acceptable as a future enhancement; not required for this feature.

## 3. Adminer service in Compose

**Decision**: Add an `adminer` service to the main `compose.yml` (not in override), using the official `adminer` image. Bind the container port to the host as `127.0.0.1:${ADMINER_PORT:-8080}:8080` so the UI is reachable only on localhost. Set `depends_on: postgres`. Use the same PostgreSQL credentials as the backend via Compose env (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`); document in quickstart that users open `http://127.0.0.1:8080` (or the configured port) and log in with those credentials.

**Rationale**: Matches spec FR-004 (in main Compose, default on), FR-005 (same DB and credentials), and FR-006 (defined port, localhost only). The official Adminer image listens on 8080 inside the container; binding to `127.0.0.1` on the host satisfies the security clarification.

**Alternatives considered**:
- Putting Adminer in `compose.override.yml`: Rejected; spec requires default-on in main Compose.
- Using a profile: Rejected; spec requires the service to start with the rest of the stack.
- pgAdmin or another UI: Out of scope; spec limits this feature to Adminer.

## 4. Documentation of Adminer URL/port

**Decision**: Document in `specs/003-docker-build-adminer/quickstart.md` the Adminer URL (e.g. `http://127.0.0.1:8080`) and that login uses `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB`. Add a short comment in `compose.yml` next to the Adminer service listing the port and localhost binding.

**Rationale**: Satisfies FR-006 (port/URL documented). Quickstart is the natural place for run-time steps; Compose comments help anyone editing the file.
