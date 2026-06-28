"""
Daily Orchestrator — runs the full content pipeline sequentially.
Each step triggers the next via file-based contracts.

Execution flow:
  1. Research → gather intelligence for today's topics
  2. Content  → generate master content + platform bundles
  3. Media    → plan, generate, and upload media assets
  4. Publish  → dispatch to platforms per schedule (4 cycles)
  5. Analytics → collect results and prepare feedback

Design principles:
  - Each agent runs as an independent subprocess
  - Contracts are file-based (JSON on disk)
  - State is tracked in Queue/_pipeline_state.json
  - Failure in one step does NOT block downstream for other items
  - Retry logic is handled per-step, not per-pipeline
"""

import subprocess
import json
import sys
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional

from Engine.config import (
    AGENT_PATHS, SCHEDULE, RETRY_DELAY_S, ROOT,
)
from Engine.state_manager import PipelineState, load_state, save_state
from Engine.error_handler import PipelineError, handle_step_error
from Engine.retry_engine import retry_with_backoff
from Engine.pipeline import (
    get_research_dir,
    get_queue_dir,
    get_master_content_path,
    get_content_metadata_path,
    validate_step_inputs,
)


@dataclass
class PipelineStep:
    name: str
    agent: str
    args: list[str]
    timeout_s: int = 300
    retries: int = 2
    critical: bool = False  # If True, failure stops the entire pipeline


@dataclass
class PipelineResult:
    step: str
    success: bool
    output: Optional[dict] = None
    error: Optional[str] = None
    duration_ms: int = 0
    retry_count: int = 0


