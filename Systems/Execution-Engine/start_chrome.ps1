<#
.SYNOPSIS
    Launch permanent Chrome instance for Claude Code browser automation.
.DESCRIPTION
    Starts Chrome with a dedicated permanent profile and remote debugging on port 9222.
    This gives Claude Code a persistent, always-available browser via CDP.

    Run this once at session start (or auto-start on boot):
        ! powershell Systems/Execution-Engine/start_chrome.ps1

    To stop:
        ! powershell Systems/Execution-Engine/stop_chrome.ps1
#>

$ChromePath = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$ProfileDir = "C:\Users\tnduk\Business-OS\.chrome-permanent"
$LogFile = "C:\Users\tnduk\Business-OS\Logs\chrome-permanent.log"
$LogDir = Split-Path $LogFile -Parent

# Ensure Logs directory exists
if (-not (Test-Path $LogDir)) { $null = New-Item -ItemType Directory -Path $LogDir -Force }

# Check if Chrome is already running on port 9222
try {
    $existing = Get-NetTCPConnection -LocalPort 9222 -ErrorAction Stop
    if ($existing) {
        Write-Host "[OK] Chrome already running on port 9222" -ForegroundColor Green
        exit 0
    }
} catch {
    # No connection on 9222 - proceed to launch
}

# Check if any chrome process is already using our profile
$profileRunning = $false
$chromeProcesses = Get-Process -Name chrome -ErrorAction SilentlyContinue
foreach ($p in $chromeProcesses) {
    try {
        $cmdLine = (Get-CimInstance Win32_Process -Filter "ProcessId = $($p.Id)").CommandLine
        if ($cmdLine -like "*$ProfileDir*") {
            $profileRunning = $true
            break
        }
    } catch {
        # Process may have ended
    }
}

if ($profileRunning) {
    Write-Host "[OK] Chrome already using permanent profile" -ForegroundColor Green
    exit 0
}

# Launch Chrome with permanent profile and remote debugging
try {
    $chromeArgs = @(
        "--remote-debugging-port=9222"
        "--user-data-dir=$ProfileDir"
        "--profile-directory=Profile 7"
        "--no-first-run"
        "--no-default-browser-check"
        "--disable-sync"
        "--no-startup-window"
    )

    $process = Start-Process -FilePath $ChromePath `
        -ArgumentList $chromeArgs `
        -WindowStyle Hidden `
        -PassThru `
        -NoNewWindow:$false

    Write-Host "[OK] Chrome started (PID: $($process.Id))" -ForegroundColor Green
    Write-Host "    Profile: $ProfileDir" -ForegroundColor Gray
    Write-Host "    Debug:   http://localhost:9222/json/version" -ForegroundColor Gray

    # Log the startup
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - Chrome started (PID: $($process.Id))" | Out-File -FilePath $LogFile -Append
} catch {
    Write-Host "[FAIL] Could not start Chrome: $_" -ForegroundColor Red
    exit 1
}
