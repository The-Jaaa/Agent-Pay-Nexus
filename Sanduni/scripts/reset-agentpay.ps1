$ErrorActionPreference = 'Continue'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) -ErrorAction Stop
Write-Host 'This deletes the demo database (products, orders, audit log) on this PC only.'
if ((Read-Host 'Type y to continue') -cne 'y') {
    Write-Host 'Reset cancelled. Your data is kept.'
    exit 0
}

Write-Host '[1/2] Removing the AgentPay demo database...'
if (-not (Get-Command docker -CommandType Application -ErrorAction SilentlyContinue)) {
    Write-Host 'Docker is unavailable. Install Docker Desktop and try again.'
    exit 1
}
$null = & docker compose down --volumes 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Could not reset AgentPay. Open Docker Desktop and try again.'
    exit 1
}
Write-Host '[2/2] Starting AgentPay...'
& (Join-Path $PSScriptRoot 'start-agentpay.ps1')
exit $LASTEXITCODE
