$ErrorActionPreference = 'Continue'
Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot) -ErrorAction Stop
Write-Host '[1/1] Stopping AgentPay...'
if (-not (Get-Command docker -CommandType Application -ErrorAction SilentlyContinue)) {
    Write-Host 'Docker is unavailable. Install Docker Desktop and try again.'
    exit 1
}
$null = & docker compose down 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Could not stop AgentPay. Open Docker Desktop and double-click stop-agentpay.bat again.'
    exit 1
}
Write-Host 'AgentPay stopped. Your data is kept.'
exit 0
