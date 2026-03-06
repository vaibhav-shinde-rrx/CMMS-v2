#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
echo "Linting backend..."
(cd backend && uv run ruff check . && uv run ruff format --check .)
echo "Linting frontend..."
(cd frontend && npm run lint)
echo "Lint done."