class DailyOrchestrator:
    """Orchestrates the daily content pipeline for all agents."""

    def __init__(self, day: int, date_str: str, topics: list[str]):
        self.day = day
        self.date_str = date_str
        self.topics = topics
        self.state = PipelineState(day=day, date=date_str)
        self.results: list[PipelineResult] = []

    def build_pipeline(self) -> list[PipelineStep]:
        """Build the pipeline steps for today."""
        return [
            # Step 1: Research
            PipelineStep(
                name="research",
                agent="Research-Agent",
                args=[
                    "--action", "research",
                    "--topic", self._topic_args(),
                    "--platform", "all",
                    "--output", str(self._research_dir()),
                ],
                timeout_s=600,
                retries=1,
            ),

            # Step 2: Content Generation
            PipelineStep(
                name="content",
                agent="Content-Agent",
                args=[
                    "--platform", "all",
                    "--topic", self._topic_args(),
                    "--strategy-file", str(self._metadata_file()),
                    "--research-dir", str(self._research_dir()),
                    "--output", str(self._queue_dir()),
                    "--count", str(SCHEDULE["posts_per_platform"]),
                ],
                timeout_s=600,
                retries=2,
                critical=True,  # No content = nothing to publish
            ),

            # Step 3: Media Generation
            PipelineStep(
                name="media",
                agent="Media-Agent",
                args=[
                    "--action", "full",  # plan + generate + upload
                    "--master-content", str(self._master_content_file()),
                    "--output", str(self._queue_dir()),
                ],
                timeout_s=1200,  # Media generation is slow
                retries=1,
            ),

            # Step 4: Publishing (Cycle 1 — Midday Visuals)
            PipelineStep(
                name="publish_cycle_1",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "1",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 5: Publishing (Cycle 2 — Afternoon Engagement)
            PipelineStep(
                name="publish_cycle_2",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "2",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 6: Publishing (Cycle 3 — Evening Discussion)
            PipelineStep(
                name="publish_cycle_3",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "3",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 7: Publishing (Cycle 4 — Night Long-Form)
            PipelineStep(
                name="publish_cycle_4",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "4",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 8: Analytics
            PipelineStep(
                name="analytics",
                agent="Analytics-Agent",
                args=[
                    "--action", "daily",
                    "--day", str(self.day),
                    "--date", self.date_str,
                ],
                timeout_s=300,
                retries=1,
            ),
        ]

    def run(self) -> list[PipelineResult]:
        """Execute the full pipeline sequentially."""
        steps = self.build_pipeline()
        self.state = load_state(self.day)

        for step in steps:
            # Skip if already completed (resume support)
            if self.state.is_completed(step.name):
                print(f"[SKIP] {step.name} — already completed")
                continue

            # Validate input contracts before execution (skip research — it has no dependencies)
            if step.name != "research":
                validation = validate_step_inputs(step.name, self.day, self.date_str)
                if not validation["valid"]:
                    print(f"[WARN] {step.name} — missing input contracts: {validation['missing']}")
                    if step.critical:
                        raise PipelineError(
                            f"Missing input contracts for critical step: {step.name}",
                            step=step.name,
                            error=f"Missing files: {validation['missing']}",
                        )

            print(f"[START] {step.name} — {' '.join(step.args)}")
            start = datetime.now()

            try:
                result = retry_with_backoff(
                    fn=lambda: self._run_agent(step),
                    retries=step.retries,
                    base_delay_s=RETRY_DELAY_S,
                )
                result.duration_ms = int(
                    (datetime.now() - start).total_seconds() * 1000
                )
                self.results.append(result)

                if result.success:
                    self.state.mark_completed(step.name, result.output)
                    print(f"[DONE]  {step.name} — {result.duration_ms}ms")
                else:
                    self.state.mark_failed(step.name, result.error)
                    print(f"[FAIL]  {step.name} — {result.error}")

                    if step.critical:
                        raise PipelineError(
                            f"Critical step failed: {step.name}",
                            step=step.name,
                            error=result.error,
                        )

            except Exception as e:
                try:
                    handle_step_error(step.name, str(e))
                except Exception as log_err:
                    print(f"[EMERGENCY] Failed to log error: {log_err}", file=sys.stderr)
                    print(f"[EMERGENCY] Original error in {step.name}: {e}", file=sys.stderr)
                if step.critical:
                    raise
                # Non-critical: log failure and continue

        save_state(self.state)
        return self.results

    def _run_agent(self, step: PipelineStep) -> PipelineResult:
        """Run a single agent step as a subprocess."""
        agent_py = AGENT_PATHS.get(step.agent)
        if not agent_py:
            return PipelineResult(
                step=step.name,
                success=False,
                error=f"No agent path configured for: {step.agent}",
            )

        try:
            result = subprocess.run(
                [sys.executable, agent_py, *step.args],
                capture_output=True,
                text=True,
                timeout=step.timeout_s,
                cwd=str(ROOT),
            )
            if result.returncode == 0:
                output = None
                if result.stdout:
                    try:
                        output = json.loads(result.stdout)
                    except json.JSONDecodeError:
                        output = {"stdout": result.stdout.strip()}
                return PipelineResult(
                    step=step.name,
                    success=True,
                    output=output,
                )
            else:
                return PipelineResult(
                    step=step.name,
                    success=False,
                    error=(result.stderr[-1000:] if result.stderr
                           else f"Exit code {result.returncode}"),
                )
        except subprocess.TimeoutExpired:
            return PipelineResult(
                step=step.name,
                success=False,
                error=f"Timed out after {step.timeout_s}s",
            )
        except Exception as e:
            return PipelineResult(
                step=step.name,
                success=False,
                error=str(e),
            )

    def _topic_args(self) -> str:
        return ",".join(self.topics)

    def _research_dir(self) -> Path:
        return get_research_dir(self.day, self.date_str)

    def _queue_dir(self) -> Path:
        return get_queue_dir(self.day, self.date_str)

    def _master_content_file(self) -> Path:
        return get_master_content_path(self.day, self.date_str)

    def _metadata_file(self) -> Path:
        return get_content_metadata_path(self.day, self.date_str)


# ── CLI Entry Point ───────────────────────────────────────────────

def main():
    """CLI entry point for running the daily pipeline."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Business-OS Daily Pipeline Orchestrator",
    )
    parser.add_argument(
        "--day", type=int,
        help="Business day number",
    )
    parser.add_argument(
        "--date", type=str,
        help="Date string (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--topics", type=str,
        help="Comma-separated list of topics",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Validate pipeline without executing agents",
    )
    parser.add_argument(
        "--status", type=int,
        help="Show pipeline status for a given day (no execution)",
    )

    args = parser.parse_args()

    if args.status:
        state = load_state(args.status)
        print(json.dumps({
            "day": state.day,
            "date": state.date,
            "completed_steps": list(state.completed_steps.keys()),
            "failed_steps": list(state.failed_steps.keys()),
            "is_day_complete": state.is_day_complete(),
        }, indent=2))
        return

    # Validate required args (not needed for --status)
    if not args.day:
        print("Error: --day is required (unless using --status)", file=sys.stderr)
        sys.exit(1)
    if not args.date:
        print("Error: --date is required (unless using --status)", file=sys.stderr)
        sys.exit(1)
    if not args.topics:
        print("Error: --topics is required (unless using --status)", file=sys.stderr)
        sys.exit(1)

    topics = [t.strip() for t in args.topics.split(",") if t.strip()]
    if not topics:
        print("Error: at least one topic required")
        sys.exit(1)

    orchestrator = DailyOrchestrator(
        day=args.day,
        date_str=args.date,
        topics=topics,
    )

    if args.dry_run:
        print(f"Pipeline Plan — Day {args.day} ({args.date})")
        print(f"  Topics: {', '.join(topics)}")
        print(f"  Steps: {len(orchestrator.build_pipeline())}")
        for step in orchestrator.build_pipeline():
            print(f"    [{step.agent:16s}] {step.name}")
        return

    print(f"Daily Pipeline — Day {args.day} ({args.date})")
    print(f"  Topics: {', '.join(topics)}")
    print(f"  Date:   {datetime.now().isoformat()}")
    print()

    results = orchestrator.run()

    print()
    print("─" * 50)
    print("Pipeline Complete")
    print("─" * 50)

    successes = sum(1 for r in results if r.success)
    failures = sum(1 for r in results if not r.success)
    total_time = sum(r.duration_ms for r in results)

    for r in results:
        icon = "✅" if r.success else "❌"
        print(f"  {icon} {r.step:20s} {r.duration_ms:>8}ms")
        if r.error:
            print(f"      Error: {r.error[:200]}")

    print(f"\n  Total: {len(results)} steps | ✅ {successes} | ❌ {failures}")
    print(f"  Duration: {total_time / 1000:.1f}s")

    if failures > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
