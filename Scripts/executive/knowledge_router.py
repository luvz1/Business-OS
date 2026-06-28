#!/usr/bin/env python3
"""
Knowledge Router — Master Intelligence Distribution Engine.
Runs after Master Intelligence (06:20). Reads structured intel and generates
department-specific intelligence briefs for every department.

Each department receives only the data relevant to their function,
formatted for their specific workflows.

Usage:
    python Scripts/executive/knowledge_router.py                    # Route all briefs
    python Scripts/executive/knowledge_router.py --department ceo    # Single department
    python Scripts/executive/knowledge_router.py --list              # List available briefs
    python Scripts/executive/knowledge_router.py --status            # Check routing status
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
INTELLIGENCE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "intelligence"
ROUTED_DIR = INTELLIGENCE_DIR / "routed"
AGENTS_DIR = ROOT / "Agents"
ANALYTICS_DIR = ROOT / "Analytics"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"


def log(message: str, level: str = "INFO"):
    """Log routing activity."""
    print(f"  [{level}] {message}")


def load_latest_intel() -> dict | None:
    """Load the latest structured intelligence data."""
    # Try dated JSON first
    today = datetime.now().strftime("%Y-%m-%d")
    dated_path = INTELLIGENCE_DIR / f"intel-{today}.json"
    if dated_path.exists():
        try:
            data = json.loads(dated_path.read_text(encoding="utf-8"))
            log(f"Loaded intel from {dated_path.name}")
            return data
        except (json.JSONDecodeError, Exception) as e:
            log(f"Failed to parse {dated_path.name}: {e}", "WARN")

    # Fallback to latest-intel.json
    latest_path = INTELLIGENCE_DIR / "latest-intel.json"
    if latest_path.exists():
        try:
            data = json.loads(latest_path.read_text(encoding="utf-8"))
            log(f"Loaded intel from latest-intel.json")
            return data
        except (json.JSONDecodeError, Exception) as e:
            log(f"Failed to parse latest-intel.json: {e}", "WARN")

    log("No intelligence data found. Run Master Intelligence first.", "FAIL")
    return None


def get_latest_ceo_brief() -> str | None:
    """Read the latest CEO brief text for reference."""
    today = datetime.now().strftime("%Y-%m-%d")
    brief_path = INTELLIGENCE_DIR / f"ceo-brief-{today}.md"
    if brief_path.exists():
        return brief_path.read_text(encoding="utf-8")
    # Try yesterday
    from datetime import timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    brief_path = INTELLIGENCE_DIR / f"ceo-brief-{yesterday}.md"
    if brief_path.exists():
        return brief_path.read_text(encoding="utf-8")
    return None


def get_recent_posting_insights() -> list[dict]:
    """Read recent posting logs for platform-specific metrics."""
    log_dir = ANALYTICS_DIR / "posting-logs"
    if not log_dir.exists():
        return []

    today = datetime.now().strftime("%Y-%m-%d")
    from datetime import timedelta

    entries = []
    for i in range(3):  # Last 3 days
        d = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        for prefix in ["post-log", "daily-post"]:
            lf = log_dir / f"{prefix}-{d}.jsonl"
            if lf.exists():
                for line in lf.read_text(encoding="utf-8").strip().split("\n"):
                    if line.strip():
                        try:
                            entries.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
    return entries


def write_brief(department: str, content: str):
    """Write a department brief to the routed directory."""
    ROUTED_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    brief_path = ROUTED_DIR / f"{department.lower().replace(' ', '-')}-brief-{today}.md"
    brief_path.write_text(content, encoding="utf-8")
    log(f"{department} brief written to {brief_path.relative_to(ROOT)}")


# ─── Department Brief Generators ──────────────────────────────────


def generate_ceo_brief(intel: dict, posting_insights: list[dict]) -> str:
    """CEO Brief — full system overview, strategic flags, revenue, priorities."""
    s = intel.get("summary", {})
    depts = intel.get("departments", {})
    insights = intel.get("insights", [])
    revenue_data = None
    # Try to find revenue data
    for stream_name, stream_data in depts.items():
        if stream_name.startswith("Finance"):
            revenue_data = stream_data.get("metrics", None)
            break

    lines = []
    lines.append("# 📋 CEO Brief — Daily Executive Intelligence")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    lines.append("## System Overview")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Total Agents | {s.get('total_agents', 0)} |")
    lines.append(f"| Fully Documented | {s.get('complete_agents', 0)} |")
    lines.append(f"| Queue Days | {s.get('queue_days', 0)} |")
    lines.append(f"| Queue Items | {s.get('queue_items', 0)} |")
    lines.append(f"| Posts Today | {s.get('posts_today', 0)} |")
    lines.append(f"| Posts Succeeded | {s.get('posts_success', 0)} |")
    lines.append(f"| Posts Failed | {s.get('posts_failed', 0)} |")
    lines.append(f"| Revenue Streams | {s.get('revenue_streams', 0)} |")
    lines.append(f"| Tracked Revenue | ${s.get('tracked_revenue', 0):.2f} |")
    lines.append(f"| Tracked Sales | {s.get('tracked_sales', 0)} |")
    lines.append(f"| MCP Health | {s.get('mcp_health', 'unchecked')} |")
    lines.append("")

    if insights:
        valid_insights = [i for i in insights if isinstance(i, dict) and i.get("message")]
        if valid_insights:
            lines.append("## Key Intelligence")
            lines.append("")
            for ins in valid_insights:
                icon = {"good": "✅", "warning": "⚠️", "critical": "🚨", "info": "ℹ️"}.get(
                    ins.get("severity", "info"), "ℹ️"
                )
                lines.append(f"- {icon} {ins.get('message', '')}")
            lines.append("")

    lines.append("## Department Status")
    lines.append("")
    lines.append("| Department | Agents | Status |")
    lines.append("|---|---|---|")
    for dept_name, dept_data in depts.items():
        agent_count = len(dept_data.get("agents", []))
        if agent_count > 0:
            status = "🟢 Active"
            lines.append(f"| {dept_name} | {agent_count} | {status} |")
    lines.append("")

    # Publishing performance
    pub_metrics = {}
    for dept_name, dept_data in depts.items():
        if dept_name == "Publishing":
            pub_metrics = dept_data.get("metrics", {})
            break
    if pub_metrics:
        lines.append("## Publishing Performance")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|---|---|")
        lines.append(f"| Total Posts | {pub_metrics.get('total_posts', 0)} |")
        lines.append(f"| Successes | {pub_metrics.get('successes', 0)} |")
        lines.append(f"| Failures | {pub_metrics.get('failures', 0)} |")
        if pub_metrics.get("total_posts", 0) > 0:
            rate = pub_metrics.get("successes", 0) / max(pub_metrics["total_posts"], 1) * 100
            lines.append(f"| Success Rate | {rate:.0f}% |")
        lines.append("")

    lines.append("## Today's Priorities")
    lines.append("")
    lines.append("1. Execute publishing cycles at 12:00, 15:00, 18:00, 21:00")
    if s.get("queue_items", 0) == 0:
        lines.append("2. ⚠️ Generate new queue content — queue is empty")
    if s.get("posts_failed", 0) > 0:
        lines.append(f"3. 🔧 Review posting failures — {s.get('posts_failed', 0)} posts failed")
    lines.append("")
    lines.append("---")
    lines.append(f"*End of Brief — {datetime.now().strftime('%H:%M UTC')}*")

    return "\n".join(lines)


def generate_coo_brief(intel: dict, posting_insights: list[dict]) -> str:
    """COO Brief — operations status, system health, bottlenecks, failure analysis."""
    s = intel.get("summary", {})
    insights = intel.get("insights", [])

    lines = []
    lines.append("# ⚙️ COO Brief — Operations & System Health")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    lines.append("## System Health")
    lines.append("")
    lines.append("| Indicator | Status |")
    lines.append("|---|---|")
    lines.append(f"| Content Queue | {'✅ Active' if s.get('queue_days',0) > 0 else '⚠️ Empty'} |")
    lines.append(f"| Publishing Pipeline | {'⚠️ Has failures' if s.get('posts_failed',0) > 0 else '✅ Healthy'} |")
    lines.append(f"| Agent Documentation | {'✅ Complete' if s.get('complete_agents',0) == s.get('total_agents',0) else '⚠️ Incomplete'} |")
    lines.append(f"| MCP Servers | {s.get('mcp_health', '⚠️ Unknown')} |")
    lines.append("")

    # Failure analysis from posting insights
    failures = [e for e in posting_insights if e.get("status") == "failed"]
    if failures:
        lines.append("## Recent Failures")
        lines.append("")
        lines.append(f"**{len(failures)} failures in last 3 days**")
        lines.append("")
        lines.append("| Platform | Error | Time |")
        lines.append("|---|---|---|")
        for f in failures[-10:]:
            plat = f.get("platform", "?")
            err = f.get("error", f.get("detail", "No detail"))[:80]
            ts = f.get("timestamp", "")[11:19]
            lines.append(f"| {plat} | {err} | {ts} |")
        lines.append("")

        # Group by platform
        platforms = {}
        for f in failures:
            p = f.get("platform", "unknown")
            platforms[p] = platforms.get(p, 0) + 1
        lines.append("### Failure Count by Platform")
        lines.append("")
        for p, c in sorted(platforms.items(), key=lambda x: -x[1]):
            lines.append(f"- {p}: {c} failures")
        lines.append("")

    # Queue analysis
    lines.append("## Queue Status")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Days Queued | {s.get('queue_days', 0)} |")
    lines.append(f"| Items Ready | {s.get('queue_items', 0)} |")
    if s.get("queue_items", 0) > 0 and s.get("queue_days", 0) > 0:
        lines.append(f"| Items/Day | {s.get('queue_items',0) // max(s.get('queue_days',0), 1)} |")
    lines.append("")

    # Operational alerts
    lines.append("## Operational Alerts")
    lines.append("")
    alerts = []
    for ins in insights:
        if isinstance(ins, dict):
            sev = ins.get("severity", "")
            msg = ins.get("message", "")
            if sev == "warning":
                alerts.append(f"⚠️ {msg}")
            elif sev == "critical":
                alerts.append(f"🚨 {msg}")
    if alerts:
        for a in alerts:
            lines.append(f"- {a}")
    else:
        lines.append("- No active alerts")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_cso_brief(intel: dict, posting_insights: list[dict]) -> str:
    """CSO Brief — competitive intelligence, market position, strategic opportunities."""
    s = intel.get("summary", {})
    depts = intel.get("departments", {})

    lines = []
    lines.append("# 📊 CSO Brief — Market & Competitive Intelligence")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")

    # Market position from available data
    lines.append("## Market Position")
    lines.append("")
    lines.append("| Dimension | Status |")
    lines.append("|---|---|")
    lines.append(f"| Active Platforms | 3 (TikTok, Pinterest, Instagram) |")
    lines.append(f"| Content Output | {s.get('queue_items',0)} items in queue |")
    lines.append(f"| Publishing Cadence | 4x daily cycles |")
    lines.append(f"| Tracked Revenue | ${s.get('tracked_revenue', 0):.2f} |")
    lines.append("")

    # Platform performance breakdown
    lines.append("## Platform Intelligence")
    lines.append("")
    platform_data = {}
    for e in posting_insights:
        plat = e.get("platform", "unknown")
        if plat not in platform_data:
            platform_data[plat] = {"total": 0, "success": 0, "failed": 0}
        platform_data[plat]["total"] += 1
        if e.get("status") == "success":
            platform_data[plat]["success"] += 1
        elif e.get("status") == "failed":
            platform_data[plat]["failed"] += 1

    if platform_data:
        lines.append("| Platform | Attempts | Success | Failed | Rate |")
        lines.append("|---|---|---|---|---|")
        for plat, data in sorted(platform_data.items()):
            if plat == "System":
                continue
            rate = f"{data['success']/max(data['total'],1)*100:.0f}%" if data['total'] > 0 else "N/A"
            lines.append(f"| {plat} | {data['total']} | {data['success']} | {data['failed']} | {rate} |")
        lines.append("")

    # Department structure
    lines.append("## Organizational Structure")
    lines.append("")
    lines.append("| Department | Agent Count |")
    lines.append("|---|---|")
    for dept_name, dept_data in sorted(depts.items()):
        count = len(dept_data.get("agents", []))
        if count > 0:
            lines.append(f"| {dept_name} | {count} |")
    lines.append("")

    # Strategic recommendations
    lines.append("## Strategic Observations")
    lines.append("")
    lines.append("1. **Platform expansion needed** — 4 of 7 platforms are disabled (Reddit, Quora, Medium, Bluesky)")
    lines.append("2. **Revenue tracking pending** — Gumroad API integration needed for actual sales data")
    lines.append("3. **Content engine missing** — `engine.py` needs to be built for automated content generation")
    lines.append("4. **Lead capture absent** — No lead magnet or email collection system exists")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_product_brief(intel: dict, posting_insights: list[dict]) -> str:
    """Product Brief — customer insights, content gaps, product opportunities."""
    s = intel.get("summary", {})

    lines = []
    lines.append("# 🔍 Product Brief — Customer Insights & Gaps")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")
    lines.append("## Current Product State")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Product | The Calm Mind Blueprint ($19) |")
    lines.append(f"| Content in Pipeline | {s.get('queue_items',0)} items |")
    lines.append(f"| Active Platforms | 3 |")
    lines.append(f"| Revenue Streams | {s.get('revenue_streams', 0)} |")
    lines.append(f"| Tracked Sales | {s.get('tracked_sales', 0)} |")
    lines.append("")

    # Content topics in queue
    lines.append("## Content Topics in Pipeline")
    lines.append("")
    lines.append("Review the latest queue manifest for specific topics being covered.")
    lines.append("Check for gaps between what's being published and what the audience needs.")
    lines.append("")

    # Product recommendations
    lines.append("## Product Recommendations")
    lines.append("")
    lines.append("1. **Build lead magnet** — Free PDF to capture emails and build audience")
    lines.append("2. **Set up email sequence** — Welcome, nurture, and sales sequences")
    lines.append("3. **Consider product expansion** — Companion journal, course, or toolkit upgrade")
    lines.append("4. **Add testimonials** — Collect and display buyer feedback on Gumroad page")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_content_brief(intel: dict, posting_insights: list[dict]) -> str:
    """Content Brief — viral patterns, platform trends, content gaps."""
    s = intel.get("summary", {})

    lines = []
    lines.append("# 📝 Content Brief — Platform Intelligence & Opportunities")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")

    # Content pipeline status
    lines.append("## Content Pipeline Status")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Queue Items | {s.get('queue_items',0)} |")
    lines.append(f"| Queue Days | {s.get('queue_days',0)} |")
    lines.append(f"| Posts Today | {s.get('posts_today',0)} |")
    lines.append(f"| Success Rate | {f'{s.get('posts_success',0)/max(s.get('posts_today',1),1)*100:.0f}%' if s.get('posts_today',0) > 0 else 'N/A'} |")
    lines.append("")

    # Platform performance by content type
    posting_by_platform = {}
    for e in posting_insights:
        plat = e.get("platform", "unknown")
        if plat not in posting_by_platform:
            posting_by_platform[plat] = {"total": 0, "success": 0, "failed": 0}
        posting_by_platform[plat]["total"] += 1
        if e.get("status") == "success":
            posting_by_platform[plat]["success"] += 1
        elif e.get("status") == "failed":
            posting_by_platform[plat]["failed"] += 1

    if posting_by_platform:
        lines.append("## Platform Performance (Last 3 Days)")
        lines.append("")
        lines.append("| Platform | Total | Success | Failed | Rate |")
        lines.append("|---|---|---|---|---|")
        for plat, data in sorted(posting_by_platform.items()):
            if plat == "System":
                continue
            rate = f"{data['success']/max(data['total'],1)*100:.0f}%"
            lines.append(f"| {plat} | {data['total']} | {data['success']} | {data['failed']} | {rate} |")
        lines.append("")

    lines.append("## Content Generation Targets")
    lines.append("")
    lines.append("Per Day, the system needs:")
    lines.append("")
    lines.append("| Platform | Target |")
    lines.append("|---|---|")
    lines.append("| TikTok | 4 posts |")
    lines.append("| Instagram | 4 posts |")
    lines.append("| Pinterest | 4 pins |")
    lines.append("| Reddit | 4 posts |")
    lines.append("| Quora | 4 answers |")
    lines.append("| Medium | 4 articles |")
    lines.append("| Bluesky | 4 posts |")
    lines.append("")
    lines.append("Total: **28 platform-native assets daily**")
    lines.append("")

    lines.append("## Content Priorities")
    lines.append("")
    lines.append("1. **Queue is running low** — generate next batch if < 2 days remain")
    lines.append("2. **Focus on education content** (40% of mix) — high-value, evergreen")
    lines.append("3. **Include discovery content** (30%) — hooks that drive profile visits")
    lines.append("4. **Add product mentions** (10%) — direct CTAs to Gumroad")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_marketing_brief(intel: dict, posting_insights: list[dict]) -> str:
    """Marketing Brief — campaign performance, audience engagement, funnel metrics."""
    s = intel.get("summary", {})

    lines = []
    lines.append("# 📢 Marketing Brief — Campaign & Funnel Intelligence")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")

    lines.append("## Funnel Status")
    lines.append("")
    lines.append("| Stage | Status |")
    lines.append("|---|---|")
    lines.append(f"| Content Output | {'✅ Active' if s.get('queue_items',0) > 0 else '⚠️ Empty'} |")
    lines.append(f"| Publishing | {'⚠️ Needs attention' if s.get('posts_failed',0) > 0 else '✅ Running'} |")
    lines.append(f"| Lead Capture | ❌ Not implemented |")
    lines.append(f"| Email Sequences | ❌ Not implemented |")
    lines.append(f"| Sales Tracking | {'✅ Running' if s.get('tracked_sales',0) > 0 else '⚠️ No data'} |")
    lines.append("")

    lines.append("## Audience Reach")
    lines.append("")
    lines.append(f"| Channel | Status |")
    lines.append(f"|---|---|")
    lines.append(f"| TikTok | ✅ Active |")
    lines.append(f"| Instagram | 🟡 Stories only |")
    lines.append(f"| Pinterest | ✅ Active |")
    lines.append(f"| Reddit | ❌ Disabled |")
    lines.append(f"| Quora | ❌ Disabled |")
    lines.append(f"| Medium | ❌ Disabled |")
    lines.append(f"| Bluesky | ❌ Disabled |")
    lines.append("")

    lines.append("## Marketing Priorities")
    lines.append("")
    lines.append("1. **Build lead capture** — highest-impact missing piece")
    lines.append("2. **Launch email sequences** — welcome → nurture → sales")
    lines.append("3. **Enable Reddit + Quora** — high-intent audience platforms")
    lines.append("4. **Create affiliate program** — passive distribution channel")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_finance_brief(intel: dict, posting_insights: list[dict]) -> str:
    """Finance Brief — revenue, costs, budget, ROI tracking."""
    s = intel.get("summary", {})

    lines = []
    lines.append("# 💰 Finance Brief — Revenue & Performance")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")

    lines.append("## Revenue Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Tracked Revenue | ${s.get('tracked_revenue', 0):.2f} |")
    lines.append(f"| Tracked Sales | {s.get('tracked_sales', 0)} |")
    lines.append(f"| Revenue Streams | {s.get('revenue_streams', 0)} configured |")
    lines.append(f"| Product Price | $19.00 |")
    lines.append(f"| Revenue Target | $500 in 7 days ($71.43/day) |")
    lines.append("")

    # Revenue velocity
    _inv = s.get("tracked_revenue", 0)
    lines.append("## Revenue Velocity")
    lines.append("")
    if _inv > 0:
        lines.append(f"- **Per sale:** $19.00")
        lines.append(f"- **Revenue-to-target:** ${_inv:.2f} / $500.00 ({_inv/500*100:.1f}%)")
        lines.append(f"- **Daily needed:** ${71.43:.2f}")
    else:
        lines.append("- **No revenue tracked yet**")
        lines.append("- Gumroad API integration required for real-time sales data")
        lines.append("- Check GUMROAD_API_KEY in .env")
    lines.append("")

    lines.append("## Revenue Streams")
    lines.append("")
    streams = s.get("revenue_streams", 0)
    lines.append(f"- **{streams} streams** defined in Revenue-Streams.md")
    lines.append(f"- **{min(streams, 7)} active** (Product/Service)")
    lines.append(f"- **{max(0, streams-7)} pending** (Affiliate, Community, Mastermind, License)")
    lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


def generate_publishing_brief(intel: dict, posting_insights: list[dict]) -> str:
    """Publishing Brief — platform queue, schedules, posting history."""
    s = intel.get("summary", {})

    lines = []
    lines.append("# 📤 Publishing Brief — Platform Queue & Schedule")
    lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append("")

    lines.append("## Publishing Schedule")
    lines.append("")
    lines.append("| Cycle | Time | Name |")
    lines.append("|---|---|---|")
    lines.append("| 1 | 12:00 | Morning Cycle |")
    lines.append("| 2 | 15:00 | Afternoon Cycle |")
    lines.append("| 3 | 18:00 | Evening Cycle |")
    lines.append("| 4 | 21:00 | Night Cycle |")
    lines.append("")

    lines.append("## Platform Configuration")
    lines.append("")
    lines.append("| Platform | Status | Method |")
    lines.append("|---|---|---|")
    lines.append("| TikTok | ✅ Enabled | WoopSocial API |")
    lines.append("| Instagram | 🟡 Stories Only | WoopSocial API |")
    lines.append("| Pinterest | ✅ Enabled | WoopSocial API |")
    lines.append("| Reddit | ❌ Disabled | Playwright |")
    lines.append("| Quora | ❌ Disabled | Playwright |")
    lines.append("| Medium | ❌ Disabled | Playwright |")
    lines.append("| Bluesky | ❌ Disabled | Playwright |")
    lines.append("")

    # Posting summary from insights
    lines.append("## Queue Status")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Queue Days | {s.get('queue_days',0)} |")
    lines.append(f"| Items Ready | {s.get('queue_items',0)} |")
    lines.append(f"| Posts Today | {s.get('posts_today',0)} |")
    lines.append(f"| Successes | {s.get('posts_success',0)} |")
    lines.append(f"| Failures | {s.get('posts_failed',0)} |")
    lines.append("")

    # Per-platform breakdown
    platform_totals = {}
    for e in posting_insights:
        plat = e.get("platform", "unknown")
        if plat == "System":
            continue
        platform_totals[plat] = platform_totals.get(plat, 0) + 1
    if platform_totals:
        lines.append("## Posts by Platform (Last 3 Days)")
        lines.append("")
        for plat, count in sorted(platform_totals.items(), key=lambda x: -x[1]):
            lines.append(f"- **{plat}**: {count} posts")
        lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")
    return "\n".join(lines)


# ─── Router Engine ────────────────────────────────────────────────


DEPARTMENT_BRIEFS = {
    "ceo": {"name": "CEO", "generator": generate_ceo_brief, "route_to": ["CEO-Agent"]},
    "coo": {"name": "COO", "generator": generate_coo_brief, "route_to": ["COO-Agent", "Operations-Agent"]},
    "cso": {"name": "CSO", "generator": generate_cso_brief, "route_to": ["CSO-Agent", "Strategy-Agent"]},
    "product": {"name": "Product", "generator": generate_product_brief, "route_to": ["Product-Agent", "Product-Builder-Agent"]},
    "content": {"name": "Content", "generator": generate_content_brief, "route_to": ["Content-Agent", "Content-Writing-Agent", "Content-Strategy-Agent"]},
    "marketing": {"name": "Marketing", "generator": generate_marketing_brief, "route_to": ["Marketing-Agent", "Sales-Agent"]},
    "finance": {"name": "Finance", "generator": generate_finance_brief, "route_to": ["Finance-Agent", "Revenue-Agent"]},
    "publishing": {"name": "Publishing", "generator": generate_publishing_brief, "route_to": ["Multi-Platform-Publishing-Agent", "Daily-Report-Agent"]},
}


def route_to_agent_memory(agent_name: str, brief_path: str):
    """Append routing notification to an agent's memory.md."""
    agent_dir = AGENTS_DIR / agent_name
    if not agent_dir.exists():
        log(f"Agent directory not found: {agent_name}", "WARN")
        return False

    memory_file = agent_dir / "memory.md"
    if not memory_file.exists():
        log(f"Memory file not found for {agent_name}", "WARN")
        return False

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    brief_rel = str(Path(brief_path).relative_to(ROOT))
    entry = f"\n| {timestamp} | 📬 Intel brief routed: [{brief_rel}](/{brief_rel}) | intelligence |"

    try:
        with open(memory_file, "a", encoding="utf-8") as f:
            f.write(entry)
        log(f"Routed brief to {agent_name} memory")
        return True
    except Exception as e:
        log(f"Failed to update {agent_name} memory: {e}", "FAIL")
        return False


