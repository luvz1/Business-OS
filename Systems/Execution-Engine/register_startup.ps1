<#
.SYNOPSIS
    Register Business-OS startup task — launches daemon, trigger, and dashboard on boot.
.DESCRIPTION
    Creates a Windows Scheduled Task that runs start_business_os.ps1
    at every system startup (as the current user).

    Run as Administrator:
        ! powershell -ExecutionPolicy Bypass -File "Systems/Execution-Engine/register_startup.ps1"
#>

$TaskName = "BusinessOS-Startup"
$ScriptPath = "C:\Users\tnduk\Business-OS\Systems\Execution-Engine\start_business_os.ps1"
$CurrentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name

Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "  Business-OS Startup Registration" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Check admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[!] Not running as Administrator. Registration may fail." -ForegroundColor Yellow
    Write-Host "    Right-click PowerShell and 'Run as Administrator'" -ForegroundColor Yellow
}

# Remove existing task
$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "[*] Removed existing task" -ForegroundColor Yellow
}

# Create startup trigger
$trigger = New-ScheduledTaskTrigger -AtStartup

# Action: run PowerShell with the startup script
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument @"
-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "$ScriptPath"
"@

# Settings: run even if on battery, restart on failure
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Days 7) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

# Principal: run as current user
$principal = New-ScheduledTaskPrincipal -UserId $CurrentUser -LogonType S4U -RunLevel Limited

try {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Trigger $trigger `
        -Action $action `
        -Settings $settings `
        -Principal $principal `
        -Description "Business-OS background services: daemon, trigger server, dashboard server" `
        -Force

    Write-Host ""
    Write-Host "[OK] Startup task '$TaskName' registered for user: $CurrentUser" -ForegroundColor Green
    Write-Host ""
    Write-Host "The following services will start automatically on boot:" -ForegroundColor Cyan
    Write-Host "  - Business-OS Daemon (automation loop)" -ForegroundColor Gray
    Write-Host "  - Trigger Server (http://localhost:8080)" -ForegroundColor Gray
    Write-Host "  - Dashboard Server (http://localhost:9090)" -ForegroundColor Gray
    Write-Host ""
    Write-Host "To start now without rebooting:" -ForegroundColor Yellow
    Write-Host "  ! powershell Systems/Execution-Engine/start_business_os.ps1" -ForegroundColor Gray
    Write-Host ""
    Write-Host "To stop all:" -ForegroundColor Yellow
    Write-Host "  ! powershell Systems/Execution-Engine/stop_business_os.ps1" -ForegroundColor Gray
} catch {
    Write-Host ""
    Write-Host "[FAIL] Could not register task: $_" -ForegroundColor Red
}
