# Data Model: 004 Docker Stack Reliable Startup

**Feature**: Docker stack reliable startup  
**Date**: 2026-03-06

This feature does not introduce or change domain entities, database tables, or application data models. It only affects infrastructure and startup behavior.

## Stack topology (operational)

The following describes the *runtime dependency and ordering* of services, not a persistent data model.

| Service   | Depends on        | Condition (compose)   | Notes                                      |
|-----------|-------------------|------------------------|--------------------------------------------|
| postgres  | —                 | —                      | Must start first.                           |
| backend   | postgres          | service_started        | Retries migration/connect up to 30–60 s.   |
| frontend  | backend           | service_started (or service_healthy if backend has healthcheck) | Starts after backend. |
| adminer   | postgres          | —                      | Per 003 contract.                          |

No entities, attributes, or relationships are added. For domain data models, see specs 001/002.
