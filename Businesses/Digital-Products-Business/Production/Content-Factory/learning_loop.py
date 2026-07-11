"""Content Factory Learning Loop — Analytics → Improvement Feedback.

Connects analytics data back into content production decisions:

    1. Read pipeline run history and quality scores
    2. Analyze trends (what's improving, what's stagnant)
    3. Generate improvement recommendations
    4. Update content-memory.json with learned patterns
    5. Produce a strategy brief for the next pipeline run

Usage:
    python learning_loop.py                # Run full learning cycle
    python learning_loop.py --report       # Generate report only (no memory update)
    python learning_loop.py --json         # Output as JSON
"""

import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ── Paths ──────────────────────────────────────────────────────────────────
BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
FACTORY_DIR = Path(__file__).resolve().parent
ANALYTICS_DIR = ROOT_DIR / "Analytics"

sys.path.insert(0, str(FACTORY_DIR))
sys.path.insert(0, str(ROOT_DIR))


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# ── Data Sources ──────────────────────────────────────────────────────────

def read_content_memory() -> dict:
    """Read the content-memory.json analytics store."""
    path = ANALYTICS_DIR / "content-memory.json"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return _default_memory()
    return _default_memory()


def _default_memory() -> dict:
    return {
        "techniques_used": {},
        "hooks_used": [],
        "angles_used": [],
        "platforms_used": {},
        "themes_covered": [],
        "last_generated": None,
        "quality_history": [],
        "learning_iterations": 0,
        "recommendations": [],
        "best_performers": {},
    }


