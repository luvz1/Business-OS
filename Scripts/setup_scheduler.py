#!/usr/bin/env python3
"""Setup Windows Task Scheduler for Business-OS daily automation.

Run this from an elevated (Administrator) PowerShell prompt:
    python Scripts/setup_scheduler.py

This creates 3 scheduled tasks:
  1. Business-OS-Daily (7am)  — Full pipeline: generate + post + monitor
  2. Business-OS-Post (8am)   — Post queue content to all platforms
  3. Business-OS-Monitor (12pm noon) — Run monitoring feedback cycle
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable
PIPELINE_SCRIPT = ROOT / "Scripts" / "run.py"


def create_task(name: str, time: str, args: str, desc: str) -> bool:
    """Create a scheduled task using schtasks."""
    cmd = [
        "schtasks", "/Create",
        "/SC", "DAILY",
        "/TN", f"Business-OS\\{name}",
        "/TR", f'"{PYTHON}" "{PIPELINE_SCRIPT}" {args}',
        "/ST", time,
        "/RL", "HIGHEST",
        "/F",
        "/IT",  # Run whether user is logged on or not
    ]
    print(f"  [+] Creating: {name} ({time}) - {desc}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"      [OK] Task created: {name}")
        return True
    else:
        print(f"      [FAIL] {result.stderr[:200]}")
        return False


def main():
    print(f"\n{'='*60}")
    print(f"  BUSINESS-OS SCHEDULER SETUP")
    print(f"{'='*60}")
    print(f"\n  Python: {PYTHON}")
    print(f"  Script: {PIPELINE_SCRIPT}")
    print(f"\n  NOTE: This script must be run from an elevated")
    print(f"  PowerShell prompt (Run as Administrator).")
    print(f"\n  To run elevated:")
    print(f"    1. Right-click PowerShell -> Run as Administrator")
    print(f"    2. cd {ROOT}")
    print(f"    3. python Scripts/setup_scheduler.py")

    is_admin = False
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        pass

    if not is_admin:
        print(f"\n  [X] NOT RUNNING AS ADMINISTRATOR")
        print(f"  [X] Tasks will NOT be created.")
        print(f"\n  Please run as Administrator and try again.\n")
        sys.exit(1)

    print(f"  [OK] Running with admin privileges\n")

    tasks = [
        ("Daily-Pipeline", "07:00", "--all",
         "Full pipeline: generate content -> post -> monitor -> email"),
        ("Daily-Post", "08:00", "--post",
         "Post queue content to all platforms"),
        ("Daily-Monitor", "12:00", "--feedback",
         "Run monitoring feedback cycle"),
        ("Daily-Email", "10:00", "--email",
         "Send email sequences to leads (welcome, nurture, sales)"),
    ]

    success = 0
    for name, time, args, desc in tasks:
        if create_task(name, time, args, desc):
            success += 1

    print(f"\n{'='*60}")
    print(f"  SETUP COMPLETE: {success}/{len(tasks)} tasks created")
    print(f"{'='*60}")
    print(f"\n  To verify:")
    print(f"    Get-ScheduledTask -TaskPath '\\Business-OS\\' | ft")
    print(f"\n  To run manually:")
    print(f"    python Scripts/run.py --post       (post today's queue)")
    print(f"    python Scripts/run.py --feedback   (run feedback cycle)")
    print(f"    python Scripts/run.py --all        (full day)")
    print()

if __name__ == "__main__":
    main()
