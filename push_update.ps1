<#
.SYNOPSIS
    Safe one-command test, secret-guard, commit, and push helper for Braking Bad AI.
.EXAMPLE
    .\push_update.ps1 "Update chat layout"
#>
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateNotNullOrEmpty()]
    [string]$Message
)

$ErrorActionPreference = "Stop"

$GitExe = if (Get-Command git -ErrorAction SilentlyContinue) {
    "git"
} elseif (Test-Path "C:\Program Files\Git\cmd\git.exe") {
    "C:\Program Files\Git\cmd\git.exe"
} else {
    Write-Error "Git is not installed or not found on PATH."
    exit 1
}

Write-Host "[1/4] Running unit test suite..." -ForegroundColor Cyan
& "C:\Python313\python.exe" -B -m unittest discover -s engineering/tests
if ($LASTEXITCODE -ne 0) {
    Write-Error "Unit tests failed. Aborting commit and push."
    exit $LASTEXITCODE
}

Write-Host "[2/4] Staging changes and checking for secret files..." -ForegroundColor Cyan
& $GitExe add -A
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$statusLines = & $GitExe status --porcelain
$stagedFiles = & $GitExe diff --cached --name-only

$forbidden = @()
foreach ($line in ($statusLines + $stagedFiles)) {
    if ($line -match '(^|[\s/\\])(\.env(\.|$)|.*\.key$|.*\.pem$|secrets\.)') {
        $forbidden += $line
    }
}
if ($forbidden.Count -gt 0) {
    Write-Error "ABORTED: Forbidden secret/.env file detected in git status/staging: $($forbidden -join ', ')"
    exit 1
}

if (-not $stagedFiles) {
    Write-Host "Nothing to commit (working tree clean)." -ForegroundColor Yellow
    exit 0
}

Write-Host "[3/4] Committing changes..." -ForegroundColor Cyan
& $GitExe commit -m $Message
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "[4/4] Pushing to origin/main..." -ForegroundColor Cyan
& $GitExe push origin main
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Done: committed and pushed to origin/main." -ForegroundColor Green
