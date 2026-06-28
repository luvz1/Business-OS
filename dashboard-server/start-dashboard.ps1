# ============================================================================
# Business-OS Dashboard Server — PowerShell Start Script
# ============================================================================
# Usage:
#   .\start-dashboard.ps1              # Start on default port 3456
#   $env:PORT=8080; .\start-dashboard.ps1  # Start on custom port
# ============================================================================

$DIR = Split-Path -Parent $MyInvocation.MyCommand.Path
$PORT = if ($env:PORT) { $env:PORT } else { 3456 }

Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     Starting Business-OS Agentic Dashboard Server           ║" -ForegroundColor Cyan
Write-Host "╠══════════════════════════════════════════════════════════════╣" -ForegroundColor Cyan
Write-Host "║  Port:  $PORT                                              ║" -ForegroundColor Cyan
Write-Host "║  URL:   http://localhost:$PORT                              ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

Set-Location $DIR
$env:PORT = $PORT
node server.js