def read_kpi_history() -> list[dict]:
    """Read the KPI history across all dates."""
    path = ANALYTICS_DIR / "kpi-history.json"
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def read_pipeline_outputs() -> list[dict]:
    """Read all pipeline output files and extract quality scores + hooks."""
    outputs_dir = FACTORY_DIR / "output"
    records = []

    # Scan output root for pipeline-result-*.json files (primary location)
    if outputs_dir.exists():
        for f in sorted(outputs_dir.glob("pipeline-result-*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                records.append(data)
            except (json.JSONDecodeError, OSError):
                continue

    # Scan scripts directory for pipeline run files (legacy location)
    scripts_dir = outputs_dir / "scripts"
    if scripts_dir.exists():
        for f in sorted(scripts_dir.glob("*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                # Normalize: flatten metadata into top-level keys
                meta = data.pop("metadata", {})
                if isinstance(meta, dict):
                    for mk, mv in meta.items():
                        if mk not in data:
                            data[mk] = mv
                records.append(data)
            except (json.JSONDecodeError, OSError):
                continue

    # Also scan product-content directory
    product_dir = outputs_dir / "product-content"
    if product_dir.exists():
        for f in sorted(product_dir.glob("*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                records.append(data)
            except (json.JSONDecodeError, OSError):
                continue

    return records


def read_publishing_logs() -> list[dict]:
    """Read publishing log entries for delivered posts."""
    logs_dir = ANALYTICS_DIR / "publishing-logs"
    records = []
    if logs_dir.exists():
        for f in sorted(logs_dir.glob("*.jsonl")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    for line in fh:
                        line = line.strip()
                        if line:
                            try:
                                records.append(json.loads(line))
                            except json.JSONDecodeError:
                                pass
            except OSError:
                continue
    return records


# ── Analysis Functions ───────────────────────────────────────────────────

def analyze_quality_trends(pipeline_records: list[dict]) -> dict:
    """Analyze quality score trends from pipeline runs."""
    scores = []

    for rec in pipeline_records:
        qs = rec.get("quality_score")
        if qs is not None:
            scores.append({
                "score": float(qs) if not isinstance(qs, (int, float)) else float(qs),
                "platform": rec.get("platform", "unknown"),
                "topic": rec.get("topic", "")[:50],
                "date": rec.get("generated_at", rec.get("run_id", "?")),
                "run_id": rec.get("run_id", ""),
            })

    if not scores:
        return {
            "total_runs": 0,
            "average_score": 0,
            "trend": "no_data",
            "best_platform": "",
            "best_score": 0,
            "highest_scoring": None,
            "recent_scores": [],
        }

    avg_score = sum(s["score"] for s in scores) / len(scores)

    # Platform averages
    platform_scores = defaultdict(list)
    for s in scores:
        platform_scores[s["platform"]].append(s["score"])

    platform_avg = {
        plat: sum(ss) / len(ss)
        for plat, ss in platform_scores.items()
    }

    best_platform = max(platform_avg, key=platform_avg.get) if platform_avg else ""
    best_score = max(s["score"] for s in scores)
    highest_scoring = max(scores, key=lambda s: s["score"])

    # Trend: compare first half vs second half
    sorted_scores = sorted(scores, key=lambda s: s.get("date", ""))
    mid = len(sorted_scores) // 2
    first_half = [s["score"] for s in sorted_scores[:mid]] if mid > 0 else []
    second_half = [s["score"] for s in sorted_scores[mid:]] if mid > 0 else []

    if first_half and second_half:
        trend_avg_first = sum(first_half) / len(first_half)
        trend_avg_second = sum(second_half) / len(second_half)
        delta = trend_avg_second - trend_avg_first
        if delta > 0.3:
            trend = "improving"
        elif delta < -0.3:
            trend = "declining"
        else:
            trend = "stable"
    else:
        trend = "insufficient_data"

    return {
        "total_runs": len(scores),
        "average_score": round(avg_score, 2),
        "trend": trend,
        "best_platform": best_platform,
        "best_score": round(best_score, 2),
        "platform_averages": {p: round(s, 2) for p, s in sorted(platform_avg.items())},
        "highest_scoring": highest_scoring,
        "recent_scores": sorted_scores[-10:],
    }


def analyze_platform_performance(publishing_logs: list[dict]) -> dict:
    """Analyze publishing success rates per platform."""
    status_counts = defaultdict(lambda: defaultdict(int))
    platform_counts = defaultdict(int)

    for entry in publishing_logs:
        plat = entry.get("platform", "unknown")
        status = entry.get("status", "unknown")
        status_counts[plat][status] += 1
        platform_counts[plat] += 1

    return {
        "total_deliveries": len(publishing_logs),
        "platform_counts": dict(platform_counts),
        "platform_statuses": {p: dict(s) for p, s in status_counts.items()},
    }


def analyze_hook_patterns(pipeline_records: list[dict]) -> dict:
    """Analyze hook patterns for what's working."""
    hooks = []
    for rec in pipeline_records:
        hook = rec.get("hook", "")
        if hook:
            hooks.append({
                "hook": hook[:100],
                "score": rec.get("quality_score", 0),
                "platform": rec.get("platform", "unknown"),
            })

    if not hooks:
        return {"total_hooks": 0, "best_hooks": []}

    sorted_hooks = sorted(hooks, key=lambda h: h.get("score", 0), reverse=True)
    return {
        "total_hooks": len(hooks),
        "best_hooks": sorted_hooks[:5],
        "average_hook_length": round(
            sum(len(h["hook"]) for h in hooks) / len(hooks)
        ) if hooks else 0,
    }


# ── Improvement Generation ──────────────────────────────────────────────

def generate_recommendations(
    quality: dict,
    platforms: dict,
    hooks: dict,
    memory: dict,
) -> list[dict]:
    """Generate actionable improvement recommendations."""
    recommendations = []

    # Quality trend recommendations
    if quality["trend"] == "declining":
        recommendations.append({
            "type": "quality",
            "priority": "high",
            "action": "Review pipeline quality gate configuration. Scores are declining.",
            "detail": f"Average score: {quality['average_score']}. Trend: declining.",
        })
    elif quality["trend"] == "stable" and quality["average_score"] < 7.0:
        recommendations.append({
            "type": "quality",
            "priority": "medium",
            "action": "Improve base quality threshold. Targets may be too low.",
            "detail": f"Average score: {quality['average_score']}. Target: 8.0+ for publishing.",
        })
    elif quality["total_runs"] == 0:
        recommendations.append({
            "type": "quality",
            "priority": "info",
            "action": "Run initial pipeline batch to establish quality baseline.",
            "detail": "No pipeline runs recorded in analytics. Run the ContentPipeline first.",
        })

    # Platform recommendations
    if quality["best_platform"]:
        recommendations.append({
            "type": "platform",
            "priority": "info",
            "action": f"Prioritize {quality['best_platform']} - strongest quality scores.",
            "detail": f"{quality['best_platform']} averages {quality['platform_averages'].get(quality['best_platform'], 0)}.",
        })

    # Content memory is empty — first run
    if not memory.get("hooks_used") and not memory.get("techniques_used"):
        recommendations.append({
            "type": "strategy",
            "priority": "info",
            "action": "Initialize content memory with first batch of generated hooks and techniques.",
            "detail": "Content memory is empty. First learning cycle will populate it.",
        })

    return recommendations


def generate_strategy_brief(
    recommendations: list[dict],
    quality: dict,
    memory: dict,
) -> str:
    """Generate a human-readable strategy brief for the next pipeline run."""
    lines = [
        "# Content Factory — Strategy Brief",
        f"**Generated:** {now_iso()}",
        f"**Learning Iteration:** {memory.get('learning_iterations', 0) + 1}",
        "",
        "## Quality Overview",
        f"- Total pipeline runs analyzed: {quality['total_runs']}",
        f"- Average quality score: {quality['average_score']}/10",
        f"- Trend: {quality['trend']}",
        f"- Best platform: {quality['best_platform'] or 'N/A'}",
        "",
    ]

    if quality.get("platform_averages"):
        lines.append("### Platform Averages")
        for plat, avg in quality["platform_averages"].items():
            bars = "█" * int(avg)
            lines.append(f"- {plat}: {avg}/10 {bars}")
        lines.append("")

    lines.append("## Recommendations")
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            priority_icon = {"high": "🔴", "medium": "🟡", "info": "ℹ️"}
            icon = priority_icon.get(rec["priority"], "•")
            lines.append(f"**{i}. {icon} [{rec['priority'].upper()}] {rec['action']}**")
            lines.append(f"   {rec['detail']}")
            lines.append("")
    else:
        lines.append("(No recommendations — gathering more data.)\n")

    lines.append("## Content Memory Status")
    memory_keys = ["hooks_used", "angles_used", "themes_covered", "techniques_used"]
    for key in memory_keys:
        val = memory.get(key, [])
        if isinstance(val, list):
            lines.append(f"- **{key}:** {len(val)} entries")
        elif isinstance(val, dict):
            lines.append(f"- **{key}:** {len(val)} entries")

    lines.append("")
    lines.append("---")
    lines.append(f"_Auto-generated by Content Factory Learning Loop v1_")

    return "\n".join(lines)


# ── Memory Update ────────────────────────────────────────────────────────

def update_content_memory(
    memory: dict,
    pipeline_records: list[dict],
    quality: dict,
    recommendations: list[dict],
) -> dict:
    """Update content-memory.json with new learnings."""
    iteration = memory.get("learning_iterations", 0) + 1

    # Extract hooks
    new_hooks = set(memory.get("hooks_used", []))
    for rec in pipeline_records:
        hook = rec.get("hook", "")
        if hook and hook not in new_hooks:
            new_hooks.add(hook)

    # Extract techniques
    new_techniques = dict(memory.get("techniques_used", {}))
    for rec in pipeline_records:
        fmt = rec.get("platform", "unknown")
        new_techniques[fmt] = new_techniques.get(fmt, 0) + 1

    # Track themes
    new_themes = set(memory.get("themes_covered", []))
    for rec in pipeline_records:
        topic = rec.get("topic", "")
        if topic:
            theme = topic.split()[:3]
            theme_str = " ".join(theme).lower()
            new_themes.add(theme_str)

    # Track quality history
    quality_history = list(memory.get("quality_history", []))
    quality_history.append({
        "iteration": iteration,
        "date": today_str(),
        "average_score": quality["average_score"],
        "total_runs": quality["total_runs"],
        "trend": quality["trend"],
    })
    # Keep last 20 iterations
    quality_history = quality_history[-20:]

    # Track best performers
    best_performers = dict(memory.get("best_performers", {}))
    if quality.get("highest_scoring"):
        hs = quality["highest_scoring"]
        best_performers[iteration] = {
            "score": hs["score"],
            "platform": hs["platform"],
            "topic": hs["topic"],
            "run_id": hs.get("run_id", ""),
        }

    # Update memory
    memory["hooks_used"] = sorted(new_hooks)
    memory["techniques_used"] = new_techniques
    memory["themes_covered"] = sorted(new_themes)
    memory["quality_history"] = quality_history
    memory["best_performers"] = best_performers
    memory["learning_iterations"] = iteration
    memory["last_generated"] = now_iso()
    memory["recommendations"] = [
        {
            "iteration": iteration,
            "date": today_str(),
            "recommendations": [
                {"priority": r["priority"], "action": r["action"]}
                for r in recommendations
            ],
        }
    ]

    return memory


def save_content_memory(memory: dict):
    """Persist content memory to disk."""
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    path = ANALYTICS_DIR / "content-memory.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)
    print(f"  ? Content memory saved: {path}")


def save_strategy_brief(brief: str):
    """Save the strategy brief to the Content-Factory output."""
    briefs_dir = FACTORY_DIR / "output" / "reports"
    briefs_dir.mkdir(parents=True, exist_ok=True)
    path = briefs_dir / f"strategy-brief-{today_str()}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(brief)
    print(f"  ? Strategy brief saved: {path}")


# ── Main Loop ────────────────────────────────────────────────────────────

def run_learning_cycle() -> dict:
    """Execute the complete Content Factory Learning Loop.

    Returns:
        Dict with analysis results, recommendations, and memory state.
    """
    print(f"\n{'#'*60}")
    print("# CONTENT FACTORY — LEARNING LOOP")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    # Step 1: Gather data
    print("1. Gathering data...")
    memory = read_content_memory()
    pipeline_records = read_pipeline_outputs()
    publishing_logs = read_publishing_logs()
    kpi_history = read_kpi_history()

    print(f"   - Pipeline records: {len(pipeline_records)}")
    print(f"   - Publishing logs: {len(publishing_logs)}")
    print(f"   - KPI days tracked: {len(kpi_history)}")
    print(f"   - Learning iterations so far: {memory.get('learning_iterations', 0)}")

    # Step 2: Analyze
    print("\n2. Analyzing performance...")
    quality = analyze_quality_trends(pipeline_records)
    platforms = analyze_platform_performance(publishing_logs)
    hooks = analyze_hook_patterns(pipeline_records)

    print(f"   - Avg quality score: {quality['average_score']}/10")
    print(f"   - Quality trend: {quality['trend']}")
    print(f"   - Best platform: {quality['best_platform'] or 'N/A'}")
    if quality.get("platform_averages"):
        for plat, avg in quality["platform_averages"].items():
            print(f"     {plat}: {avg}/10")

    # Step 3: Generate recommendations
    print("\n3. Generating recommendations...")
    recommendations = generate_recommendations(quality, platforms, hooks, memory)
    for r in recommendations:
        print(f"   [{r['priority'].upper()}] {r['action']}")

    # Step 4: Update memory
    print("\n4. Updating content memory...")
    updated_memory = update_content_memory(
        memory, pipeline_records, quality, recommendations
    )
    save_content_memory(updated_memory)

    # Step 5: Generate strategy brief
    print("\n5. Generating strategy brief...")
    brief = generate_strategy_brief(recommendations, quality, updated_memory)
    save_strategy_brief(brief)
    print()

    # Step 6: Print brief preview
    print(f"{'='*60}")
    print("STRATEGY BRIEF PREVIEW")
    print(f"{'='*60}")
    print(brief)
    print()

    return {
        "status": "completed",
        "iteration": updated_memory["learning_iterations"],
        "timestamp": now_iso(),
        "quality": quality,
        "platforms": platforms,
        "hooks": hooks,
        "recommendations": recommendations,
    }


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Content Factory — Learning Loop"
    )
    parser.add_argument("--report", action="store_true",
                        help="Generate report only (no memory update)")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    if args.report:
        memory = read_content_memory()
        pipeline_records = read_pipeline_outputs()
        quality = analyze_quality_trends(pipeline_records)
        platforms = analyze_platform_performance(read_publishing_logs())
        hooks = analyze_hook_patterns(pipeline_records)
        recommendations = generate_recommendations(quality, platforms, hooks, memory)
        brief = generate_strategy_brief(recommendations, quality, memory)

        if args.json:
            print(json.dumps({
                "quality": quality,
                "platforms": platforms,
                "hooks": hooks,
                "recommendations": recommendations,
                "brief": brief,
            }, indent=2, default=str))
        else:
            print(brief)
        sys.exit(0)

    result = run_learning_cycle()

    if args.json:
        print(json.dumps(result, indent=2, default=str))
