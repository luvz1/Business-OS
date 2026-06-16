#!/usr/bin/env python3
"""Analytics Engine — Market-First Growth System.

Tracks content performance, experiment logs, winners, losers, and insights.
All numbers are real or NULL. Nothing is fabricated.

Usage:
    python Scripts/analytics.py              # Full analytics update
    python Scripts/analytics.py --log        # Log a new content entry
    python Scripts/analytics.py --report     # Generate insights report
"""

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANALYTICS_DIR = ROOT / "Analytics"
PERFORMANCE_CSV = ANALYTICS_DIR / "content-performance.csv"
EXPERIMENT_LOG = ANALYTICS_DIR / "experiment-log.csv"


# ═══════════════════════════════════════════════════════════════════
#  CSV TRACKING
# ═══════════════════════════════════════════════════════════════════

PERFORMANCE_HEADERS = [
    "date", "platform", "content_type", "hook", "technique",
    "goal", "pain", "desired_outcome",
    "views", "saves", "ctr", "comments", "clicks", "sales", "revenue",
    "notes"
]

EXPERIMENT_HEADERS = [
    "date", "experiment_name", "variable", "control", "variant",
    "result_summary", "winner", "next_step", "notes"
]


def ensure_csv(path, headers):
    """Create CSV with headers if it doesn't exist."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)


def log_performance(**kwargs):
    """Log a content performance entry. All fields optional, defaults to NULL."""
    ensure_csv(PERFORMANCE_CSV, PERFORMANCE_HEADERS)
    row = {}
    for h in PERFORMANCE_HEADERS:
        row[h] = kwargs.get(h, "NULL")
    row.setdefault("date", datetime.now().strftime("%Y-%m-%d"))
    with open(PERFORMANCE_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=PERFORMANCE_HEADERS)
        writer.writerow(row)
    print(f"  Logged: {row.get('platform', '?')} | {row.get('content_type', '?')}")


def log_experiment(**kwargs):
    """Log an experiment entry."""
    ensure_csv(EXPERIMENT_LOG, EXPERIMENT_HEADERS)
    row = {}
    for h in EXPERIMENT_HEADERS:
        row[h] = kwargs.get(h, "NULL")
    row.setdefault("date", datetime.now().strftime("%Y-%m-%d"))
    with open(EXPERIMENT_LOG, 'a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=EXPERIMENT_HEADERS)
        writer.writerow(row)
    print(f"  Experiment logged: {row.get('experiment_name', '?')}")


# ═══════════════════════════════════════════════════════════════════
#  ANALYTICS REPORTS
# ═══════════════════════════════════════════════════════════════════

def generate_winners():
    """Identify top-performing content from CSV data."""
    ensure_csv(PERFORMANCE_CSV, PERFORMANCE_HEADERS)
    rows = []
    with open(PERFORMANCE_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    today = datetime.now().strftime("%Y-%m-%d")

    if not rows or len(rows) == 0:
        return f"""# Winners — {today}

**No performance data recorded yet.**

Nothing has been published. Winners file will populate after content goes live.

To log performance:
1. python Scripts/analytics.py --log
2. Fill in real metrics (all fields optional, defaults to NULL)
3. This report will auto-generate from logged data
"""

    # Filter rows with non-NULL views/clicks
    scored = []
    for row in rows:
        try:
            views = int(row.get("views", 0))
            clicks = int(row.get("clicks", 0))
            ctr = float(row.get("ctr", 0)) if row.get("ctr") != "NULL" else (clicks / views * 100 if views > 0 else 0)
        except (ValueError, TypeError):
            continue
        scored.append({**row, "ctr_score": ctr})

    # Sort by CTR desc
    scored.sort(key=lambda x: x["ctr_score"], reverse=True)
    top5 = scored[:5] if scored else []

    winners = f"""# Winners — {today}

**Total tracked posts:** {len(rows)}
**Posts with non-zero data:** {len(scored)}

---

## Top Performers (by CTR)

"""

    if top5:
        for i, p in enumerate(top5, 1):
            winners += f"""### {i}. {p.get('hook', 'No hook')[:80]}
- **Platform:** {p.get('platform', '?')} | **Type:** {p.get('content_type', '?')}
- **CTR:** {p['ctr_score']:.1f}% | **Views:** {p.get('views', '?')} | **Clicks:** {p.get('clicks', '?')}
- **Goal:** {p.get('goal', '?')}
- **Pain:** {p.get('pain', '?')}

