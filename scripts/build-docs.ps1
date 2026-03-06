# Build MkDocs documentation
$ErrorActionPreference = 'Stop'
$root = (Get-Item $PSScriptRoot).Parent.FullName
Set-Location $root
if (Test-Path "docs/mkdocs.yml") {
  Push-Location docs; mkdocs build 2>$null; if (-not $?) { python -m mkdocs build }; Pop-Location
  Write-Host "Docs built to docs/site/"
} else {
  Write-Host "MkDocs config not found at docs/mkdocs.yml; skipping."
}