def route_all_briefs(intel: dict, posting_insights: list[dict]) -> dict:
    """Generate and route all department briefs."""
    ROUTED_DIR.mkdir(parents=True, exist_ok=True)
    results = {}

    for key, dept in DEPARTMENT_BRIEFS.items():
        try:
            content = dept["generator"](intel, posting_insights)
            brief_path = ROUTED_DIR / f"{key}-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
            brief_path.write_text(content, encoding="utf-8")
            results[key] = {"status": "generated", "path": str(brief_path.relative_to(ROOT))}

            # Route to agent memories
            routed_to = []
            for agent in dept["route_to"]:
                if route_to_agent_memory(agent, brief_path):
                    routed_to.append(agent)
            results[key]["routed_to"] = routed_to

            log(f"✅ {dept['name']} brief generated → routed to {len(routed_to)} agents")
        except Exception as e:
            results[key] = {"status": "failed", "error": str(e)}
            log(f"❌ {dept['name']} brief failed: {e}", "FAIL")

    return results


def list_available_briefs():
    """List all generated briefs that exist on disk."""
    ROUTED_DIR.mkdir(parents=True, exist_ok=True)
    briefs = sorted(ROUTED_DIR.glob("*-brief-*.md"), reverse=True)

    print(f"\n  Available Department Briefs ({len(briefs)} total):")
    print(f"  {'='*50}")

    groups = {}
    for b in briefs:
        prefix = b.name.split("-brief-")[0]
        if prefix not in groups:
            groups[prefix] = []
        groups[prefix].append(b)

    for prefix, files in sorted(groups.items()):
        print(f"\n  {prefix.upper()}:")
        for f in files[:5]:
            size = len(f.read_text(encoding="utf-8").split("\n"))
            print(f"    {f.name} ({size} lines)")


