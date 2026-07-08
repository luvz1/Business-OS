"""Production Reporter — 8-report analytics system for Phase 1.6 pipeline.

Generates, persists, and retrieves structured JSON reports covering every
aspect of the production pipeline: pipeline state, renderer usage, account
health, credits, quality, logs, errors, and performance.

Reports are written to OUTPUT_DIR/reports/ and can be consumed by the
Analytics system or surfaced in the Dashboard.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id


REPORTS_DIR = OUTPUT_DIR / "reports"


class ProductionReporter:
    """Generates 8 production reports for the Phase 1.6 pipeline.

    Each report_* method returns a structured dict. The generate_all()
    method runs all 8, persists them as JSON, and returns a summary.
    """

    def __init__(self):
        self.id = short_id()
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.generated_reports: list[dict] = []
        self._pipeline_events: list[dict] = []

    # ═══════════════════════════════════════════════════════════════════════
    # PUBLIC API
    # ═══════════════════════════════════════════════════════════════════════

    def generate_all(
        self,
        pipeline_result: Optional[dict] = None,
        renderer_log: Optional[list[dict]] = None,
        account_pool_state: Optional[dict] = None,
        quality_results: Optional[list[dict]] = None,
        production_log: Optional[list[dict]] = None,
        error_log: Optional[list[dict]] = None,
        performance_metrics: Optional[dict] = None,
    ) -> dict:
        """Generate all 8 reports and persist them as JSON.

        Args:
            pipeline_result: Full result dict from ContentPipeline.run().
            renderer_log: List of RendererRouter decision log entries.
            account_pool_state: AccountPool.get_health_report() output.
            quality_results: List of QualityGate results.
            production_log: Chronological list of production events.
            error_log: List of errors/failures encountered.
            performance_metrics: Dict of timing/speed metrics per stage.

        Returns:
            Summary dict with report_paths, timestamps, and counts.
        """
        reports = {}

        # 1. Pipeline Report
        reports["pipeline"] = self.report_pipeline(pipeline_result)

        # 2. Renderer Usage
        reports["renderer_usage"] = self.report_renderer_usage(renderer_log)

        # 3. Account Health
        reports["account_health"] = self.report_account_health(account_pool_state)

        # 4. Credit Tracking
        reports["credit_tracking"] = self.report_credit_tracking(
            account_pool_state, renderer_log
        )

        # 5. Quality Gate
        reports["quality_gate"] = self.report_quality_gate(quality_results)

        # 6. Production Log
        reports["production_log"] = self.report_production_log(production_log)

        # 7. Error / Failure
        reports["error_failure"] = self.report_errors(error_log, production_log)

        # 8. Performance
        reports["performance"] = self.report_performance(performance_metrics)

        # Persist all to disk
        saved_paths = self._persist_reports(reports)

        summary = {
            "reporter_id": self.id,
            "generated_at": now_iso(),
            "n_reports": len(reports),
            "report_types": list(reports.keys()),
            "paths": saved_paths,
            "report_summaries": {
                name: {
                    "n_entries": self._entry_count(data),
                    "size_bytes": len(json.dumps(data, indent=2, default=str)),
                }
                for name, data in reports.items()
            },
        }
        self.generated_reports.append(summary)
        return summary

    def add_pipeline_event(self, event_type: str, data: dict = None):
        """Record a pipeline event for inclusion in the production log report."""
        self._pipeline_events.append({
            "event_type": event_type,
            "timestamp": now_iso(),
            "data": data or {},
        })

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 1: PIPELINE REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_pipeline(self, pipeline_result: Optional[dict] = None) -> dict:
        """Full pipeline state and status report.

        Captures the end-to-end pipeline state: which steps ran, what each
        produced, quality scores, renderer selection, and final outcome.
        """
        if not pipeline_result:
            return self._empty_report("pipeline")

        scenes = pipeline_result.get("scene_plan", {}).get("scenes", [])
        rendering = pipeline_result.get("rendering", {})
        quality = pipeline_result.get("quality", {})
        published = pipeline_result.get("published", {})

        report = {
            "report_type": "pipeline",
            "timestamp": now_iso(),
            "pipeline": {
                "version": pipeline_result.get("pipeline_version", "2.0"),
                "run_id": pipeline_result.get("run_id", ""),
                "topic": pipeline_result.get("topic", ""),
                "platform": pipeline_result.get("platform", ""),
                "audience": pipeline_result.get("audience", ""),
                "duration_s": pipeline_result.get("duration_s", 0),
                "content_type": pipeline_result.get("content_type", ""),
                "pipeline_complete": pipeline_result.get("pipeline_complete", False),
            },
            "steps": {
                "research": {
                    "n_insights": len(pipeline_result.get("research", {}).get("insights", [])),
                },
                "strategy": {
                    "core_angle": pipeline_result.get("strategy", {}).get("core_angle", ""),
                },
                "hook": {
                    "hook": pipeline_result.get("hook", "")[:100],
                    "hook_type": pipeline_result.get("hook_type", ""),
                },
                "script": {
                    "path": pipeline_result.get("script", {}).get("path", ""),
                    "length": len(pipeline_result.get("script", {}).get("full_script", "")),
                },
                "offer_injection": {
                    "cta": pipeline_result.get("cta", "")[:100],
                    "offer": pipeline_result.get("offer", {}),
                },
                "scene_director": {
                    "n_scenes": len(scenes),
                    "path": pipeline_result.get("scene_plan", {}).get("path", ""),
                },
                "renderer_router": {
                    "selected_renderer": rendering.get("selected_renderer", ""),
                    "videos": rendering.get("videos", []),
                    "n_videos": len(rendering.get("videos", [])),
                    "fallback_used": bool(rendering.get("fallback_used")),
                },
                "quality_gate": {
                    "score": quality.get("composite_score", 0),
                    "pass": quality.get("pass_threshold", False),
                    "dimensions": quality.get("dimension_scores", {}),
                },
                "platform_optimizer": {
                    "n_hashtags": len(pipeline_result.get("optimized", {}).get("hashtags", [])),
                    "caption_length": len(pipeline_result.get("optimized", {}).get("formatted_caption", "")),
                },
                "publishing": {
                    "status": published.get("status", "skipped"),
                    "post_id": published.get("post_id", ""),
                },
                "analytics": {
                    "logged": pipeline_result.get("analysis", {}).get("logged", False),
                },
                "cleanup": {
                    "n_actions": len(pipeline_result.get("cleanup", {}).get("action_summary", [])),
                },
            },
            "timeline": {
                "started_at": pipeline_result.get("timestamp", ""),
                "completed_at": now_iso(),
            },
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 2: RENDERER USAGE REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_renderer_usage(
        self, renderer_log: Optional[list[dict]] = None
    ) -> dict:
        """Renderer usage and success rate report.

        Analyses RendererRouter decisions: which renderers were selected,
        how many times, fallback rates, and per-renderer success metrics.
        """
        if not renderer_log:
            return self._empty_report("renderer_usage")

        from collections import Counter

        renderer_counts: Counter = Counter()
        fallback_counts: Counter = Counter()
        platform_counts: Counter = Counter()
        confidence_values: list[float] = []
        decisions: list[dict] = []

        for entry in renderer_log:
            sel = entry.get("selected_renderer", "unknown")
            fb = entry.get("fallback_renderer", "")
            plat = entry.get("platform", "unknown")
            conf = entry.get("confidence", 0)

            renderer_counts[sel] += 1
            if fb:
                fallback_counts[fb] += 1
            platform_counts[plat] += 1
            confidence_values.append(conf)
            decisions.append({
                "renderer": sel,
                "fallback": fb,
                "platform": plat,
                "confidence": conf,
                "content_type": entry.get("detected_content_type", ""),
                "reason": entry.get("reason", "")[:120],
                "routed_at": entry.get("routed_at", ""),
            })

        report = {
            "report_type": "renderer_usage",
            "timestamp": now_iso(),
            "n_decisions": len(decisions),
            "renderer_breakdown": dict(renderer_counts),
            "fallback_rates": dict(fallback_counts),
            "platform_breakdown": dict(platform_counts),
            "avg_confidence": round(
                sum(confidence_values) / len(confidence_values), 2
            ) if confidence_values else 0,
            "decisions": decisions,
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 3: ACCOUNT HEALTH REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_account_health(
        self, account_pool_state: Optional[dict] = None
    ) -> dict:
        """MagicHour account pool health report.

        Mirrors AccountPool.get_health_report() output with added
        trend analysis: which accounts are healthy, exhausted, or
        rate-limited, plus aggregate pool health.
        """
        if not account_pool_state:
            return self._empty_report("account_health")

        accounts = account_pool_state.get("accounts", [])
        healthy = [a for a in accounts if a.get("healthy", False)]
        exhausted = [a for a in accounts if not a.get("healthy", False)]

        total_credits = sum(a.get("credits_used", 0) for a in accounts)
        total_calls = sum(a.get("total_calls", 0) for a in accounts)

        report = {
            "report_type": "account_health",
            "timestamp": now_iso(),
            "pool": {
                "total_accounts": len(accounts),
                "healthy_count": len(healthy),
                "exhausted_count": len(exhausted),
                "health_pct": round(
                    len(healthy) / len(accounts) * 100, 1
                ) if accounts else 0,
                "total_calls": total_calls,
                "total_credits_used": total_credits,
                "last_error": account_pool_state.get("last_error", ""),
            },
            "accounts": accounts,
            "healthy_accounts": [
                {"id": a.get("account_id", a.get("id", "")), "credits_used": a.get("credits_used", 0)}
                for a in healthy
            ],
            "exhausted_accounts": [
                {
                    "id": a.get("account_id", a.get("id", "")),
                    "reason": a.get("last_error", a.get("reason", "unknown")),
                }
                for a in exhausted
            ],
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 4: CREDIT TRACKING REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_credit_tracking(
        self,
        account_pool_state: Optional[dict] = None,
        renderer_log: Optional[list[dict]] = None,
    ) -> dict:
        """Credit usage tracking report.

        Tracks credits consumed per account, per render run, and per
        platform. Includes cost-per-video estimates and remaining
        capacity.
        """
        if not account_pool_state:
            return self._empty_report("credit_tracking")

        accounts = account_pool_state.get("accounts", [])
        total_credits = sum(a.get("credits_used", 0) for a in accounts)
        n_renders = account_pool_state.get("total_calls", 0)

        per_account = []
        for a in accounts:
            per_account.append({
                "account_id": a.get("account_id", a.get("id", "")),
                "credits_used": a.get("credits_used", 0),
                "total_calls": a.get("total_calls", 0),
                "successful_calls": a.get("successful_calls", 0),
                "failed_calls": a.get("failed_calls", 0),
                "avg_credits_per_call": round(
                    a.get("credits_used", 0) / max(a.get("total_calls", 1), 1), 1
                ),
                "healthy": a.get("healthy", False),
            })

        report = {
            "report_type": "credit_tracking",
            "timestamp": now_iso(),
            "summary": {
                "total_credits_used": total_credits,
                "total_renders": n_renders,
                "avg_credits_per_render": round(
                    total_credits / max(n_renders, 1), 1
                ),
                "estimated_cost_per_video": 0.0,  # Free tier
            },
            "per_account": per_account,
            "free_tier": {
                "max_credits_per_account": 212,
                "credits_remaining_per_account": [
                    max(0, 212 - a.get("credits_used", 0))
                    for a in accounts
                ],
                "accounts_at_capacity": sum(
                    1 for a in accounts if a.get("credits_used", 0) >= 212
                ),
            },
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 5: QUALITY GATE REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_quality_gate(
        self, quality_results: Optional[list[dict]] = None
    ) -> dict:
        """Quality gate metrics and scoring report.

        Aggregates QualityGate scores across all dimensions, tracks
        pass/fail rates, rewrite counts, and dimension-level averages.
        """
        if not quality_results:
            return self._empty_report("quality_gate")

        from collections import defaultdict

        dim_scores: dict[str, list[float]] = defaultdict(list)
        composites: list[float] = []
        passes = 0
        fails = 0
        entries: list[dict] = []

        for q in quality_results:
            score = q.get("composite_score", 0)
            composites.append(score)
            if q.get("pass_threshold", False):
                passes += 1
            else:
                fails += 1

            dims = q.get("dimension_scores", {})
            for dim_name, dim_data in dims.items():
                if isinstance(dim_data, dict):
                    dim_scores[dim_name].append(dim_data.get("score", 0))
                elif isinstance(dim_data, (int, float)):
                    dim_scores[dim_name].append(dim_data)

            entries.append({
                "content_id": q.get("content_id", ""),
                "topic": q.get("topic", "")[:80],
                "composite_score": score,
                "pass": q.get("pass_threshold", False),
                "rewrite_attempts": q.get("rewrite_attempts", 0),
            })

        dimension_averages = {
            dim: round(sum(scores) / len(scores), 1)
            for dim, scores in dim_scores.items()
        }

        report = {
            "report_type": "quality_gate",
            "timestamp": now_iso(),
            "summary": {
                "total_scores": len(composites),
                "avg_composite": round(
                    sum(composites) / len(composites), 2
                ) if composites else 0,
                "max_composite": round(max(composites), 2) if composites else 0,
                "min_composite": round(min(composites), 2) if composites else 0,
                "passes": passes,
                "fails": fails,
                "pass_rate_pct": round(
                    passes / max(len(composites), 1) * 100, 1
                ),
            },
            "dimension_averages": dimension_averages,
            "entries": entries,
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 6: PRODUCTION LOG
    # ═══════════════════════════════════════════════════════════════════════

    def report_production_log(
        self, production_log: Optional[list[dict]] = None
    ) -> dict:
        """Chronological production activity log.

        Captures every significant event in the production pipeline:
        renders started/completed, segments merged, upscales, quality
        checks, publishes. Sorted by timestamp.
        """
        if not production_log:
            return self._empty_report("production_log")

        sorted_log = sorted(
            production_log,
            key=lambda x: x.get("timestamp", x.get("ts", "")),
        )

        report = {
            "report_type": "production_log",
            "timestamp": now_iso(),
            "n_events": len(sorted_log),
            "events": sorted_log,
            "event_types": self._count_field(sorted_log, "event_type", "unknown"),
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 7: ERROR / FAILURE REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_errors(
        self,
        error_log: Optional[list[dict]] = None,
        production_log: Optional[list[dict]] = None,
    ) -> dict:
        """Error and failure tracking report.

        Aggregates all errors and failures across the pipeline:
        render failures, API errors, timeout, quality gate failures,
        publish failures. Categorises by severity and type.
        """
        errors: list[dict] = list(error_log) if error_log else []

        # Also extract errors from production log
        if production_log:
            for event in production_log:
                if event.get("level", "").lower() in ("error", "critical", "fail"):
                    errors.append({
                        "timestamp": event.get("timestamp", ""),
                        "type": event.get("event_type", "error"),
                        "message": event.get("message", str(event))[:200],
                        "source": event.get("source", "production_log"),
                        "severity": event.get("level", "error"),
                    })

        from collections import Counter
        error_types: Counter = Counter()
        error_sources: Counter = Counter()
        retry_counts: list[int] = []

        for err in errors:
            error_types[err.get("type", "unknown")] += 1
            error_sources[err.get("source", "unknown")] += 1
            rc = err.get("retry_count", err.get("retries", 0))
            if rc:
                retry_counts.append(rc)

        report = {
            "report_type": "error_failure",
            "timestamp": now_iso(),
            "summary": {
                "total_errors": len(errors),
                "error_types": dict(error_types),
                "error_sources": dict(error_sources),
                "n_retries": sum(retry_counts),
                "avg_retries_per_error": round(
                    sum(retry_counts) / max(len(retry_counts), 1), 1
                ) if retry_counts else 0,
            },
            "errors": errors[:100],  # Cap at 100 errors
            "critical_errors": [
                e for e in errors if e.get("severity") == "critical"
            ],
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # REPORT 8: PERFORMANCE REPORT
    # ═══════════════════════════════════════════════════════════════════════

    def report_performance(
        self, performance_metrics: Optional[dict] = None
    ) -> dict:
        """Performance and timing report.

        Tracks wall-clock time per pipeline stage, video generation
        speed, merge/upscale throughput, and total pipeline duration.
        """
        if not performance_metrics:
            return self._empty_report("performance")

        stages = performance_metrics.get("stages", {})
        total_duration_s = performance_metrics.get("total_duration_s", 0)

        stage_breakdown = {}
        for stage_name, stage_data in stages.items():
            stage_breakdown[stage_name] = {
                "duration_s": stage_data.get("duration_s", 0),
                "pct_of_total": round(
                    stage_data.get("duration_s", 0) / max(total_duration_s, 1) * 100, 1
                ) if total_duration_s else 0,
                "status": stage_data.get("status", "completed"),
            }

        report = {
            "report_type": "performance",
            "timestamp": now_iso(),
            "total_duration_s": total_duration_s,
            "total_duration_formatted": self._format_duration(total_duration_s),
            "stage_breakdown": stage_breakdown,
            "metrics": {
                "videos_generated": performance_metrics.get("videos_generated", 0),
                "segments_merged": performance_metrics.get("segments_merged", 0),
                "videos_upscaled": performance_metrics.get("videos_upscaled", 0),
                "avg_time_per_video_s": round(
                    performance_metrics.get("total_render_time_s", 0)
                    / max(performance_metrics.get("videos_generated", 1), 1), 1
                ),
                "merge_throughput_s": round(
                    performance_metrics.get("merge_time_s", 0)
                    / max(performance_metrics.get("segments_merged", 1), 1), 2
                ) if performance_metrics.get("segments_merged", 0) else 0,
            },
            "slowest_stage": max(
                stage_breakdown,
                key=lambda s: stage_breakdown[s]["duration_s"],
                default="",
            ),
            "fastest_stage": min(
                stage_breakdown,
                key=lambda s: stage_breakdown[s]["duration_s"],
                default="",
            ),
        }
        return report

    # ═══════════════════════════════════════════════════════════════════════
    # PERSISTENCE
    # ═══════════════════════════════════════════════════════════════════════

    def _persist_reports(self, reports: dict[str, dict]) -> dict[str, str]:
        """Write all reports to REPORTS_DIR as JSON files."""
        timestamp = now_iso().replace(":", "-").replace("T", "_")
        saved_paths = {}

        for report_type, data in reports.items():
            filename = f"{report_type}-report-{timestamp}.json"
            path = REPORTS_DIR / filename
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            saved_paths[report_type] = str(path)

        # Write combined summary
        summary_path = REPORTS_DIR / f"production-summary-{timestamp}.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump({
                "generated_at": timestamp,
                "n_reports": len(reports),
                "report_types": list(reports.keys()),
                "paths": saved_paths,
            }, f, indent=2)
        saved_paths["_summary"] = str(summary_path)

        return saved_paths

    # ═══════════════════════════════════════════════════════════════════════
    # HELPERS
    # ═══════════════════════════════════════════════════════════════════════

    @staticmethod
    def _empty_report(report_type: str) -> dict:
        """Return a placeholder report when no data is available."""
        return {
            "report_type": report_type,
            "timestamp": now_iso(),
            "status": "no_data",
            "message": f"No data available for {report_type} report. "
                       "Pass data to generate_all() to populate.",
        }

    @staticmethod
    def _count_field(
        items: list[dict], field: str, default: str = "unknown"
    ) -> dict:
        """Count occurrences of a field value across a list of dicts."""
        from collections import Counter
        return dict(Counter(
            item.get(field, default) for item in items
        ))

    @staticmethod
    def _entry_count(data: dict) -> int:
        """Extract a meaningful 'entry count' from a report dict."""
        if "events" in data:
            return len(data["events"])
        if "entries" in data:
            return len(data["entries"])
        if "decisions" in data:
            return len(data["decisions"])
        if "accounts" in data:
            return len(data["accounts"])
        if "errors" in data:
            return len(data["errors"])
        return 1 if data.get("status") != "no_data" else 0

    @staticmethod
    def _format_duration(total_seconds: float) -> str:
        """Format seconds to human-readable string."""
        if total_seconds < 60:
            return f"{total_seconds:.1f}s"
        minutes = int(total_seconds // 60)
        seconds = total_seconds % 60
        if minutes < 60:
            return f"{minutes}m {seconds:.0f}s"
        hours = int(minutes // 60)
        minutes = minutes % 60
        return f"{hours}h {minutes}m {seconds:.0f}s"

    def get_summary(self) -> str:
        """Return a human-readable summary of generated reports."""
        lines = ["=== Production Reporter ==="]
        for entry in self.generated_reports:
            lines.append(f"  Reports generated: {entry.get('generated_at', '?')}")
            for rtype, summary in entry.get("report_summaries", {}).items():
                lines.append(
                    f"    {rtype}: {summary.get('n_entries', 0)} entries, "
                    f"{summary.get('size_bytes', 0)} bytes"
                )
            for rtype, path in entry.get("paths", {}).items():
                if rtype != "_summary":
                    lines.append(f"    → {path}")
        return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# CLI ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Production Reporter — 8-report system")
    parser.add_argument("--report-type", default="all",
                        choices=["all", "pipeline", "renderer", "accounts",
                                 "credits", "quality", "log", "errors", "performance"],
                        help="Report type to generate")
    parser.add_argument("--json", action="store_true",
                        help="Print report as JSON to stdout")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be generated without writing")

    args = parser.parse_args()

    reporter = ProductionReporter()
    print(f"\nProduction Reporter ({reporter.id})")
    print(f"Reports directory: {REPORTS_DIR}")

    if args.dry_run:
        print(f"\n[DRY RUN] Would generate 8 reports:")
        for rtype in ["pipeline", "renderer_usage", "account_health",
                      "credit_tracking", "quality_gate", "production_log",
                      "error_failure", "performance"]:
            print(f"  • {rtype}.json")
        print(f"\nPass data via generate_all() to populate reports.")
    else:
        summary = reporter.generate_all()
        print(f"\n✅ Generated {summary['n_reports']} reports:")
        for rtype, path in summary.get("paths", {}).items():
            if rtype != "_summary":
                print(f"  {rtype}: {path}")
        print(f"  Summary: {summary.get('paths', {}).get('_summary', '')}")

        if args.json:
            print(f"\n{json.dumps(summary, indent=2)}")
