<#
.SYNOPSIS
    Business-OS Stopper — Stop all background services.
.DESCRIPTION
    Stops daemon, trigger server, and dashboard server.
    Also cleans up PID files.
#>

$BusinessOS = "C:\Users\tnduk\Business-OS"
$EngineDir = "$BusinessOS\Systems\Execution-Engine"

Write-Host "=======================================" -ForegroundColor Cyan
Write-Host "  Business-OS Stopper" -ForegroundColor Cyan
Write-Host "=======================================" -ForegroundColor Cyan

# Stop processes by port
$portProcesses = @(8080, 9090)
foreach ($port in $portProcesses) {
    $conn = netstat -ano | Select-String "0.0.0.0:$port"
    if ($conn) {
        foreach ($line in $conn) {
            $parts = $line -split '\s+'
            $procId = $parts[-1]
            if ($procId -and $procId -match '^\d+$') {
                try {
                    Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
                    Write-Host "[*] Killed process on port $port (PID $procId)" -ForegroundColor Yellow
                } catch {
                    Write-Host "[!] Could not kill PID $procId on port $port" -ForegroundColor Red
                }
            }
        }
    } else {
        Write-Host "[.] No process on port $port" -ForegroundColor Gray
    }
}

# Stop daemon via PID file
$pidFile = "$EngineDir\.daemon.pid"
if (Test-Path $pidFile) {
    $procId = Get-Content $pidFile -Raw | ForEach-Object { $_.Trim() }
    if ($procId -match '^\d+$') {
        try {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
            Write-Host "[*] Killed daemon (PID $procId)" -ForegroundColor Yellow
        } catch {
            Write-Host "[!] Could not kill daemon PID $procId" -ForegroundColor Red
        }
    }
    Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
}

# Also kill any remaining python processes running our scripts
$scripts = @("daemon.py", "trigger_server.py", "dashboard_server.py")
foreach ($script in $scripts) {
    $scriptPath = "$EngineDir\$script"
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {
        $_.CommandLine -match [regex]::Escape($scriptPath)
    } | ForEach-Object {
        try {
            Stop-Process -Id $_.Id -Force
            Write-Host "[*] Killed $script (PID $($_.Id))" -ForegroundColor Yellow
        } catch {
            Write-Host "[!] Could not kill $script (PID $($_.Id))" -ForegroundColor Red
        }
    }
}

Write-Host ""
Write-Host "[OK] All services stopped." -ForegroundColor Green
