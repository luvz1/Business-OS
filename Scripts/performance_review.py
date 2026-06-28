"""Performance Review Agent — Daily self-improvement loop.

Reviews yesterday's performance, identifies gaps, adjusts strategy,
and sends improvement recommendations. Runs as Phase 9.5 after the daily report.
"""
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(r"C:\Users\tnduk\Business-OS")
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
REPORTS_DIR = BUSINESS_DIR / "reports"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
REVIEW_FILE = BUSINESS_DIR / "performance-review.json"

def load_review_state():
    """Load persistent review state."""
    if REVIEW_FILE.exists():
        try:
            return json.loads(REVIEW_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"reviews": [], "total_days_reviewed": 0, "current_streak": 0}

def save_review_state(state):
    REVIEW_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def get_today_data():
    """Collect all metrics from today."""
    today = datetime.now().strftime("%Y-%m-%d")
    data = {"date": today, "revenue": 0.0, "sales": 0, "posts_published": 0, "platforms_used": []}

    # Check revenue tracker
    tracker = BUSINESS_DIR / "revenue-tracker.json"
    if tracker.exists():
        try:
            rev = json.loads(tracker.read_text(encoding="utf-8"))
            data["revenue"] = rev.get("today_revenue", 0)
            data["sales"] = rev.get("today_sales", 0)
        except Exception:
            pass

    # Check post log
    log_file = BUSINESS_DIR / "automation-log.json"
    if log_file.exists():
        try:
            entries = json.loads(log_file.read_text(encoding="utf-8")).get("entries", [])
            today_entries = [e for e in entries if e.get("timestamp", "").startswith(today)]
            data["posts_published"] = len(today_entries)
            platforms = set()
            for e in today_entries:
                p = e.get("platform", "unknown")
                platforms.add(p)
            data["platforms_used"] = list(platforms)
        except Exception:
            pass

    return data

def analyze_performance(today_data, history):
    """Analyze performance vs targets and identify gaps."""
    today = today_data["date"]
    day_num = len(history) + 1
    day_of_challenge = min(max((datetime.now() - datetime(2026, 6, 18)).days + 1, 1), 7)
    daily_target = 500 / 7
    cumulative_target = daily_target * day_of_challenge

    total_revenue = sum(h.get("revenue", 0) for h in history) + today_data["revenue"]

    analysis = {
        "date": today,
        "day_of_challenge": day_of_challenge,
        "revenue_today": today_data["revenue"],
        "revenue_total": total_revenue,
        "target_today": daily_target,
        "target_cumulative": cumulative_target,
        "posts_published": today_data["posts_published"],
        "platforms_active": today_data["platforms_used"],
        "pacing": "ON_TRACK" if total_revenue >= cumulative_target else "BEHIND",
        "revenue_gap": cumulative_target - total_revenue,
        "gaps": [],
        "recommendations": [],
        "score": 0,
    }

    # Scoring (0-100)
    rev_score = min(100, (total_revenue / cumulative_target * 100)) if cumulative_target > 0 else 0
    post_score = min(100, today_data["posts_published"] * 25)  # 4+ posts = 100
    platform_score = min(100, len(today_data["platforms_used"]) * 16)  # 6+ platforms = 100
    analysis["score"] = int((rev_score * 0.5) + (post_score * 0.3) + (platform_score * 0.2))

    # Identify gaps
    if today_data["revenue"] <= 0 and day_of_challenge > 1:
        analysis["gaps"].append({
            "severity": "CRITICAL",
            "area": "revenue",
            "finding": "No sales after day 1. Product page or pricing may need attention."
        })

    if today_data["posts_published"] == 0:
        analysis["gaps"].append({
            "severity": "CRITICAL",
            "area": "content_distribution",
            "finding": "No content was published today. Publishing pipeline is not running."
        })
    elif today_data["posts_published"] < 4:
        analysis["gaps"].append({
            "severity": "HIGH",
            "area": "content_volume",
            "finding": f"Only {today_data['posts_published']} posts published. Target is 4+ per day."
        })

    if len(today_data["platforms_used"]) < 3 and today_data["posts_published"] > 0:
        analysis["gaps"].append({
            "severity": "MEDIUM",
            "area": "platform_diversification",
            "finding": f"Only using {len(today_data['platforms_used'])} platforms. Target: 6+ platforms."
        })

    # Generate recommendations
    if "revenue" in [g["area"] for g in analysis["gaps"]]:
        analysis["recommendations"].append({
            "priority": "HIGH",
            "action": "Check Gumroad page — ensure price, description, and images are optimized",
            "expected_impact": "Direct revenue improvement",
        })

    if "content_distribution" in [g["area"] for g in analysis["gaps"]]:
        analysis["recommendations"].append({
            "priority": "HIGH",
            "action": "Run WoopSocial posting immediately to get first content live",
            "expected_impact": "First content published, starting the flywheel",
        })

    if "content_volume" in [g["area"] for g in analysis["gaps"]]:
        analysis["recommendations"].append({
            "priority": "MEDIUM",
            "action": "Generate more content types — mix of educational, relatable, and soft-promotional posts",
            "expected_impact": "Higher reach and engagement",
        })

    # General improvement recommendations (always include)
    analysis["recommendations"].append({
        "priority": "LOW",
        "action": "Research top-performing anxiety content on TikTok/IG for hook inspiration",
        "expected_impact": "Improved content performance",
    })
    analysis["recommendations"].append({
        "priority": "LOW",
        "action": "Check if any Reddit threads in r/Anxiety have questions we can answer",
        "expected_impact": "Free targeted traffic",
    })

    return analysis

