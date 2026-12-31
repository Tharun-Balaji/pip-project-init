$ErrorActionPreference = "Stop"

Write-Host "Starting freeze..." -ForegroundColor Cyan

# 1. Activate .venv only if no virtual environment is already active
if (-not $env:VIRTUAL_ENV) {
    $activate = ".\.venv\Scripts\Activate.ps1"
    if (-not (Test-Path $activate)) {
        throw "No .venv found in $(Get-Location). Create it with: python -m venv .venv"
    }
    Write-Host "Activating .venv"
    . $activate
}
Write-Host "Using environment: $env:VIRTUAL_ENV"

# 2. Get package names from requirements-dev.txt
Write-Host "Reading requirements-dev.txt"
$dev = Get-Content requirements-dev.txt |
    Where-Object { $_ -match '^\s*[A-Za-z0-9]' } |
    ForEach-Object { ($_ -split '[=<>!~\[; #]')[0].Trim() -replace '[_.]', '-' }

# 3. List installed packages
Write-Host "Running pip freeze"
$packages = python -m pip freeze
if ($LASTEXITCODE -ne 0) { throw "pip freeze failed, requirements.txt not changed" }

# 4. Sort each package into "added" or "skipped"
$added = @()
$skipped = @()
foreach ($package in $packages) {
    # Take just the name, e.g. "pytest==8.0.0" -> "pytest"
    $name = ($package -split '==| @ ')[0] -replace '[_.]', '-'

    if ($name -in $dev) { $skipped += $package }
    else { $added += $package }
}

# 5. Show what happens to each one
Write-Host "`nSkipped, dev packages ($($skipped.Count)):" -ForegroundColor Yellow
$skipped | ForEach-Object { Write-Host "  - $_" -ForegroundColor Yellow }

Write-Host "`nAdded to requirements.txt ($($added.Count)):" -ForegroundColor Green
$added | ForEach-Object { Write-Host "  + $_" -ForegroundColor Green }

# 6. Save the result
$added | Set-Content requirements.txt
Write-Host "`nDone. requirements.txt updated." -ForegroundColor Cyan
