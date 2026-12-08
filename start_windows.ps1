$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Flask Backend Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# --------------------------------------------------
# Step 1: Navigate to project directory
# --------------------------------------------------

Write-Host "[1/5] Locating project directory..." -ForegroundColor Yellow

Set-Location -LiteralPath $PSScriptRoot

if (-not (Test-Path ".\app.py")) {
    throw "app.py was not found."
}

Write-Host "Project: $(Get-Location)" -ForegroundColor Green

# --------------------------------------------------
# Step 2: Verify Python 3.12
# --------------------------------------------------

Write-Host "[2/5] Checking Python..." -ForegroundColor Yellow

$pythonVersion = py -3.12 --version

if ($LASTEXITCODE -ne 0) {
    throw "Python 3.12 is not available."
}

Write-Host $pythonVersion -ForegroundColor Green

# --------------------------------------------------
# Step 3: Load saved environment variables
# --------------------------------------------------

Write-Host "[3/5] Loading saved credentials..." -ForegroundColor Yellow

$env:JWT_SECRET_KEY = [Environment]::GetEnvironmentVariable(
    "JWT_SECRET_KEY",
    "User"
)

$env:GRADEX_INTERNAL_API_KEY = [Environment]::GetEnvironmentVariable(
    "GRADEX_INTERNAL_API_KEY",
    "User"
)

if ([string]::IsNullOrWhiteSpace($env:JWT_SECRET_KEY)) {
    throw "JWT_SECRET_KEY is missing."
}

if ([string]::IsNullOrWhiteSpace($env:GRADEX_INTERNAL_API_KEY)) {
    throw "GRADEX_INTERNAL_API_KEY is missing."
}

Write-Host "JWT secret loaded." -ForegroundColor Green
Write-Host "Internal API key loaded." -ForegroundColor Green

# --------------------------------------------------
# Step 4: Check database and port availability
# --------------------------------------------------

Write-Host "[4/5] Checking database and port..." -ForegroundColor Yellow

if (-not (Test-Path ".\instance\gradex.db")) {
    throw "GradeX database is missing. Database initialization is required."
}

$listener = Get-NetTCPConnection `
    -LocalPort 5000 `
    -State Listen `
    -ErrorAction SilentlyContinue |
    Where-Object {
        $_.LocalAddress -in @(
            "127.0.0.1",
            "0.0.0.0",
            "::",
            "::1"
        )
    }

if ($listener) {
    Write-Host "Port 5000 is already occupied." -ForegroundColor Yellow
    Write-Host "Flask may already be running."
    Write-Host "Stop the existing backend before starting another."
    exit 1
}

Write-Host "Database found." -ForegroundColor Green
Write-Host "Flask port is available." -ForegroundColor Green

# --------------------------------------------------
# Step 5: Start Flask backend
# --------------------------------------------------

Write-Host "[5/5] Starting Flask backend..." -ForegroundColor Yellow

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Backend Starting" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "Backend URL: http://127.0.0.1:5000"
Write-Host "Press Ctrl+C to stop the backend."
Write-Host ""

py -3.12 -m flask --app app:app run `
    --host=127.0.0.1 `
    --port=5000 `
    --no-debugger `
    --no-reload