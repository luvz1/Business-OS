<#
.SYNOPSIS
    Business-OS Automation — Windows Task Scheduler Setup
.DESCRIPTION
    Registers scheduled tasks for the daily automation cycle:
      - 5:00 AM Phase 1 (Research)
      - 6:00 AM Phase 2 (Strategy)
      - 7:00 AM Phase 3 (Content)
      - 9:00 AM-9:00 PM Phase 4 (Distribution, hourly)
      - 5:00 PM Phase 6 (Customer Success)
      - 9:00 PM Phase 9 (Reporting)
      - Every 15 min: Monitor / health check
      - 4:00 AM Daily KPI aggregation
      - 5:00 AM Full orchestration cycle
.NOTES
    Run this in PowerShell as Administrator:
        ! powershell -ExecutionPolicy Bypass -File "Systems/Execution-Engine/scheduler_setup.ps1"
#>

$ErrorActionPreference = "Stop"
$BusinessOS = "C:\Users\tnduk\Business-OS"
$PythonExe = "python"
$TaskPrefix = "BusinessOS"

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Business-OS Task Scheduler Setup" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan

# Check admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "[!] Not running as Administrator. Task registration may fail." -ForegroundColor Yellow
    Write-Host "    Right-click PowerShell and 'Run as Administrator'" -ForegroundColor Yellow
    Write-Host "    Continuing anyway (non-interactive mode)..."
}

$tasks = @(
    @{
        Name = "$TaskPrefix-Phase1-Research"
        Description = "Phase 1: Deep Research - trend spotting, competitor intel, social audit"
        Trigger = @{Daily = "05:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --phase 1"
    }
    @{
        Name = "$TaskPrefix-Phase2-Strategy"
        Description = "Phase 2: Strategy - content angle, platform priority, CTA planning"
        Trigger = @{Daily = "06:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --phase 2"
    }
    @{
        Name = "$TaskPrefix-Phase3-Content"
        Description = "Phase 3: Content Creation - generate day content for all platforms"
        Trigger = @{Daily = "07:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --phase 3"
    }
    @{
        Name = "$TaskPrefix-Phase4-Distribution"
        Description = "Phase 4: Distribution - auto-post content to social platforms"
        Trigger = @{Daily = "10:00"; Repetition = "PT2H"; Duration = "PT12H"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\phases\phase4_distribution.py`" --max 5"
    }
    @{
        Name = "$TaskPrefix-Phase6-Success"
        Description = "Phase 6: Customer Success - support, onboarding, loyalty"
        Trigger = @{Daily = "17:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --phase 6"
    }
    @{
        Name = "$TaskPrefix-Phase9-Reporting"
        Description = "Phase 9: End of Day Reporting - daily report, dashboard update"
        Trigger = @{Daily = "21:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --phase 9"
    }
    @{
        Name = "$TaskPrefix-Monitor"
        Description = "Health Monitor - check MCP servers, update dashboard every 15 min"
        Trigger = @{Daily = "06:00"; Repetition = "PT15M"; Duration = "P1D"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\monitor.py`""
    }
    @{
        Name = "$TaskPrefix-DailyKPI"
        Description = "Daily KPI Aggregation - collect metrics, update analytics"
        Trigger = @{Daily = "04:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\monitor.py`" --daily-kpi"
    }
    @{
        Name = "$TaskPrefix-FullCycle"
        Description = "Full Daily Cycle - run all 9 phases sequentially (catch-all)"
        Trigger = @{Daily = "05:00"}
        Action = "python `"$BusinessOS\Systems\Execution-Engine\orchestrator.py`" --force"
    }
)

Write-Host "`nRegistering $($tasks.Count) tasks...`n" -ForegroundColor Cyan

foreach ($task in $tasks) {
    $taskName = $task.Name
    $description = $task.Description
    $action = $task.Action
    $triggerConfig = $task.Trigger

    Write-Host "[*] $taskName" -ForegroundColor Green
    Write-Host "    $description"

    # Remove existing if present
    if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
        Write-Host "    [Removed existing task]" -ForegroundColor Yellow
    }

    # Build trigger
    $trigger = New-ScheduledTaskTrigger -Daily -At $triggerConfig["Daily"]

    # Apply repetition interval if configured
    if ($triggerConfig.ContainsKey("Repetition")) {
        $duration = if ($triggerConfig.ContainsKey("Duration")) { $triggerConfig["Duration"] } else { "23:00:00" }
        try {
            $trigger.RepetitionInterval = [System.Xml.XmlConvert]::ToTimeSpan($triggerConfig["Repetition"])
            $trigger.RepetitionDuration = [System.Xml.XmlConvert]::ToTimeSpan($duration)
        } catch {
            Write-Host "    [Warning] Could not parse repetition: $($triggerConfig['Repetition'])" -ForegroundColor Yellow
        }
    }

    # Build action
    $actionObj = New-ScheduledTaskAction -Execute "cmd.exe" -Argument "/c $action"

    # Settings
    $settings = New-ScheduledTaskSettingsSet `
        -StartWhenAvailable `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -ExecutionTimeLimit (New-TimeSpan -Hours 2) `
        -RestartCount 3 `
        -RestartInterval (New-TimeSpan -Minutes 5)

    # Principal (run as current user)
    $currentUser = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
    $principal = New-ScheduledTaskPrincipal -UserId $currentUser -LogonType S4U -RunLevel Limited

    try {
        Register-ScheduledTask `
            -TaskName $taskName `
            -Trigger $trigger `
            -Action $actionObj `
            -Settings $settings `
            -Principal $principal `
            -Description $description `
            -Force

        Write-Host "    [OK] Registered" -ForegroundColor Green
    } catch {
        Write-Host "    [FAIL] Failed: $_" -ForegroundColor Red
    }
    Write-Host ""
}

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  ALL TASKS REGISTERED" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "`nTask list (run in Terminal):" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTask -TaskName 'BusinessOS-*' | ft TaskName,State,NextRunTime" -ForegroundColor Gray
Write-Host "`nTo run a task immediately:" -ForegroundColor Yellow
Write-Host "  Start-ScheduledTask -TaskName 'BusinessOS-FullCycle'" -ForegroundColor Gray
Write-Host "`nTo disable all:" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTask -TaskName 'BusinessOS-*' | Disable-ScheduledTask" -ForegroundColor Gray
Write-Host ""