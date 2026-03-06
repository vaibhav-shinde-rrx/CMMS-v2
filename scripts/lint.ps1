# Lint backend and frontend
$ErrorActionPreference = 'Stop'
$root = (Get-Item $PSScriptRoot).Parent.FullName
Set-Location $root
Write-Host "Linting backend..."
Push-Location backend; uv run ruff check .; uv run ruff format --check .; Pop-Location
Write-Host "Linting frontend..."
Push-Location frontend; npm run lint; Pop-Location
Write-Host "Lint done."
