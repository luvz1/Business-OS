<#
.SYNOPSIS
    Stop the permanent Chrome instance for Claude Code.
.DESCRIPTION
    Finds and kills the Chrome process running with the permanent profile.
#>

$ProfileDir = "C:\Users\tnduk\Business-OS\.chrome-permanent"
$LogFile = "C:\Users\tnduk\Business-OS\Logs\chrome-permanent.log"

$chromeProcesses = Get-Process -Name chrome -ErrorAction SilentlyContinue
$found = $false

foreach ($p in $chromeProcesses) {
    $cmdLine = (Get-WmiObject Win32_Process -Filter "ProcessId = $($p.Id)").CommandLine
    if ($cmdLine -like "*$ProfileDir*") {
        Write-Host "[*] Stopping Chrome (PID: $($p.Id))..." -ForegroundColor Yellow
        Stop-Process -Id $p.Id -Force
        $found = $true
    }
}

if (-not $found) {
    Write-Host "[OK] No Chrome instance running with permanent profile" -ForegroundColor Green
}

"$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') - Chrome stopped" | Out-File -FilePath $LogFile -Append
