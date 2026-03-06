# CMMS Backend

FastAPI application. Python 3.12+, uv, Pydantic v2.

## Setup

```bash
uv sync
```

## Run

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Lint / type check

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy app/
```

## Test

```bash
uv run pytest
```

## Health

- GET /health — liveness  
- GET /ready — readiness (stubbed in Phase 1; no DB)
