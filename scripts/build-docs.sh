#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
if [ -f "docs/mkdocs.yml" ]; then
  (cd docs && mkdocs build 2>/dev/null || python -m mkdocs build)
  echo "Docs built to docs/site/"
else
  echo "MkDocs config not found at docs/mkdocs.yml; skipping."
fi
