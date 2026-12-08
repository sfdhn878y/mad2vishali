$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Network Startup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# --------------------------------------------------
# Step 1: Check administrator permission
# --------------------------------------------------

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()

$principal = New-Object Security.Principal.WindowsPrincipal($identity)

$isAdmin = $principal.IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator
)

if (-not $isAdmin) {
    Write-Host "Please run this script as Administrator." -ForegroundColor Red
    exit 1
}

# --------------------------------------------------
# Step 2: Detect WSL gateway
# --------------------------------------------------

Write-Host "[1/6] Detecting WSL network..." -ForegroundColor Yellow

$route = wsl.exe -d Ubuntu-24.04 -- ip -4 route show default

if ($LASTEXITCODE -ne 0) {
    throw "Unable to start or communicate with Ubuntu."
}

$route = $route -join " "

if ($route -notmatch "default via (\d+\.\d+\.\d+\.\d+)") {
    throw "Unable to detect the WSL gateway."
}

$gateway = $Matches[1]

Write-Host "WSL Gateway: $gateway" -ForegroundColor Green

# --------------------------------------------------
# Step 3: Detect current Windows WSL adapter
# --------------------------------------------------

Write-Host "[2/6] Detecting Windows WSL adapter..." -ForegroundColor Yellow

$network = Get-NetIPAddress `
    -AddressFamily IPv4 `
    -IPAddress $gateway |
    Select-Object -First 1

if (-not $network) {
    throw "Windows WSL network adapter was not found."
}

$adapter = Get-NetAdapter `
    -InterfaceIndex $network.InterfaceIndex

$adapterName = $adapter.Name

if ($adapterName -notlike "*WSL*") {
    throw "Detected adapter is not a WSL adapter."
}

$subnet = "$gateway/$($network.PrefixLength)"

Write-Host "Adapter: $adapterName" -ForegroundColor Green
Write-Host "Network prefix: $subnet" -ForegroundColor Green

# --------------------------------------------------
# Step 4: Configure IP Helper and port forwarding
# --------------------------------------------------

Write-Host "[3/6] Checking port forwarding..." -ForegroundColor Yellow

$service = Get-Service iphlpsvc

if ($service.Status -ne "Running") {
    Start-Service iphlpsvc
}

$proxyRules = netsh interface portproxy show v4tov4

$expectedRule = "^\s*$([regex]::Escape($gateway))\s+5000\s+127\.0\.0\.1\s+5000\s*$"

$ruleExists = $proxyRules | Where-Object {
    $_ -match $expectedRule
}

if (-not $ruleExists) {

    $conflictingRule = $proxyRules | Where-Object {
        $_ -match "^\s*$([regex]::Escape($gateway))\s+5000\s+"
    }

    if ($conflictingRule) {
        throw "A conflicting port forwarding rule exists. Review it manually."
    }

    netsh interface portproxy add v4tov4 `
        listenaddress=$gateway `
        listenport=5000 `
        connectaddress=127.0.0.1 `
        connectport=5000

    if ($LASTEXITCODE -ne 0) {
        throw "Unable to configure port forwarding."
    }
}

$listener = Get-NetTCPConnection `
    -LocalAddress $gateway `
    -LocalPort 5000 `
    -State Listen `
    -ErrorAction SilentlyContinue

if (-not $listener) {

    Write-Host "Restoring port forwarding listener..."

    Restart-Service iphlpsvc

    Start-Sleep -Seconds 5
}

Write-Host "Port forwarding configured." -ForegroundColor Green

# --------------------------------------------------
# Step 5: Update scoped firewall rule
# --------------------------------------------------

Write-Host "[4/6] Updating WSL firewall rule..." -ForegroundColor Yellow

$ruleName = "GradeX WSL Flask Access"

$existingRule = Get-NetFirewallRule `
    -DisplayName $ruleName `
    -ErrorAction SilentlyContinue

if ($existingRule) {

    Set-NetFirewallRule `
        -DisplayName $ruleName `
        -Enabled True `
        -Direction Inbound `
        -Action Allow `
        -Protocol TCP `
        -LocalAddress $gateway `
        -LocalPort 5000 `
        -RemoteAddress $subnet `
        -InterfaceAlias $adapterName `
        -Profile Any

}
else {

    New-NetFirewallRule `
        -DisplayName $ruleName `
        -Direction Inbound `
        -Action Allow `
        -Protocol TCP `
        -LocalAddress $gateway `
        -LocalPort 5000 `
        -RemoteAddress $subnet `
        -InterfaceAlias $adapterName `
        -Profile Any | Out-Null
}

Write-Host "Firewall rule updated." -ForegroundColor Green

# --------------------------------------------------
# Step 6: Verify port forwarding listener
# --------------------------------------------------

Write-Host "[5/6] Verifying network listener..." -ForegroundColor Yellow

$listener = Get-NetTCPConnection `
    -LocalAddress $gateway `
    -LocalPort 5000 `
    -State Listen `
    -ErrorAction SilentlyContinue

if (-not $listener) {
    throw "Port forwarding listener is not running."
}

Write-Host "Port forwarding listener is active." -ForegroundColor Green

# --------------------------------------------------
# Step 7: Display internal API URL
# --------------------------------------------------

Write-Host "[6/6] Network configuration completed." -ForegroundColor Green

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " GradeX Network Ready" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

Write-Host "Windows Gateway : $gateway"
Write-Host "WSL Adapter     : $adapterName"
Write-Host "Internal API    : http://${gateway}:5000"

Write-Host ""
Write-Host "Next: Start the Flask backend."