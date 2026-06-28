#!/usr/bin/env python3
"""Optimization Engine — Market-First Growth System.

Reads analytics data and produces optimization recommendations.
No fabricated insights. All recommendations are data-driven.

Rules:
- If topic underperforms: reduce frequency
- If topic wins: expand variations
- If CTR low: test new hooks
- If saves high: create more variations
- If clicks high: expand offer angle

Usage:
    python Scripts/optimize.py             # Full optimization
    python Scripts/optimize.py --next      # Generate next actions only
"""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
ANALYTICS_DIR = ROOT / "Analytics"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"

MIN_SAMPLE_SIZE = 30  # Minimum data points before optimization recommendations are valid

# ═══════════════════════════════════════════════════════════════════
#  DATA LOADERS
# ═══════════════════════════════════════════════════════════════════

def load_content_memory():
    """Load the content-memory.json tracking file."""
    path = ANALYTICS_DIR / "content-memory.json"
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def load_performance_csv():
    """Load content-performance.csv and return list of dicts."""
    path = ANALYTICS_DIR / "content-performance.csv"
    rows = []
    if path.exists():
        with open(path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)
    return rows


def load_queue_manifest():
    """Load all queue manifests for content overview."""
    manifests = []
    for d in sorted(QUEUE_DIR.glob("DAY-*")):
        mf = d / "manifest.json"
        if mf.exists():
            try:
                manifests.append(json.loads(mf.read_text(encoding="utf-8")))
            except Exception:
                pass
    return manifests


# ═══════════════════════════════════════════════════════════════════
#  OPTIMIZATION ANALYSIS
# ═══════════════════════════════════════════════════════════════════

def analyze_performance(perf_rows):
    """Analyze performance data and extract patterns.

    Returns dict with winners, losers, and recommendations.
    """
    result = {
        "winning_techniques": [],
        "losing_techniques": [],
        "winning_platforms": [],
        "losing_platforms": [],
        "winning_formats": [],
        "hook_performance": [],
        "recommendations": [],
        "insufficient_data": False,
    }

    if not perf_rows:
        result["recommendations"].append("No performance data yet. Publish first batch then optimize.")
        result["insufficient_data"] = True
        return result

    # Filter for rows with actual data
    scored = []
    for row in perf_rows:
        try:
            views = int(row.get("views", 0))
            clicks = int(row.get("clicks", 0))
            ctr = clicks / views * 100 if views > 0 else 0
            saved = int(row.get("saves", 0))
            comments = int(row.get("comments", 0))
            scored.append({
                **row,
                "ctr": ctr,
                "engagement": saved + comments,
            })
        except (ValueError, TypeError):
            continue

    if not scored:
        result["recommendations"].append("No measurable data yet.")
        result["insufficient_data"] = True
        return result

    # MINIMUM SAMPLE SIZE GATE (Rule 9)
    if len(scored) < MIN_SAMPLE_SIZE:
        result["insufficient_data"] = True
        result["recommendations"].append(
            f"INSUFFICIENT DATA: {len(scored)} data points (minimum {MIN_SAMPLE_SIZE} required). "
            f"Collect more performance metrics before optimization."
        )
        return result

    # Identify winning platforms by avg CTR
    platform_ctr = defaultdict(list)
    for s in scored:
        platform_ctr[s.get("platform", "?")].append(s["ctr"])

    for plat, ctrs in platform_ctr.items():
        avg_ctr = sum(ctrs) / len(ctrs)
        if avg_ctr > 2.0:  # Arbitrary threshold, adjust with real data
            result["winning_platforms"].append(plat)
        elif avg_ctr < 0.5:
            result["losing_platforms"].append(plat)

    # Identify winning hooks (top 3 by CTR)
    scored.sort(key=lambda x: x["ctr"], reverse=True)
    for s in scored[:3]:
        result["hook_performance"].append({
            "hook": s.get("hook", "?")[:60],
            "ctr": round(s["ctr"], 1),
            "platform": s.get("platform", "?"),
        })

    # Generate recommendations
    if result["winning_platforms"]:
        result["recommendations"].append(
            f"EXPAND: {', '.join(result['winning_platforms'])} — above 2% CTR"
        )
    if result["losing_platforms"]:
        result["recommendations"].append(
            f"REDUCE: {', '.join(result['losing_platforms'])} — below 0.5% CTR"
        )

    # Engagement-based recommendations
    high_save = [s for s in scored if int(s.get("saves", 0)) > 10]
    if high_save:
        result["recommendations"].append(
            f"VARIATIONS: Create more content like {high_save[0].get('hook','?')[:40]} — high saves"
        )

    return result


