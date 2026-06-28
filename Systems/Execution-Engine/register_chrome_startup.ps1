<#
.SYNOPSIS
    Register permanent Chrome as a Windows scheduled task (auto-start on boot).
.DESCRIPTION
    Creates a Windows Scheduled Task that starts the permanent Chrome instance
    at every system startup (as the current user) so Claude Code always has
    a browser available on port 9222.

    Run as Administrator:
        ! powershell -ExecutionPolicy Bypass -File "Systems/Execution-Engine/register_chrome_startup.ps1"
#>

$TaskName = "BusinessOS-Chrome"
$ScriptPath = "C:\Users\tnduk\Business-OS\Systems\Execution-Engine\start_chrome.ps1"
$CurrentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name

Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "  Business-OS Chrome Startup Registration" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

# Remove existing task
$existing = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($existing) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    Write-Host "[*] Removed existing task" -ForegroundColor Yellow
}

# Create startup trigger (delayed 30s to ensure system is ready)
$trigger = New-ScheduledTaskTrigger -AtStartup
$trigger.Delay = "PT30S"

# Action: run PowerShell with the startup script
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument @"
-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "$ScriptPath"
"@

# Settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -ExecutionTimeLimit (New-TimeSpan -Days 7) `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

# Principal
$principal = New-ScheduledTaskPrincipal -UserId $CurrentUser -LogonType S4U -RunLevel Limited

try {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Trigger $trigger `
        -Action $action `
        -Settings $settings `
        -Principal $principal `
        -Description "Permanent Chrome instance for Claude Code browser automation (CDP port 9222)" `
        -Force

    Write-Host ""
    Write-Host "[OK] Startup task '$TaskName' registered for user: $CurrentUser" -ForegroundColor Green
    Write-Host ""
    Write-Host "Chrome will start automatically 30 seconds after boot with:" -ForegroundColor Cyan
    Write-Host "  - Profile: .chrome-permanent/" -ForegroundColor Gray
    Write-Host "  - Remote debugging: port 9222" -ForegroundColor Gray
    Write-Host ""
    Write-Host "To start now without rebooting:" -ForegroundColor Yellow
    Write-Host "  ! powershell Systems/Execution-Engine/start_chrome.ps1" -ForegroundColor Gray
    Write-Host ""
} catch {
    Write-Host ""
    Write-Host "[FAIL] Could not register task: $_" -ForegroundColor Red
}
