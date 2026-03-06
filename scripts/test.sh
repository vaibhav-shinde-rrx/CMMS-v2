#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
echo "Testing backend..."
(cd backend && uv run pytest)
echo "Test done."
