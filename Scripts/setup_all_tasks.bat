@echo off
REM ========================================
REM Business-OS Task Scheduler Setup
REM Run this script AS ADMINISTRATOR
REM ========================================
echo Setting up Business-OS Scheduled Tasks...
echo.

REM 1. Email Queue Worker (runs every 15 minutes)
echo [1/3] Creating BusinessOS-EmailQueueWorker...
schtasks /Create /SC MINUTE /MO 15 /TN "BusinessOS-EmailQueueWorker" /TR "C:\Python314\python.exe C:\Users\tnduk\Business-OS\Scripts\email_queue_worker.py" /ST 08:00 /SD 06/21/2026 /IT /RL HIGHEST /F

REM 2. Sync Subscribers from Netlify (daily at 02:00)
echo [2/3] Creating business-os-sync-subscribers...
schtasks /Create /SC DAILY /TN "business-os-sync-subscribers" /TR "C:\Python314\python.exe C:\Users\tnduk\Business-OS\Scripts\sync_from_netlify.py --leads-only" /ST 02:00 /SD 06/21/2026 /IT /RL HIGHEST /F

REM 3. Sync Events from Netlify (daily at 02:05)
echo [3/3] Creating business-os-sync-events...
schtasks /Create /SC DAILY /TN "business-os-sync-events" /TR "C:\Python314\python.exe C:\Users\tnduk\Business-OS\Scripts\sync_from_netlify.py --events-only" /ST 02:05 /SD 06/21/2026 /IT /RL HIGHEST /F

echo.
echo Done! Verifying...
schtasks /Query /TN "BusinessOS-EmailQueueWorker" /FO LIST /V | findstr "TaskName Status Next"
schtasks /Query /TN "business-os-sync-subscribers" /FO LIST /V | findstr "TaskName Status Next"
schtasks /Query /TN "business-os-sync-events" /FO LIST /V | findstr "TaskName Status Next"
pause
