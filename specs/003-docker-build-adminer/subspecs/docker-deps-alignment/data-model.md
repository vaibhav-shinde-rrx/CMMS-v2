# Data Model: Docker and Dependencies Alignment (subspec)

**Feature**: Docker and Dependencies Alignment  
**Date**: 2026-03-06  
**Parent**: 003-docker-build-adminer

## Scope

This subspec does not introduce domain entities, persistent data, or schema changes. It affects only:

- **Build configuration**: Frontend Dockerfile (3-stage, Node 20.19-alpine, npm ci).
- **Lock file**: `frontend/package-lock.json` may be regenerated with Node >=20.19 and committed.
- **Documentation**: Quickstart or README content for Node version and port layout.

No data-model.md entities, validation rules, or state transitions are required.
