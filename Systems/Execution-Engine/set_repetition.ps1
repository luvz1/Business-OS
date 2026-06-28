<#
.SYNOPSIS
    Sets repetition intervals on Monitor and Distribution tasks.
    Run as Administrator:
        ! powershell -ExecutionPolicy Bypass -File "Systems/Execution-Engine/set_repetition.ps1"
#>

$ErrorActionPreference = "Stop"

Write-Host "Setting repetition intervals..."
Write-Host ""

# Monitor: every 15 min, all day
try {
    $task = Get-ScheduledTask -TaskName "BusinessOS-Monitor"
    $task.Triggers[0].Repetition.Interval = "PT15M"
    $task.Triggers[0].Repetition.Duration = "P1D"
    $task | Set-ScheduledTask
    Write-Host "[OK] Monitor - repeats every 15 minutes"
} catch {
    Write-Host "[FAIL] Monitor: $_"
}

# Distribution: every 2 hours, 12 hour window
try {
    $task = Get-ScheduledTask -TaskName "BusinessOS-Phase4-Distribution"
    $task.Triggers[0].Repetition.Interval = "PT2H"
    $task.Triggers[0].Repetition.Duration = "PT12H"
    $task | Set-ScheduledTask
    Write-Host "[OK] Distribution - repeats every 2 hours"
} catch {
    Write-Host "[FAIL] Distribution: $_"
}

Write-Host ""
Write-Host "Done."
