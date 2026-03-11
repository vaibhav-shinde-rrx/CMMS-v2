# Generate API client from OpenAPI (optional). Frontend uses typed client in frontend/src/client/.
# Usage: ./scripts/generate-client.ps1
# Prereq: Backend running so http://localhost:8000/openapi.json is available.
$ErrorActionPreference = 'Stop'
$root = (Get-Item $PSScriptRoot).Parent.FullName
Set-Location $root
# Typed client (auth, tenants, users, user-groups, roles, permissions, audit-logs) lives in frontend/src/client/.
# To regenerate from OpenAPI: ensure backend is up, then run @hey-api/openapi-ts or similar against http://localhost:8000/openapi.json
Write-Host "generate-client: Typed API client is in frontend/src/client/. Backend OpenAPI at http://localhost:8000/openapi.json for optional regeneration."
