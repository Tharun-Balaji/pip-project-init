# freeze.ps1
# Rebuilds requirements.txt from a clean virtual environment,
# so dev-only packages never get included.
# Run from the project folder:
#   powershell -ExecutionPolicy Bypass -File .\freeze.ps1

# Stop on PowerShell errors
$ErrorActionPreference = "Stop"

$venv    = "$env:TEMP\prod"               # temporary environment
$py      = "$venv\Scripts\python.exe"     # its Python interpreter
$logFile = "freeze.log"

# Print a message and append it to the log file
function Write-Log($message) {
    $line = "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  $message"
    Write-Host $line
    Add-Content -Path $logFile -Value $line
}

# Native commands (python, pip) don't stop the script on failure, so check them
function Assert-Success($step) {
    if ($LASTEXITCODE -ne 0) {
        Write-Log "ERROR: $step failed. requirements.txt was not changed."
        exit 1
    }
}

Write-Log "Starting freeze"

# Remove any old environment so removed packages don't linger
if (Test-Path $venv) {
    Write-Log "Removing old environment: $venv"
    Remove-Item $venv -Recurse -Force
}

Write-Log "Creating clean environment"
python -m venv $venv
Assert-Success "Creating environment"

Write-Log "Installing runtime packages"
& $py -m pip install -r requirements.txt
Assert-Success "Package install"

Write-Log "Freezing versions"
$packages = & $py -m pip freeze
Assert-Success "pip freeze"

# Write only after every step has succeeded
$packages | Set-Content requirements.txt
Write-Log "Done: $(@($packages).Count) packages written to requirements.txt"
