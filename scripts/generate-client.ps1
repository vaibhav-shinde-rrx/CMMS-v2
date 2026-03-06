# Generate API client from OpenAPI (placeholder until backend exposes full OpenAPI)
# Usage: ./scripts/generate-client.ps1
$ErrorActionPreference = 'Stop'
$root = (Get-Item $PSScriptRoot).Parent.FullName
Set-Location $root
# Phase 1: no OpenAPI client yet; script is no-op or echoes message
Write-Host "generate-client: OpenAPI client generation will be added when backend exposes /api/v1/openapi.json"