def analyze_coverage(memory):
    """Analyze content coverage and identify gaps."""
    result = {
        "total_techniques": 21,
        "used_techniques": len(memory.get("techniques_used", {})),
        "unused_techniques": [],
        "hooks_tracked": len(memory.get("hooks_used", [])),
        "platform_distribution": memory.get("platforms_used", {}),
    }

    # Identify unused techniques
    # Import STEPS from engine (it's defined there as the 21 techniques)
    try:
        from engine import STEPS
    except ImportError:
        try:
            # Also try via Scripts path
            import sys
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from engine import STEPS
        except ImportError:
            # Fallback: hardcoded minimal list from the verified ebook
            STEPS = [{"name": s.replace("-"," ").title()} for s in [
                "5-4-3-2-1-grounding", "physiological-sighing", "cognitive-defusion",
                "the-worry-window", "the-thought-record", "behavioural-activation",
                "box-breathing", "progressive-muscle-relaxation", "journaling-for-anxiety",
                "the-stop-technique", "decatastrophising", "the-2-minute-rule",
                "sleep-hygiene", "the-rain-technique", "exposure-systematic",
                "values-clarification", "mindful-movement", "nutrition-gut-brain",
                "digital-boundaries", "support-system", "relapse-prevention",
            ]]
    used = set(memory.get("techniques_used", {}).keys())
    result["unused_techniques"] = [s["name"] for s in STEPS if s["name"].lower() not in used]

    return result


# ═══════════════════════════════════════════════════════════════════
#  NEXT ACTIONS
# ═══════════════════════════════════════════════════════════════════

def generate_next_actions(perf, coverage, manifests):
    """Generate prioritized next actions."""
    today = datetime.now().strftime("%Y-%m-%d")

    actions = []
    warnings = []

    # Check if anything has been published
    total_queued = sum(m.get("total_items", 0) for m in manifests)
    actions.append(f"Content in Queue: {total_queued} items across {len(manifests)} days")

    if not perf:
        actions.append("PRIORITY 1: Publish the first content batch to start collecting data.")
        actions.append("PRIORITY 2: After publishing, log performance metrics weekly.")
        warnings.append("No performance data exists yet. All recommendations are pre-launch defaults.")

    # Coverage gaps
    if coverage["unused_techniques"]:
        next_unused = coverage["unused_techniques"][:3]
        actions.append(f"CONTENT GAP: Cover unused techniques: {', '.join(next_unused)}")

    # Performance-based (only if sufficient data)
    if perf and not coverage.get("insufficient_data", False):
        if coverage.get("winning_platforms"):
            actions.append(f"SCALE: Increase frequency on {coverage['winning_platforms'][0]}")
        if coverage.get("losing_platforms"):
            actions.append(f"REDUCE: Decrease or pause {coverage['losing_platforms'][0]}")
    elif perf and coverage.get("insufficient_data", False):
        actions.append("INSUFFICIENT DATA for performance optimization — need 30+ data points.")

    # Next day to generate
    next_day = len(manifests) + 1
    actions.append(f"NEXT: python engine.py --day {next_day}")

    actions_md = f"""# Next Actions — {today}

---

## Priority Actions

"""
    for i, action in enumerate(actions, 1):
        actions_md += f"{i}. {action}\n"

    if warnings:
        actions_md += f"""\n## Warnings

"""
        for w in warnings:
            actions_md += f"- {w}\n"

    actions_md += f"""\n## Weekly Checklist

- [ ] Publish content from Queue/
- [ ] Log performance data: `python Scripts/analytics.py --log`
- [ ] Run optimization: `python Scripts/optimize.py`
- [ ] Generate next content batch
- [ ] Update dashboard

---
*Generated by Business-OS Optimization Engine — {today}*
"""
    return actions_md