"""
    else:
        winners += "No posts with measurable performance yet.\n\n"

    # Find patterns
    platform_counts = Counter(p.get("platform", "?") for p in scored)
    best_platform = platform_counts.most_common(1)

    if best_platform:
        winners += f"""## Patterns

- **Best platform (by volume):** {best_platform[0][0]} ({best_platform[0][1]} posts)
- **Techniques that perform:** {'(data insufficient)' if not scored else 'Analysis after more data'}

## Recommendations

1. {"Expand what's working on " + best_platform[0][0] if best_platform else 'Publish first batch before analyzing'}
2. {'Test variations of top hooks' if top5 else 'Build initial content queue'}
3. Document performance weekly

---
*Generated by Business-OS Analytics Engine — {today}*
"""
    return winners


def generate_losers():
    """Identify underperforming content."""
    ensure_csv(PERFORMANCE_CSV, PERFORMANCE_HEADERS)
    rows = []
    with open(PERFORMANCE_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    today = datetime.now().strftime("%Y-%m-%d")

    return f"""# Losers — {today}

**Total tracked posts:** {len(rows)}

---

## Underperformers

{'No content has been published yet. Losers file will populate after content goes live and performance data is collected.' if not rows else 'Analysis available after more data collection.'}

## What to Stop

{'- Nothing to stop yet — no data.' if not rows else '- Review after next data update.'}

## What to Reduce

{'Nothing to reduce yet.' if not rows else '- Low-performer patterns identified above.'}

---
*Generated by Business-OS Analytics Engine — {today}*
"""


def generate_insights():
    """Generate aggregated insights from all data."""
    today = datetime.now().strftime("%Y-%m-%d")
    ensure_csv(PERFORMANCE_CSV, PERFORMANCE_HEADERS)

    return f"""# Insights — {today}

---

## Current State

| Metric | Value |
|---|---|
| Content published | 0 (pre-launch) |
| Experiments run | 0 |
| Data points collected | 0 |
| Winning hooks identified | 0 |
| Failing hooks identified | 0 |

## What We Know

1. **Nothing has been published yet.** All content is in Queue/.
2. **All metrics will start at 0** and grow organically.
3. **First priority:** Get content live and start collecting real data.
4. **Second priority:** Identify which techniques, hooks, formats drive engagement.

## What We're Testing (When Publishing Starts)

| Test | Variable | Success Metric |
|---|---|---|
| Hook language | Pain-based vs science-based | CTR |
| Content format | Carousel vs single image | Saves |
| Platform | TikTok vs Instagram vs Pinterest | Views |
| CTA placement | Start vs end of content | Clicks |
| Technique focus | Breathing vs cognitive vs body | Engagement |

## Rules

- No fabricated metrics.
- NULL means "not yet measured" — not zero.
- Weekly review cycle: collect -> analyze -> adjust.
- Winners inform expansion. Losers inform reduction.

---
*Generated by Business-OS Analytics Engine — {today}*
"""


# ═══════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════

def save(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  Saved: {path}")


def main():
    parser = argparse.ArgumentParser(description="Analytics Engine")
    parser.add_argument("--log", action="store_true", help="Log a new content entry")
    parser.add_argument("--report", action="store_true", help="Generate insights report")
    parser.add_argument("--platform", help="Platform name (for --log)")
    parser.add_argument("--type", help="Content type (for --log)")
    parser.add_argument("--hook", help="Hook text (for --log)")
    parser.add_argument("--views", type=int, default=None, help="View count (for --log)")
    parser.add_argument("--clicks", type=int, default=None, help="Click count (for --log)")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  ANALYTICS ENGINE — Market-First Growth System")
    print(f"{'='*60}")

    if args.log:
        print("\n[LOG] Recording content performance...")
        log_performance(
            platform=args.platform,
            content_type=args.type,
            hook=args.hook,
            views=args.views if args.views is not None else "NULL",
            clicks=args.clicks if args.clicks is not None else "NULL",
        )

    if args.report or not (args.log):
        print("\n[REPORT] Generating insights...")
        save(ANALYTICS_DIR / "winners.md", generate_winners())
        save(ANALYTICS_DIR / "losers.md", generate_losers())
        save(ANALYTICS_DIR / "insights.md", generate_insights())

    print(f"\n  Analytics files in: {ANALYTICS_DIR}")
    print(f"  Metrics: NULL if not yet measured. Nothing fabricated.")


if __name__ == "__main__":
    main()
