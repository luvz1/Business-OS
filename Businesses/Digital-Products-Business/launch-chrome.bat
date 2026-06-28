@echo off
REM Launch Chrome with Business-OS permanent profile + remote debugging
REM This uses a non-default user data directory so remote debugging works
"C:\Program Files\Google\Chrome\Application\chrome.exe" --user-data-dir="C:\Users\tnduk\Business-OS\.chrome-business-profile" --remote-debugging-port=9222 --remote-allow-origins=* --no-first-run --hide-crash-restore-bubble