# ═══════════════════════════════════════════════════════════════════
#  OPTIMIZATION REPORT
# ═══════════════════════════════════════════════════════════════════

def generate_optimization_report(perf, coverage, next_actions_md):
    """Generate full optimization report."""
    today = datetime.now().strftime("%Y-%m-%d")
    memory = load_content_memory()

    # Queue stats
    manifests = load_queue_manifest()
    total_queued = sum(m.get("total_items", 0) for m in manifests)

    report = f"""# Optimization Report — {today}

---

## Current State

| Metric | Value |
|---|---|
| Content in Queue | {total_queued} items |
| Days generated | {len(manifests)} |
| Techniques covered | {coverage['used_techniques']}/{coverage['total_techniques']} |
| Performance data points | {len(perf)} |
| Hooks tracked | {coverage['hooks_tracked']} |

## Performance Analysis

{'No performance data yet. Publish and collect metrics first.' if not perf else f'''
### Winning Platforms
{chr(10).join(f'- {p}' for p in coverage.get('winning_platforms', ['(none yet)']))}

### Top Hooks
{chr(10).join(f'- [{h["platform"]}] {h["hook"][:60]} (CTR: {h["ctr"]}%)' for h in coverage.get('hook_performance', []))}

### Recommendations
{chr(10).join(f'- {r}' for r in coverage.get('recommendations', []))}
'''}

## Content Coverage

### Areas Covered
- Techniques used: {coverage['used_techniques']}/{coverage['total_techniques']}
- Platform distribution: {json.dumps(coverage['platform_distribution'], indent=2)}

### Unused Techniques (generate next)
{chr(10).join(f'- {t}' for t in coverage['unused_techniques'][:5]) if coverage['unused_techniques'] else '(all covered)'}

## Next Actions

{next_actions_md}

---
*Generated by Business-OS Optimization Engine — {today}*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════

def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  Saved: {path}")


def main():
    parser = argparse.ArgumentParser(description="Optimization Engine")
    parser.add_argument("--next", action="store_true", help="Generate next actions only")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  OPTIMIZATION ENGINE — Market-First Growth System")
    print(f"{'='*60}")

    # Load data
    memory = load_content_memory()
    perf_rows = load_performance_csv()
    manifests = load_queue_manifest()

    print(f"  Queue: {len(manifests)} day packages, {sum(m.get('total_items',0) for m in manifests)} items")
    print(f"  Performance data: {len(perf_rows)} entries")
    print(f"  Techniques covered: {len(memory.get('techniques_used', {}))}/21")

    # Analyze
    perf_analysis = analyze_performance(perf_rows)
    coverage = analyze_coverage(memory)
    # perf_analysis has winning/losing platform data needed for next actions
    # coverage has unused_techniques needed for gap analysis
    next_actions_md = generate_next_actions(perf_rows, {**perf_analysis, **coverage}, manifests)

    if args.next:
        print("\n[NEXT ACTIONS] Generating prioritized next actions...")
        save(ANALYTICS_DIR / "next-actions.md", next_actions_md)
    else:
        # Full report
        print("\n[REPORT] Generating optimization report...")
        report = generate_optimization_report(perf_rows, {**perf_analysis, **coverage}, next_actions_md)
        save(ANALYTICS_DIR / "optimization-report.md", report)

    print(f"\n  Done.")
    print(f"  Nothing fabricated. All recommendations are data-driven or NULL.")


if __name__ == "__main__":
    main()
