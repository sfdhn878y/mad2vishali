$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Vue Frontend Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# --------------------------------------------------
# Step 1: Locate frontend directory
# --------------------------------------------------

Write-Host "[1/6] Locating frontend directory..." -ForegroundColor Yellow

$frontendDirectory = Join-Path $PSScriptRoot "frontend"

if (-not (Test-Path $frontendDirectory)) {
    throw "Frontend directory was not found."
}

Set-Location -LiteralPath $frontendDirectory

if (-not (Test-Path ".\package.json")) {
    throw "package.json was not found."
}

Write-Host "Frontend: $(Get-Location)" -ForegroundColor Green

# --------------------------------------------------
# Step 2: Verify Node.js and npm
# --------------------------------------------------

Write-Host "[2/6] Checking Node.js and npm..." -ForegroundColor Yellow

$nodeVersion = node --version

if ($LASTEXITCODE -ne 0) {
    throw "Node.js is unavailable."
}

$npmVersion = npm.cmd --version

if ($LASTEXITCODE -ne 0) {
    throw "npm is unavailable."
}

Write-Host "Node.js: $nodeVersion" -ForegroundColor Green
Write-Host "npm: $npmVersion" -ForegroundColor Green

# --------------------------------------------------
# Step 3: Verify frontend dependencies
# --------------------------------------------------

Write-Host "[3/6] Checking frontend dependencies..." -ForegroundColor Yellow

if (-not (Test-Path ".\node_modules\.bin\vite.cmd")) {

    Write-Host "Frontend dependencies are missing." -ForegroundColor Yellow

    if (Test-Path ".\package-lock.json") {

        npm.cmd ci

    } else {

        npm.cmd install

    }

    if ($LASTEXITCODE -ne 0) {
        throw "Frontend dependency installation failed."
    }

} else {

    Write-Host "Frontend dependencies already installed." -ForegroundColor Green

}

if (-not (Test-Path ".\node_modules\.bin\vite.cmd")) {
    throw "Vite is unavailable."
}

Write-Host "Vite is available." -ForegroundColor Green

# --------------------------------------------------
# Step 4: Verify frontend port
# --------------------------------------------------

Write-Host "[4/6] Checking frontend port..." -ForegroundColor Yellow

$listener = Get-NetTCPConnection `
    -LocalPort 5173 `
    -State Listen `
    -ErrorAction SilentlyContinue

if ($listener) {

    Write-Host "Port 5173 is already occupied." -ForegroundColor Yellow
    Write-Host "The frontend may already be running."
    Write-Host "Stop the existing frontend before continuing."

    exit 1

}

Write-Host "Port 5173 is available." -ForegroundColor Green

# --------------------------------------------------
# Step 5: Verify Flask connectivity
# --------------------------------------------------

Write-Host "[5/6] Checking Flask backend..." -ForegroundColor Yellow

$backendAvailable = Test-NetConnection `
    -ComputerName 127.0.0.1 `
    -Port 5000 `
    -InformationLevel Quiet `
    -WarningAction SilentlyContinue

if (-not $backendAvailable) {
    throw "Flask backend is unavailable. Run start_windows.ps1 first."
}

Write-Host "Flask backend is reachable." -ForegroundColor Green

# --------------------------------------------------
# Step 6: Start Vue frontend
# --------------------------------------------------

Write-Host "[6/6] Starting Vue frontend..." -ForegroundColor Yellow

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Frontend Starting" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "Frontend URL: http://localhost:5173"
Write-Host "Backend URL : http://127.0.0.1:5000"
Write-Host "Press Ctrl+C to stop the frontend."
Write-Host ""

npm.cmd run dev -- --host localhost --port 5173 --strictPort

if ($LASTEXITCODE -ne 0) {
    throw "Frontend server exited with an error."
}