def check_routing_status():
    """Check the health of the routing pipeline."""
    print(f"\n  {'='*50}")
    print(f"  KNOWLEDGE ROUTER STATUS")
    print(f"  {'='*50}")

    # Check intel availability
    intel = load_latest_intel()
    if intel:
        print(f"\n  ✅ Master Intelligence data: Available")
        s = intel.get("summary", {})
        print(f"     Agents: {s.get('total_agents',0)} | Queue: {s.get('queue_items',0)} items | Revenue: ${s.get('tracked_revenue',0):.2f}")
    else:
        print(f"\n  ❌ Master Intelligence data: Not found — run Master Intelligence first")

    # Check briefs
    ROUTED_DIR.mkdir(parents=True, exist_ok=True)
    briefs = sorted(ROUTED_DIR.glob("*-brief-*.md"), reverse=True)
    today = datetime.now().strftime("%Y-%m-%d")
    today_briefs = [b for b in briefs if today in b.name]

    print(f"\n  📋 Department Briefs:")
    print(f"     {'='*40}")
    for key, dept in DEPARTMENT_BRIEFS.items():
        existing = [b for b in today_briefs if b.name.startswith(key)]
        status = "✅ Delivered" if existing else "⏳ Pending"
        agents = ", ".join(dept["route_to"])
        print(f"     {status} — {dept['name']:12s} → {agents}")

    print(f"\n     Total today: {len(today_briefs)}/{len(DEPARTMENT_BRIEFS)} briefs delivered")

    # Check agent memory routing
    print(f"\n  🧠 Agent Memory Routing:")
    for key, dept in DEPARTMENT_BRIEFS.items():
        for agent in dept["route_to"]:
            agent_dir = AGENTS_DIR / agent
            mem_file = agent_dir / "memory.md" if agent_dir.exists() else None
            if mem_file and mem_file.exists():
                content = mem_file.read_text(encoding="utf-8")
                has_brief = "intel brief" in content.lower()
                print(f"     {'✅' if has_brief else '⏳'} {agent}")
            else:
                print(f"     ❌ {agent} (directory or memory not found)")

    print()