def generate_strategy_adjustment(analysis):
    """Generate next-day strategy adjustment based on performance."""
    adjustments = []
    daily_target = 500 / 7  # $71.43/day

    if analysis["score"] < 30:
        adjustments.append("🚨 FULL RESET NEEDED: Focus entirely on getting first post published and first sale.")
    elif analysis["score"] < 50:
        adjustments.append("⚠️ IMPROVEMENT NEEDED: publishing pipeline must be the #1 priority tomorrow.")
    elif analysis["score"] < 75:
        adjustments.append("📈 OPTIMIZATION MODE: Core pipeline is working. Focus on increasing volume and platform count.")
    else:
        adjustments.append("🏆 MAINTAIN: Great execution. Focus on consistency and explore new content angles.")

    # Specific strategic adjustments
    rev_gap = analysis["revenue_gap"]
    if rev_gap > 0:
        days_left = 7 - analysis["day_of_challenge"]
        if days_left > 0:
            needed_per_day = (rev_gap + daily_target) / max(days_left, 1)
            adjustments.append(f"📊 You need ~${needed_per_day:.0f}/day for the remaining {days_left} days to hit $500 target.")

    if analysis["posts_published"] == 0:
        adjustments.append("🎯 TOMORROW PRIORITY: Run distribution immediately. A day with zero posts is a day with zero growth.")

    return adjustments

def build_review_report(analysis, adjustments):
    """Build a structured markdown review report."""
    today = datetime.now().strftime("%Y-%m-%d")
    lines = []
    lines.append(f"# Performance Review — {today}")
    lines.append("")
    lines.append(f"**Score:** {analysis['score']}/100")
    lines.append(f"**Pacing:** {analysis['pacing']}")
    lines.append(f"**Day:** {analysis['day_of_challenge']}/7 of challenge")
    lines.append("")
    lines.append("## 📊 Metrics")
    lines.append(f"| Metric | Value | Target | Status |")
    lines.append(f"|--------|-------|--------|--------|")
    lines.append(f"| Today's Revenue | ${analysis['revenue_today']:.2f} | ${analysis['target_today']:.0f} | {'✅' if analysis['revenue_today']>=analysis['target_today'] else '❌'} |")
    lines.append(f"| Total Revenue | ${analysis['revenue_total']:.2f} | ${analysis['target_cumulative']:.0f} | {'✅' if analysis['revenue_total']>=analysis['target_cumulative'] else '❌'} |")
    lines.append(f"| Posts Published | {analysis['posts_published']} | 4+ | {'✅' if analysis['posts_published']>=4 else '❌'} |")
    lines.append(f"| Platforms Active | {len(analysis['platforms_active'])} | 6+ | {'✅' if len(analysis['platforms_active'])>=6 else '❌'} |")
    lines.append("")
    lines.append("## 🚨 Gaps Identified")
    if analysis["gaps"]:
        for gap in analysis["gaps"]:
            icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡"}.get(gap["severity"], "⚪")
            lines.append(f"- {icon} **[{gap['severity']}] {gap['area']}:** {gap['finding']}")
    else:
        lines.append("- No critical gaps identified. Great work!")
    lines.append("")
    lines.append("## 💡 Recommendations")
    for rec in analysis["recommendations"]:
        icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}.get(rec["priority"], "⚪")
        lines.append(f"- {icon} **[{rec['priority']}] {rec['action']}** — {rec['expected_impact']}")
    lines.append("")
    lines.append("## 🎯 Strategy Adjustments")
    for adj in adjustments:
        lines.append(f"- {adj}")
    lines.append("")
    if analysis["score"] < 50:
        lines.append("**⚠️ NOTE:** Performance is below threshold. Consider pausing and fixing core pipeline before full automation attempts.")

    return "\n".join(lines)

def run_review():
    """Main review function."""
    print("=" * 60)
    print("  PERFORMANCE REVIEW AGENT")
    print("  Self-Improvement Loop")
    print("=" * 60)

    state = load_review_state()
    history = state.get("reviews", [])
    today_data = get_today_data()

    print(f"\n  Analyzing {today_data['date']}...")
    print(f"  Revenue: ${today_data['revenue']:.2f}")
    print(f"  Posts: {today_data['posts_published']}")

    analysis = analyze_performance(today_data, history)
    adjustments = generate_strategy_adjustment(analysis)
    report = build_review_report(analysis, adjustments)

    # Save review
    today_dir = QUEUE_DIR / f"day-{datetime.now().strftime('%Y-%m-%d')}"
    today_dir.mkdir(parents=True, exist_ok=True)
    review_path = today_dir / "performance-review.md"
    review_path.write_text(report, encoding="utf-8")

    # Update state
    state["reviews"].append(analysis)
    state["total_days_reviewed"] += 1
    if analysis["score"] >= 50:
        state["current_streak"] = state.get("current_streak", 0) + 1
    else:
        state["current_streak"] = 0
    save_review_state(state)

    print(f"\n  Score: {analysis['score']}/100")
    print(f"  Pacing: {analysis['pacing']}")
    print(f"  Gaps found: {len(analysis['gaps'])}")
    print(f"  Recommendations: {len(analysis['recommendations'])}")
    print(f"  Streak: {state['current_streak']} days")
    print(f"\n  Review saved: {review_path}")
    print("=" * 60)

    return analysis, report


if __name__ == "__main__":
    run_review()
