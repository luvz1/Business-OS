#!/usr/bin/env python3
"""Orchestrator — Market-First Growth System.

Runs the full closed-loop pipeline:
    Research -> Offer -> Content -> Analytics -> Optimize

Usage:
    python Scripts/run.py                    # Full pipeline
    python Scripts/run.py --day 4            # Generate day N content
    python Scripts/run.py --publish-check    # Check what's ready to publish
    python Scripts/run.py --loop             # Full research->optimize cycle
"""

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "Scripts"
ANALYTICS_DIR = ROOT / "Analytics"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"


def run_script(name, args=None):
    """Run a Python script and return success/failure."""
    cmd = [sys.executable, str(SCRIPTS / name)]
    if args:
        cmd.extend(args)
    print(f"\n  >>> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def get_next_day():
    """Determine next day number from queue manifests."""
    existing = sorted(QUEUE_DIR.glob("DAY-*"))
    return len(existing) + 1


def check_publish_readiness():
    """Check what's ready to publish and identify blockers."""
    today = datetime.now().strftime("%Y-%m-%d")

    # Count queue items
    queued = 0
    days = 0
    for d in sorted(QUEUE_DIR.glob("DAY-*")):
        mf = d / "manifest.json"
        if mf.exists():
            import json
            data = json.loads(mf.read_text(encoding="utf-8"))
            queued += data.get("total_items", 0)
            days += 1

    # Check offer docs
    offer_files = list((ROOT / "Offer").glob("*.md"))
    research_dirs = list((ROOT / "Businesses" / "Digital-Products-Business" / "Research").iterdir()) if (ROOT / "Businesses" / "Digital-Products-Business" / "Research").exists() else []

    # Check analytics
    perf_csv = ANALYTICS_DIR / "content-performance.csv"

    print(f"\n{'='*60}")
    print(f"  PUBLISH READINESS CHECK — {today}")
    print(f"{'='*60}")
    print(f"\n  Queue: {queued} items across {days} days")
    print(f"  Offer docs: {len(offer_files)} files")
    print(f"  Research categories: {len(research_dirs)}")
    print(f"  Analytics CSV: {'EXISTS' if perf_csv.exists() else 'MISSING'}")
    print()

    blockers = []

    if queued == 0:
        blockers.append("No content in Queue. Run `python Scripts/engine.py --day 1` first.")

    if len(offer_files) < 2:
        blockers.append("Offer docs incomplete. Run `python Scripts/offer.py`.")

    if not perf_csv.exists():
        print("  [INFO] Analytics CSV will auto-create on first log entry.")
        print("         Not a blocker, but log after publishing.")

    if blockers:
        print("  BLOCKERS:")
        for b in blockers:
            print(f"    - {b}")
        return False
    else:
        print("  STATUS: Ready to publish.")
        print("  To publish: manually post content from Queue/ to your platforms.")
        print("  After publishing: python Scripts/analytics.py --log")
        return True


def main():
    parser = argparse.ArgumentParser(description="Business-OS Orchestrator")
    parser.add_argument("--day", type=int, default=None, help="Generate specific day")
    parser.add_argument("--publish-check", action="store_true", help="Check publish readiness")
    parser.add_argument("--loop", action="store_true", help="Full research->optimize cycle")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  BUSINESS-OS ORCHESTRATOR")
    print(f"  Market-First Growth System")
    print(f"{'='*60}")

    if args.publish_check:
        check_publish_readiness()
        return

    if args.loop:
        # Full closed loop
        print("\n[PHASE 1] Market Research...")
        run_script("research.py")

        print("\n[PHASE 2] Offer & Messaging...")
        run_script("offer.py")

        print("\n[PHASE 3] Content Generation...")
        next_day = args.day or get_next_day()
        run_script("engine.py", ["--day", str(next_day)])

        print("\n[PHASE 4] Analytics...")
        run_script("analytics.py", ["--report"])

        print("\n[PHASE 5] Optimization...")
        run_script("optimize.py")

        print(f"\n{'='*60}")
        print(f"  FULL LOOP COMPLETE")
        print(f"  Next: python Scripts/run.py --loop")
        print(f"{'='*60}")
        return

    # Default: generate next content day
    next_day = args.day or get_next_day()
    print(f"\n  Generating Day {next_day}...")
    success = run_script("engine.py", ["--day", str(next_day)])

    if success:
        print(f"\n  Day {next_day} generated. Content in Queue/DAY-{next_day:02d}/")
        print(f"  Next steps:")
        print(f"    1. python Scripts/run.py --loop   (full pipeline)")
        print(f"    2. python Scripts/run.py --publish-check   (publish readiness)")
        print(f"    3. Publish content from Queue/")
    else:
        print(f"\n  ERROR: Day {next_day} generation failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
