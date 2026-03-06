# Run backend and frontend tests
$ErrorActionPreference = 'Stop'
$root = (Get-Item $PSScriptRoot).Parent.FullName
Set-Location $root
Write-Host "Testing backend..."
Push-Location backend; uv run pytest; Pop-Location
Write-Host "Test done."
