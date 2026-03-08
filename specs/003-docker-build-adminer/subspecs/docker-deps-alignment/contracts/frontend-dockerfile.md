# Frontend Dockerfile Contract (docker-deps-alignment subspec)

**Feature**: Docker and Dependencies Alignment  
**Date**: 2026-03-06

This contract describes the expected structure of the frontend Dockerfile after implementation. It is an operator/build contract, not an API.

## Stages

| Stage | Base image | Purpose | Key steps |
|-------|------------|---------|-----------|
| install | node:20.19-alpine (or tag satisfying >=20.19) | Install dependencies only | COPY package.json package-lock.json; RUN npm ci |
| build | FROM install | Produce production build | COPY frontend source; RUN npm run build |
| serve | nginx:alpine | Serve static assets | COPY --from=build /app/dist to nginx html; EXPOSE 80; CMD nginx |

## Requirements

- Node version in the install (and build) stage MUST satisfy frontend dependency engine requirements (e.g. >=20.19).
- Install stage MUST use `npm ci` when package-lock.json is present (no `npm install` for reproducible build).
- Lock file MUST be generated with Node >=20.19 so that npm ci in the image does not emit EBADENGINE warnings.
- Serve stage MUST copy only the built output (e.g. dist/) from the build stage; no Node runtime in the final image.