def main():
    parser = argparse.ArgumentParser(description="Knowledge Router — Intelligence Distribution Engine")
    parser.add_argument("--department", choices=list(DEPARTMENT_BRIEFS.keys()), help="Route a single department brief")
    parser.add_argument("--list", action="store_true", help="List available briefs")
    parser.add_argument("--status", action="store_true", help="Check routing status")
    parser.add_argument("--no-route", action="store_true", help="Generate briefs without routing to agent memory")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  🧠 KNOWLEDGE ROUTER")
    print(f"  Intelligence Distribution Engine")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    if args.list:
        list_available_briefs()
        return

    if args.status:
        check_routing_status()
        return

    # Load intel
    intel = load_latest_intel()
    if not intel:
        print(f"\n  ❌ Cannot route: No intelligence data available.")
        print(f"     Run Master Intelligence first:")
        print(f"     python Scripts/executive/master_intelligence.py")
        sys.exit(1)

    # Get posting insights
    posting_insights = get_recent_posting_insights()
    log(f"Loaded {len(posting_insights)} recent posting events")

    if args.department:
        # Route single department
        dept = DEPARTMENT_BRIEFS[args.department]
        log(f"Routing single department: {dept['name']}")
        content = dept["generator"](intel, posting_insights)
        brief_path = ROUTED_DIR / f"{args.department}-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        ROUTED_DIR.mkdir(parents=True, exist_ok=True)
        brief_path.write_text(content, encoding="utf-8")
        log(f"✅ {dept['name']} brief written")

        if not args.no_route:
            for agent in dept["route_to"]:
                route_to_agent_memory(agent, brief_path)
    else:
        # Route all departments
        log("Routing intelligence to all departments...")
        results = route_all_briefs(intel, posting_insights)

        # Summary
        print(f"\n  {'='*50}")
        print(f"  ROUTING SUMMARY")
        print(f"  {'='*50}")
        generated = sum(1 for r in results.values() if r.get("status") == "generated")
        failed = sum(1 for r in results.values() if r.get("status") == "failed")
        print(f"  ✅ {generated} department briefs generated")
        if failed:
            print(f"  ❌ {failed} briefs failed")
        print(f"  📍 All briefs in Research/intelligence/routed/")
        print(f"  🧠 Agent memories updated with routing references")
        print()


if __name__ == "__main__":
    main()
