<#
.SYNOPSIS
    Business-OS Launcher — Start all background services.
.DESCRIPTION
    Launches three persistent processes in hidden windows:
      - daemon.py (background automation loop)
      - trigger_server.py (webhook receiver, port 8080)
      - dashboard_server.py (live web dashboard, port 9090)

    Run this at Windows startup via Task Scheduler or manually.
.NOTES
    Run manually:
        ! powershell Systems/Execution-Engine/start_business_os.ps1

    Stop all services:
        ! powershell Systems/Execution-Engine/stop_business_os.ps1
#>

$BusinessOS = "C:\Users\tnduk\Business-OS"
$EngineDir = "$BusinessOS\Systems\Execution-Engine"
$Python = "python"
$LogDir = "$BusinessOS\Logs"

# Ensure log directory
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "  Business-OS Launcher" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan
Write-Host ""

$services = @(
    @{ Name = "Daemon";           Port = $null;   Args = "--daemon";                      File = "daemon.py" }
    @{ Name = "Trigger Server";   Port = 8080;    Args = "--port 8080 --watch-interval 10"; File = "trigger_server.py" }
    @{ Name = "Dashboard Server"; Port = 9090;    Args = "--port 9090";                    File = "dashboard_server.py" }
)

$global:processes = @()
$global:failed = $false

foreach ($svc in $services) {
    $logFile = "$LogDir\$($svc.Name -replace ' ','-').log"

    Write-Host "[*] Starting $($svc.Name)... " -NoNewline -ForegroundColor Green

    try {
        # Check if port is already in use
        if ($svc.Port) {
            $portCheck = netstat -an | Select-String "0.0.0.0:$($svc.Port)"
            if ($portCheck) {
                Write-Host "PORT $($svc.Port) IN USE - " -NoNewline -ForegroundColor Yellow
            }
        }

        # Start process in hidden window, output to log file
        if ($svc.Port) {
            # Check if already running on that port
            try {
                $existing = Invoke-WebRequest -Uri "http://localhost:$($svc.Port)/health" -UseBasicParsing -TimeoutSec 2
                if ($existing.StatusCode -eq 200) {
                    Write-Host "ALREADY RUNNING" -ForegroundColor Yellow
                    continue
                }
            } catch {
                # Not running, starting fresh
            }
        }

        $process = Start-Process -NoNewWindow -FilePath $Python -ArgumentList @(
            "$EngineDir\$($svc.File)",
            $svc.Args
        ) -RedirectStandardOutput $logFile -RedirectStandardError "$logFile.err" -PassThru

        if ($process -and $process.Id) {
            $global:processes += $process
            Write-Host "PID $($process.Id)" -ForegroundColor Cyan
        } else {
            Write-Host "FAILED" -ForegroundColor Red
            $global:failed = $true
        }
    } catch {
        Write-Host "ERROR: $_" -ForegroundColor Red
        $global:failed = $true
    }
}

Write-Host ""
if ($global:failed) {
    Write-Host "[!] Some services failed to start. Check logs in $LogDir" -ForegroundColor Yellow
} else {
    Write-Host "[OK] All services started." -ForegroundColor Green
}

Write-Host ""
Write-Host "Service Summary:" -ForegroundColor Cyan
Write-Host "  Daemon:           python daemon.py --daemon" -ForegroundColor Gray
Write-Host "  Trigger Server:   http://localhost:8080/health" -ForegroundColor Gray
Write-Host "  Dashboard:        http://localhost:9090" -ForegroundColor Gray
Write-Host ""
Write-Host "Logs: $LogDir" -ForegroundColor Gray
Write-Host ""
Write-Host "To stop all:  ! powershell Systems/Execution-Engine/stop_business_os.ps1" -ForegroundColor Yellow
