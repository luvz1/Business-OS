"""Heavy AI Processing (Phase 11 — 00:00-04:00 Window).

Performs all heavyweight AI processing activities during the overnight
window when no publishing or user-facing content is active.

Activities:
  1. Research trend analysis
  2. Competitor intelligence sweep
  3. SEO discovery / keyword discovery
  4. Product generation / large PDF creation
  5. Knowledge Graph rebuilding
  6. Embedding generation
  7. Vector database optimization
  8. Backups
  9. System optimization
  10. Renderer queue processing
  11. Log rotation and cleanup

Usage:
    python heavy_ai_processing.py
    python heavy_ai_processing.py --dry-run   # Show what would run
    python heavy_ai_processing.py --activities-only  # List activities only
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# ── Paths ──────────────────────────────────────────────────────────────────
ORCHESTRATOR_DIR = Path(__file__).resolve().parent
BUSINESS_DIR = ORCHESTRATOR_DIR.parent

OUTPUT_DIR = ORCHESTRATOR_DIR / "heavy_ai_output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ── Activity Definitions ───────────────────────────────────────────────────

class HeavyAIProcessor:
    """Orchestrates all 11 heavy AI processing activities."""

    # All 11 activities with their script paths and descriptions
    ACTIVITIES = [
        {
            "id": 1,
            "name": "Research Trend Analysis",
            "description": "Deep trend analysis across all tracked markets",
            "script": BUSINESS_DIR / "Research" / "daily_research_scheduler.py",
            "args": ["--deep"],  # Deep analysis mode (not --quick)
            "timeout": 600,
            "critical": True,
        },
        {
            "id": 2,
            "name": "Competitor Intelligence Sweep",
            "description": "Sweep competitor content, pricing, and positioning",
            "script": BUSINESS_DIR / "Research" / "daily_research_scheduler.py",
            "args": ["--deep", "--competitors"],
            "timeout": 600,
            "critical": True,
        },
        {
            "id": 3,
            "name": "SEO & Keyword Discovery",
            "description": "Discover new keywords, search trends, and SEO opportunities",
            "script": BUSINESS_DIR / "Research" / "daily_research_scheduler.py",
            "args": ["--deep", "--keywords"],
            "timeout": 300,
            "critical": False,
        },
        {
            "id": 4,
            "name": "Product Generation",
            "description": "Generate new product drafts and large PDF assets",
            "script": BUSINESS_DIR / "Products" / "Factory" / "product_factory.py",
            "args": ["--heavy-ai"],
            "timeout": 600,
            "critical": True,
        },
        {
            "id": 5,
            "name": "Knowledge Graph Rebuild",
            "description": "Rebuild the company Knowledge Graph from recent data",
            "script": BUSINESS_DIR / "Knowledge-Base" / "knowledge_graph.py",
            "args": ["--rebuild"],
            "timeout": 600,
            "critical": True,
        },
        {
            "id": 6,
            "name": "Embedding Generation",
            "description": "Generate/refresh embeddings for vector search",
            "script": BUSINESS_DIR / "Continuous-Learning" / "learning_loop.py",
            "args": ["--embeddings"],
            "timeout": 600,
            "critical": False,
        },
        {
            "id": 7,
            "name": "Vector DB Optimization",
            "description": "Optimize vector database indices and prune stale entries",
            "script": BUSINESS_DIR / "Operations" / "operations_dispatch.py",
            "args": ["--optimize-vectors"],
            "timeout": 300,
            "critical": False,
        },
        {
            "id": 8,
            "name": "Backup Creation",
            "description": "Create backups of critical business state and data",
            "script": BUSINESS_DIR / "Operations" / "operations_dispatch.py",
            "args": ["--backup"],
            "timeout": 600,
            "critical": True,
        },
        {
            "id": 9,
            "name": "System Optimization",
            "description": "Clean temp files, optimize caches, check disk usage",
            "script": BUSINESS_DIR / "Operations" / "operations_dispatch.py",
            "args": ["--optimize"],
            "timeout": 300,
            "critical": False,
        },
        {
            "id": 10,
            "name": "Renderer Queue Processing",
            "description": "Process any pending video/image render jobs",
            "script": BUSINESS_DIR / "Production" / "Content-Factory" / "scripts" / "daily_publish.py",
            "args": ["--render-queue"],
            "timeout": 600,
            "critical": False,
        },
        {
            "id": 11,
            "name": "Log Rotation & Cleanup",
            "description": "Rotate logs, archive old reports, prune stale data",
            "script": BUSINESS_DIR / "Operations" / "operations_dispatch.py",
            "args": ["--cleanup"],
            "timeout": 300,
            "critical": False,
        },
    ]

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self.results: list[dict] = []
        self.start_time = datetime.now(timezone.utc)

    def run_all(self) -> dict:
        """Execute all 11 heavy AI processing activities sequentially.

        Returns:
            Dict with overall status and per-activity results.
        """
        print(f"\n{'='*60}")
        print(f"  HEAVY AI PROCESSING WINDOW (00:00-04:00)")
        print(f"  Starting all {len(self.ACTIVITIES)} activities...")
        print(f"  Time: {self.start_time.isoformat()}")
        if self.dry_run:
            print(f"  MODE: DRY RUN (no scripts executed)")
        print(f"{'='*60}\n")

        successes = 0
        failures = 0
        skipped = 0
        total_elapsed = 0.0

        for activity in self.ACTIVITIES:
            aid = activity["id"]
            name = activity["name"]
            script = activity["script"]
            args = activity["args"]
            timeout = activity["timeout"]
            critical = activity["critical"]

            print(f"\n  [{aid:02d}/{len(self.ACTIVITIES)}] {name}")
            print(f"       {activity['description']}")
            print(f"       Script: {script.name} {' '.join(args[:2])}...")

            if not script.exists():
                print(f"       [SKIP] Script not found: {script}")
                self.results.append({
                    "activity_id": aid,
                    "name": name,
                    "status": "skipped",
                    "reason": f"Script not found: {script}",
                })
                skipped += 1
                continue

            if self.dry_run:
                print(f"       [DRY-RUN] Would execute: {script} {' '.join(args)}")
                self.results.append({
                    "activity_id": aid,
                    "name": name,
                    "status": "dry-run",
                })
                continue

            # Execute the script
            activity_start = time.time()
            try:
                result = subprocess.run(
                    [sys.executable, str(script)] + args,
                    capture_output=True, text=True, timeout=timeout,
                )
                elapsed = time.time() - activity_start
                total_elapsed += elapsed

                if result.returncode == 0:
                    print(f"       [OK] Completed in {elapsed:.1f}s")
                    successes += 1
                    status = "success"
                else:
                    error = result.stderr.strip()[:200] or result.stdout.strip()[:200]
                    print(f"       [FAIL] Returned {result.returncode}: {error}")
                    if critical:
                        print(f"       [CRITICAL] Activity {name} failed!")
                    failures += 1
                    status = "failed"

                self.results.append({
                    "activity_id": aid,
                    "name": name,
                    "status": status,
                    "elapsed_s": round(elapsed, 1),
                    "returncode": result.returncode,
                    "error": result.stderr.strip()[:200] if result.returncode != 0 else None,
                })

            except subprocess.TimeoutExpired:
                elapsed = time.time() - activity_start
                total_elapsed += elapsed
                print(f"       [TIMEOUT] Exceeded {timeout}s limit")
                failures += 1
                self.results.append({
                    "activity_id": aid,
                    "name": name,
                    "status": "timeout",
                    "elapsed_s": round(elapsed, 1),
                })

            except Exception as exc:
                elapsed = time.time() - activity_start
                total_elapsed += elapsed
                print(f"       [ERROR] {exc}")
                failures += 1
                self.results.append({
                    "activity_id": aid,
                    "name": name,
                    "status": "error",
                    "error": str(exc)[:200],
                })

        # Summary
        print(f"\n{'='*60}")
        print(f"  HEAVY AI PROCESSING COMPLETE")
        print(f"  {'='*60}")
        print(f"  Total:     {len(self.ACTIVITIES)} activities")
        print(f"  Successes: {successes}")
        print(f"  Failures:  {failures}")
        print(f"  Skipped:   {skipped}")
        if not self.dry_run:
            print(f"  Elapsed:  {total_elapsed:.1f}s total")
            if failures > 0:
                print(f"\n  [WARN] {failures} activity/ies failed. Review logs for details.")

        # Save report
        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "mode": "dry-run" if self.dry_run else "live",
            "total_activities": len(self.ACTIVITIES),
            "successes": successes,
            "failures": failures,
            "skipped": skipped,
            "total_elapsed_s": round(total_elapsed, 1),
            "results": self.results,
        }

        report_path = OUTPUT_DIR / f"heavy-ai-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, default=str)
        print(f"\n  Report saved: {report_path}")

        return report


def list_activities():
    """Print all 11 activities without executing anything."""
    print(f"\n  Heavy AI Processing Activities:")
    print(f"  {'='*60}")
    for act in HeavyAIProcessor.ACTIVITIES:
        critical = "[CRITICAL]" if act["critical"] else "[optional]"
        print(f"\n  [{act['id']:02d}] {act['name']} {critical}")
        print(f"       {act['description']}")
        print(f"       Script: {act['script'].name} {' '.join(act['args'])}")
    print()


# ── CLI ────────────────────────────────────────────────────────────────────

def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="Heavy AI Processing (Phase 11 — 00:00-04:00 Window)"
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would run without executing")
    parser.add_argument("--activities-only", action="store_true",
                        help="List all 11 activities and exit")
    args = parser.parse_args()

    if args.activities_only:
        list_activities()
        return

    processor = HeavyAIProcessor(dry_run=args.dry_run)
    result = processor.run_all()

    # Exit with non-zero if any critical activity failed
    if not args.dry_run:
        critical_failures = [r for r in result["results"]
                             if r["status"] in ("failed", "timeout", "error")
                             and r["activity_id"] in (a["id"] for a in HeavyAIProcessor.ACTIVITIES if a["critical"])]
        if critical_failures:
            print(f"\n  [CRITICAL] {len(critical_failures)} critical activity/ies failed.")
            sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
