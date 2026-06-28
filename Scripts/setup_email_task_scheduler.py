#!/usr/bin/env python3
"""
setup_email_task_scheduler.py — Configure Windows Task Scheduler for email queue.

Creates a scheduled task that runs email_queue_worker.py every 15 minutes.

Requirements:
    - Python 3.14+ in PATH (or specify --python-path)
    - Administrator privileges (for Task Scheduler access)

Usage:
    python Scripts/setup_email_task_scheduler.py              # Normal setup
    python Scripts/setup_email_task_scheduler.py --remove     # Remove the task
    python Scripts/setup_email_task_scheduler.py --run-now    # Create and trigger immediately
    python Scripts/setup_email_task_scheduler.py --status     # Check current task status
"""

import sys
import os
import subprocess
import json
import argparse

# Ensure we can import email_lib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email_lib import REPO_ROOT, LEADS_DIR, ensure_dirs

TASK_NAME = "BusinessOS-EmailQueueWorker"
TASK_DESCRIPTION = "Business-OS Email Queue Worker — runs every 15 minutes"


def get_python_path() -> str:
    """Get the Python executable path."""
    try:
        result = subprocess.run(
            ["where", "python"], capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            paths = result.stdout.strip().split("\n")
            # Prefer python3 or the one in AppData
            for p in paths:
                if "python3" in p.lower() or "python.exe" in p.lower():
                    return p.strip()
            return paths[0].strip()
    except Exception:
        pass
    return "python"


def get_powershell_script() -> str:
    """Generate the PowerShell script that wraps the Python worker."""
    python_exe = get_python_path()
    worker_path = REPO_ROOT / "Scripts" / "email_queue_worker.py"

    script = f"""$env:PYTHONIOENCODING = "utf-8"
$LogFile = "{LEADS_DIR / 'worker-last-run.log'}"
$StartTime = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

try {{
    $Output = & "{python_exe}" "{worker_path}" 2>&1
    $Success = $LASTEXITCODE -eq 0
    $Output | Out-File -FilePath $LogFile -Encoding utf8
}} catch {{
    $Success = $false
    $ErrorMsg = $_.Exception.Message
    "$StartTime - FAILED: $ErrorMsg" | Out-File -FilePath $LogFile -Encoding utf8
}}

# Exit with proper code
if (-not $Success) {{ exit 1 }}
"""
    return script


def task_exists() -> bool:
    """Check if the scheduled task already exists."""
    try:
        result = subprocess.run(
            ["schtasks", "/Query", "/TN", TASK_NAME, "/FO", "LIST", "/V"],
            capture_output=True, text=True, timeout=15,
        )
        return result.returncode == 0
    except Exception:
        return False


def create_task() -> bool:
    """Create the scheduled task. Returns True on success."""
    ensure_dirs()
    python_exe = get_python_path()
    worker_path = REPO_ROOT / "Scripts" / "email_queue_worker.py"
    cwd = str(REPO_ROOT)

    # We'll create the task using schtasks with XML
    xml_path = REPO_ROOT / "Scripts" / "temp-task.xml"

    task_xml = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>{os.popen('powershell -command "Get-Date -Format yyyy-MM-ddT00:00:00"').read().strip()}</Date>
    <Author>Business-OS</Author>
    <Description>{TASK_DESCRIPTION}</Description>
  </RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <Repetition>
        <Interval>PT15M</Interval>
        <StopAtDurationEnd>false</StopAtDurationEnd>
      </Repetition>
      <StartBoundary>2026-06-21T08:00:00</StartBoundary>
      <Enabled>true</Enabled>
    </CalendarTrigger>
  </Triggers>
  <Principals>
    <Principal id="Author">
      <RunLevel>HighestAvailable</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <Enabled>true</Enabled>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <ExecutionTimeLimit>PT5M</ExecutionTimeLimit>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RestartOnFailure>
      <Interval>PT5M</Interval>
      <Count>3</Count>
    </RestartOnFailure>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>powershell.exe</Command>
      <Arguments>-NoProfile -ExecutionPolicy Bypass -Command "{python_exe} '{worker_path}'"</Arguments>
      <WorkingDirectory>{cwd}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""

    if xml_path.exists():
        xml_path.unlink()

    # Write as UTF-16 LE with BOM (required by schtasks)
    with open(xml_path, "w", encoding="utf-16-le") as f:
        # UTF-16 LE BOM
        f.write("﻿")
        f.write(task_xml)

    try:
        result = subprocess.run(
            ["schtasks", "/Create", "/TN", TASK_NAME, "/XML", str(xml_path), "/F"],
            capture_output=True, text=True, timeout=15,
        )
        xml_path.unlink(missing_ok=True)

        if result.returncode == 0:
            print(f"✓ Task '{TASK_NAME}' created successfully.")
            print(f"  Runs: every 15 minutes")
            print(f"  Command: {python_exe} {worker_path}")
            return True
        else:
            print(f"✗ Failed to create task:")
            print(f"  {result.stderr}")
            return False
    except Exception as e:
        xml_path.unlink(missing_ok=True)
        print(f"✗ Error creating task: {e}")
        return False


def remove_task() -> bool:
    """Remove the scheduled task."""
    if not task_exists():
        print(f"Task '{TASK_NAME}' does not exist.")
        return True

    try:
        result = subprocess.run(
            ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"],
            capture_output=True, text=True, timeout=15,
        )
        if result.returncode == 0:
            print(f"✓ Task '{TASK_NAME}' removed.")
            return True
        else:
            print(f"✗ Failed to remove task: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error removing task: {e}")
        return False


def run_task_now() -> bool:
    """Trigger the task immediately."""
    if not task_exists():
        print(f"Task '{TASK_NAME}' does not exist. Create it first.")
        return False

    try:
        result = subprocess.run(
            ["schtasks", "/Run", "/TN", TASK_NAME],
            capture_output=True, text=True, timeout=15,
        )
        if result.returncode == 0:
            print(f"✓ Task '{TASK_NAME}' triggered. It is running now.")
            return True
        else:
            print(f"✗ Failed to trigger task: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error triggering task: {e}")
        return False


def show_status():
    """Show the current status of the scheduled task."""
    if not task_exists():
        print(f"Task '{TASK_NAME}' does not exist.")
        return

    try:
        result = subprocess.run(
            ["schtasks", "/Query", "/TN", TASK_NAME, "/FO", "LIST", "/V"],
            capture_output=True, text=True, timeout=15,
        )
        if result.returncode == 0:
            lines = result.stdout.strip().split("\n")
            info = {}
            for line in lines:
                if ":" in line:
                    key, _, val = line.partition(":")
                    info[key.strip()] = val.strip()

            print(f"Task: {info.get('TaskName', TASK_NAME)}")
            print(f"Status: {info.get('Status', 'Unknown')}")
            print(f"Schedule: {info.get('Schedule Type', 'Unknown')}")
            print(f"Last Run: {info.get('Last Run Time', 'Never')}")
            print(f"Last Result: {info.get('Last Result', 'N/A')}")
            print(f"Next Run: {info.get('Next Run Time', 'N/A')}")
        else:
            print(f"Error querying task: {result.stderr}")
    except Exception as e:
        print(f"Error: {e}")

    # Check the last run log
    log_path = LEADS_DIR / "worker-last-run.log"
    if log_path.exists():
        print(f"\nLast worker output ({log_path}):")
        print(log_path.read_text().strip()[:500])


def main():
    parser = argparse.ArgumentParser(description="Setup Windows Task Scheduler for email queue")
    parser.add_argument("--remove", action="store_true", help="Remove the scheduled task")
    parser.add_argument("--run-now", action="store_true", help="Create/update task and trigger immediately")
    parser.add_argument("--status", action="store_true", help="Show current task status")
    parser.add_argument("--python-path", help="Path to Python executable")

    args = parser.parse_args()

    if args.python_path:
        global get_python_path
        original = get_python_path
        get_python_path = lambda: args.python_path

    if args.status:
        show_status()
    elif args.remove:
        remove_task()
    else:
        print(f"=== Email Queue Task Scheduler Setup ===\n")
        print(f"Task Name: {TASK_NAME}")
        print(f"Working Dir: {REPO_ROOT}")
        print(f"Python: {get_python_path()}")

        existing = task_exists()
        if existing:
            print(f"\nTask already exists. Updating...")

        if create_task():
            if args.run_now:
                print(f"\nTriggering immediate run...")
                run_task_now()
        else:
            print(f"\n⚠  Setup did not complete successfully.")
            print(f"  Try running as Administrator.")
            print(f"  Or create the task manually:")
            print(f"    1. Open Task Scheduler")
            print(f"    2. Create Basic Task → '{TASK_NAME}'")
            print(f"    3. Trigger: Daily, repeat every 15 minutes")
            print(f"    4. Action: Start a program → {get_python_path()}")
            print(f"    5. Arguments: \"{REPO_ROOT / 'Scripts' / 'email_queue_worker.py'}\"")
            print(f"    6. Start in: {REPO_ROOT}")
            sys.exit(1)


if __name__ == "__main__":
    main()
