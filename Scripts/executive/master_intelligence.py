#!/usr/bin/env python3
"""
Master Intelligence System — The Brain of Business-OS.
Runs at 06:20 daily. Collects ALL agent data, synthesizes intelligence,
distributes insights to all departments.

Usage:
    python Scripts/executive/master_intelligence.py              # Full intelligence cycle
    python Scripts/executive/master_intelligence.py --quick      # Quick status check
    python Scripts/executive/master_intelligence.py --brief      # Generate CEO brief only
    python Scripts/executive/master_intelligence.py --daemon     # Run as 24/7 background daemon
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ANALYTICS_DIR = ROOT / "Analytics"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
AGENTS_DIR = ROOT / "Agents"
MCP_DIR = ROOT / "MCP"
LOG_DIR = ANALYTICS_DIR / "master-intel"
INTELLIGENCE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "intelligence"

IS_DAEMON_RUNNING = False  # global flag


def log_intel(entry: dict, subdir: str = ""):
    """Write a structured intelligence log entry."""
    target = LOG_DIR
    if subdir:
        target = LOG_DIR / subdir
    target.mkdir(parents=True, exist_ok=True)
    entry["timestamp"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_file = target / f"intel-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def stage(msg: str):
    """Print a stage marker."""
    print(f"\n  ┌─ {msg}")
    print(f"  └{'─' * (len(msg) + 2)}")


def collect_posting_logs() -> dict:
    """Read yesterday's posting logs and summarize."""
    stage("Collecting Posting Logs...")
    log_dir = ANALYTICS_DIR / "posting-logs"
    if not log_dir.exists():
        return {"status": "no_data", "total": 0, "platforms": {}}

    today = datetime.now().strftime("%Y-%m-%d")
    yesterday_file = log_dir / f"post-log-{today}.jsonl"
    # Also try yesterday's date
    from datetime import timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    yesterday_file2 = log_dir / f"post-log-{yesterday}.jsonl"

    platforms = {}
    total = 0
    successes = 0
    failures = 0

    for lf in [yesterday_file, yesterday_file2]:
        if lf.exists():
            for line in lf.read_text(encoding="utf-8").strip().split("\n"):
                if not line.strip():
                    continue
                try:
                    entry = json.loads(line)
                    plat = entry.get("platform", "unknown")
                    status = entry.get("status", "unknown")
                    if plat not in platforms:
                        platforms[plat] = {"attempts": 0, "success": 0, "failed": 0}
                    platforms[plat]["attempts"] += 1
                    if status == "success":
                        platforms[plat]["success"] += 1
                        successes += 1
                    elif status == "failed":
                        platforms[plat]["failed"] += 1
                        failures += 1
                    total += 1
                except json.JSONDecodeError:
                    continue

    return {
        "status": "collected",
        "total": total,
        "successes": successes,
        "failures": failures,
        "platforms": platforms,
    }


def collect_monitoring_logs() -> dict:
    """Read monitoring logs for recent comments/feedback."""
    stage("Collecting Monitoring Logs...")
    monitor_dir = ANALYTICS_DIR / "monitoring"
    if not monitor_dir.exists():
        return {"status": "no_data", "events": 0}

    today = datetime.now().strftime("%Y-%m-%d")
    logs = sorted(monitor_dir.glob("*.jsonl"), reverse=True)[:5]
    events = []
    event_count = 0

    for lf in logs:
        for line in lf.read_text(encoding="utf-8").strip().split("\n"):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                events.append(entry)
                event_count += 1
            except json.JSONDecodeError:
                continue

    return {"status": "collected", "events": event_count, "recent": events[-20:] if events else []}


def collect_queue_status() -> dict:
    """Check current queue state."""
    stage("Collecting Queue Status...")
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name, reverse=True,
    )

    if not day_dirs:
        return {"status": "empty", "days": 0}

    latest = day_dirs[0]
    manifest = {}
    mf_path = latest / "manifest.json"
    if mf_path.exists():
        manifest = json.loads(mf_path.read_text(encoding="utf-8"))

    return {
        "status": "active",
        "days": len(day_dirs),
        "latest_day": latest.name,
        "total_items": manifest.get("total_items", 0),
        "topics": manifest.get("steps_covered", []),
    }


def collect_agent_health() -> dict:
    """Check how many agents are documented vs missing."""
    stage("Checking Agent Health...")
    EXCLUDED = {"Shared", "_Templates", "_Archived"}
    agent_dirs = sorted(
        [d for d in AGENTS_DIR.glob("*") if d.is_dir() and d.name not in EXCLUDED and not d.name.startswith("_")],
        key=lambda d: d.name,
    )

    total = len(agent_dirs)
    complete = 0
    missing_docs = []
    for d in agent_dirs:
        files = ["role.md", "goals.md", "memory.md", "tools.md", "workflows.md"]
        present = all((d / f).exists() for f in files)
        missing = [f for f in files if not (d / f).exists()]
        if present:
            complete += 1
        else:
            missing_docs.append({"agent": d.name, "missing": missing})

    return {
        "total": total,
        "complete": complete,
        "incomplete": total - complete,
        "incomplete_list": missing_docs[:5],
    }


def collect_revenue_intel() -> dict:
    """Collect revenue data from the Revenue Tracker feed."""
    stage("Collecting Revenue Intelligence...")

    # Read the Revenue Tracker feed if it exists
    revenue_feed = INTELLIGENCE_DIR / "revenue-feed.json"
    revenue_dashboard = ANALYTICS_DIR / "revenue" / "latest-revenue.json"

    feed_data = None
    if revenue_feed.exists():
        try:
            feed_data = json.loads(revenue_feed.read_text(encoding="utf-8"))
            print(f"    • Revenue feed: ${feed_data.get('tracked_revenue', 0):.2f} total, {feed_data.get('tracked_sales', 0)} sales")
        except (json.JSONDecodeError, Exception) as e:
            print(f"    • Revenue feed read error: {e}")
            feed_data = None

    # Deeper dashboard data if available
    dashboard_data = None
    if revenue_dashboard.exists():
        try:
            dashboard_data = json.loads(revenue_dashboard.read_text(encoding="utf-8"))
            print(f"    • Revenue dashboard: ${dashboard_data.get('metrics', {}).get('week_revenue', 0):.2f} this week, ${dashboard_data.get('metrics', {}).get('month_revenue', 0):.2f} this month")
        except (json.JSONDecodeError, Exception) as e:
            print(f"    • Revenue dashboard read error: {e}")
            dashboard_data = None

    # Read revenue streams from stack docs for context
    revenue_file = ROOT / "Stack" / "Revenue-Streams.md"
    streams = []
    if revenue_file.exists():
        text = revenue_file.read_text(encoding="utf-8")
        for line in text.split("\n"):
            if line.startswith("|") and "Active" in line and "|" in line[1:]:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 3:
                    streams.append(parts[1] if parts[1] else parts[2])

    result = {
        "streams": streams[:10],
        "count": len(streams),
        "has_gumroad_api": bool(os.getenv("GUMROAD_API_KEY", "")),
        "tracked_revenue": feed_data.get("tracked_revenue", 0.0) if feed_data else 0.0,
        "tracked_sales": feed_data.get("tracked_sales", 0) if feed_data else 0,
        "today_revenue": feed_data.get("today_revenue", 0.0) if feed_data else 0.0,
        "today_sales": feed_data.get("today_sales", 0) if feed_data else 0,
        "aov": feed_data.get("aov", 0.0) if feed_data else 0.0,
        "refunds": feed_data.get("refunds", 0) if feed_data else 0,
        "refund_amount": feed_data.get("refund_amount", 0.0) if feed_data else 0.0,
        "products": feed_data.get("products", 0) if feed_data else 0,
        "per_product": dashboard_data.get("products", {}) if dashboard_data else {},
        "per_day": dashboard_data.get("per_day", {}) if dashboard_data else {},
        "recent_sales": dashboard_data.get("recent_sales", []) if dashboard_data else [],
        "note": "Revenue data from Revenue Tracker feed" if feed_data else "No revenue data yet — run revenue_tracker.py first",
    }
    return result


def collect_mcp_health() -> dict:
    """Read MCP health check by parsing the summary table."""
    stage("Collecting MCP Health...")
    health_file = MCP_DIR / "MCP-HEALTHCHECK.md"
    health_status = "unchecked"
    total = 0
    ok = 0
    failed = 0
    failed_servers = []
    partial = 0
    partial_servers = []

    # Count actual MCP servers from .mcp.json
    mcp_json = ROOT / ".mcp.json"
    expected_servers = 0
    if mcp_json.exists():
        try:
            mcp_data = json.loads(mcp_json.read_text(encoding="utf-8"))
            expected_servers = len(mcp_data.get("mcpServers", {}))
        except (json.JSONDecodeError, KeyError):
            pass

    # Parse the MCP Status Summary table — extract Ready column
    if health_file.exists():
        text = health_file.read_text(encoding="utf-8")
        lines = text.split("\n")

        # Strategy 1: Find the summary table and parse Ready column
        in_summary_table = False
        for line in lines:
            stripped = line.strip()
            # Detect summary table header
            if "MCP" in stripped and "Installed" in stripped and "Auth" in stripped and "Ready" in stripped:
                in_summary_table = True
                continue
            # Skip separator rows
            if in_summary_table and stripped.startswith("|---"):
                continue
            # End of table
            if in_summary_table and not stripped.startswith("|"):
                in_summary_table = False
                continue

            if in_summary_table and stripped.startswith("|"):
                parts = [p.strip() for p in stripped.split("|")]
                # Parts: [0]="", [1]=#, [2]=MCP name, [3]=Installed, [4]=Auth, [5]=Ready, [6]=Notes
                # But columns may vary, so find Ready by position from the right or by content
                if len(parts) >= 6:
                    # The Ready column is typically column 5 (index 5 in the split)
                    ready_cell = parts[5] if len(parts) > 5 else ""
                    mcp_name = parts[2].strip("**").strip() if len(parts) > 2 else "?"
                    total += 1
                    if "✅" in ready_cell:
                        ok += 1
                    elif "🔴" in ready_cell:
                        failed += 1
                        failed_servers.append(mcp_name)
                    elif "🟡" in ready_cell:
                        partial += 1
                        partial_servers.append(mcp_name)
                    else:
                        # Unknown status
                        failed += 1
                        failed_servers.append(f"{mcp_name} (unknown)")

        # Strategy 2: Parse the Health Score section for validated counts
        if total == 0:
            in_health_score = False
            for line in lines:
                if "Health Score" in line:
                    in_health_score = True
                    continue
                if in_health_score:
                    if "Total MCPs" in line:
                        match = __import__("re").search(r'[\d]+', line.split("|")[2] if "|" in line else line)
                        if match:
                            total = int(match.group())
                    if "Fully Ready" in line:
                        match = __import__("re").search(r'[\d]+', line.split("|")[2] if "|" in line else line)
                        if match:
                            val = int(match.group())
                            # If we got total from Health Score, calculate ok/failed from percentages
                            ok = val
                            failed = max(0, total - ok)
                    if "Partially Ready" in line:
                        match = __import__("re").search(r'[\d]+', line.split("|")[2] if "|" in line else line)
                        if match:
                            partial = int(match.group())
                    if "Blocked" in line:
                        # End of health score section
                        in_health_score = False

    # Fallback to .mcp.json count if table parsing didn't work
    if total == 0 and expected_servers > 0:
        total = expected_servers
        ok = 0  # Unknown individual status
        health_status = f"0/{total} (check individual servers)"

    # Build status string
    if total > 0:
        if ok == total:
            health_status = f"✅ {ok}/{total} healthy"
        elif failed > 0:
            health_status = f"⚠️ {ok}/{total} healthy ({failed} failed)"
            if failed_servers:
                health_status += " — " + ", ".join(failed_servers[:3])
        elif ok > 0:
            health_status = f"🟡 {ok}/{total} healthy ({partial} partial)"
        else:
            health_status = f"ℹ️ {total} servers (status unknown)"
    else:
        health_status = "No MCP servers configured"
        ok = total = 0

    return {
        "status": health_status,
        "healthy": ok,
        "failed": failed,
        "partial": partial,
        "failed_servers": failed_servers,
        "partial_servers": partial_servers,
        "total": total,
    }


def collect_email_intel() -> dict:
    """Collect email automation status."""
    stage("Collecting Email Automation Status...")
    email_dir = ROOT / "Email"
    sent_file = email_dir / "sent-emails.jsonl"
    sent_count = 0
    if sent_file.exists():
        sent_count = len([l for l in sent_file.read_text(encoding="utf-8").strip().split("\n") if l.strip()])

    resend_key = os.getenv("RESEND_API_KEY", "")
    has_api = bool(resend_key)
    print(f"    • Resend API: {'✅' if has_api else '❌'} {'configured' if has_api else 'not configured'}")
    print(f"    • Emails sent: {sent_count}")
    return {"has_api": has_api, "sent": sent_count}


def collect_lead_intel() -> dict:
    """Collect lead intelligence from the lead capture database."""
    stage("Collecting Lead Intelligence...")
    leads_file = ROOT / "Leads" / "leads.jsonl"
    if not leads_file.exists():
        print(f"    • No lead database yet")
        return {"total": 0, "sources": {}, "new_this_week": 0}

    leads = []
    for line in leads_file.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            leads.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    total = len(leads)
    sources = {}
    new_this_week = 0
    from datetime import timedelta
    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()

    for lead in leads:
        src = lead.get("source", "unknown")
        sources[src] = sources.get(src, 0) + 1
        if lead.get("captured_at", "") >= week_ago:
            new_this_week += 1

    print(f"    • {total} leads ({new_this_week} new this week)")
    if sources:
        for src, count in sorted(sources.items(), key=lambda x: -x[1]):
            print(f"      {src}: {count}")
    return {"total": total, "sources": sources, "new_this_week": new_this_week}


def synthesize_intelligence(posting, monitoring, queue, agents, revenue, leads, email_status, mcp) -> dict:
    """Cross-reference and synthesize all collected data into insights."""
    stage("Synthesizing Intelligence...")

    # Build department intelligence packets
    departments = {
        "Executive": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Master-Intelligence-Agent", "CEO-Agent", "COO-Agent", "CSO-Agent", "Daily-Report-Agent",
                "Strategy-Agent", "Dev-Agent", "Operations-Agent", "Automation-Agent",
                "Security-Agent", "UX-Agent", "HR-Agent"
            ]),
            "metrics": {
                "total_agents": agents["total"],
            },
            "intelligence": [],
        },
        "Product": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Demand-Discovery-Agent", "Competition-Mining-Agent", "Comment-Mining-Agent",
                "Voice-of-Customer-Agent", "Gap-Analysis-Agent", "Product-Opportunity-Agent",
                "Product-Builder-Agent", "Offer-Creation-Agent", "Product-Agent",
            ]),
            "intelligence": [],
        },
        "Content Research & Intelligence": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Content-Template-Mining-Agent", "Viral-Pattern-Research-Agent",
                "Trend-Monitoring-Agent", "Competitor-Account-Scanner-Agent",
                "Platform-Viral-Analyzer-Agent", "Social-Intelligence-Agent",
                "Trend-Research-Agent", "Deep-Research-Agent", "Competitor-Intelligence-Agent",
            ]),
            "intelligence": [],
        },
        "Content Strategy": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Ideas-Agent", "Hooks-Scripts-Agent", "Planner-Analyst-Agent", "Content-Strategy-Agent",
            ]),
            "intelligence": [],
        },
        "Content Creation": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Content-Agent", "Content-Writing-Agent", "Copywriting-Agent",
                "SEO-Agent", "GEO-Agent", "Content-Auditor",
            ]),
            "intelligence": [],
        },
        "Video & Visual": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Viral-Content-Generator-Agent", "YouTube-Script-Agent", "Video-Agent",
                "Remotion-Agent", "KIE-Agent", "Creative-Agent", "Thumbnail-Agent",
            ]),
            "intelligence": [],
        },
        "Publishing": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Multi-Platform-Publishing-Agent", "TikTok-Publisher-Agent", "Instagram-Publisher-Agent",
                "Pinterest-Publisher-Agent", "Reddit-Publisher-Agent", "Quora-Publisher-Agent",
                "Medium-Publisher-Agent", "Bluesky-Publisher-Agent",
            ]),
            "metrics": {
                "total_posts": posting.get("total", 0),
                "successes": posting.get("successes", 0),
                "failures": posting.get("failures", 0),
            },
            "intelligence": [],
        },
        "Viral Optimization": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "TikTok-Viral-Agent", "Instagram-Viral-Agent", "Pinterest-Viral-Agent",
                "Reddit-Viral-Agent", "Quora-Viral-Agent", "Medium-Viral-Agent", "Bluesky-Viral-Agent",
            ]),
            "intelligence": [],
        },
        "Marketing": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Marketing-Agent", "Social-Media-Agent", "Ads-Agent", "Funnel-Agent",
                "Sales-Agent", "Revenue-Agent", "Ecommerce-Agent", "Partnerships-Agent",
                "DM-Manager-Agent", "Email-Agent", "Community-Manager-Agent",
                "Onboarding-Agent", "Loyalty-Agent", "Education-Agent",
            ]),
            "intelligence": [],
        },
        "Support": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Support-Agent", "Customer-Support-Agent",
            ]),
            "intelligence": [],
        },
        "Finance & Intelligence": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Finance-Agent", "Analytics-Agent", "Social-Audit-Agent", "Launch-Agent",
            ]),
            "intelligence": [],
        },
        "Research": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Research-Agent", "Competitor-Intelligence-Agent",
                "Social-Intelligence-Agent", "Trend-Research-Agent",
            ]),
            "intelligence": [],
        },
        "Operations & Infrastructure": {
            "agents": sorted(d.name for d in AGENTS_DIR.glob("*") if d.name in [
                "Operations-Agent", "Automation-Agent", "Dev-Agent", "UX-Agent",
                "Infrastructure-Agent", "Security-Agent", "HR-Agent",
            ]),
            "intelligence": [],
        },
    }

    # Generate derived insights
    insights = []

    # Posting performance insight
    if posting.get("total", 0) > 0:
        rate = posting.get("successes", 0) / max(posting["total"], 1) * 100
        insights.append({
            "type": "posting_performance",
            "message": f"Posting success rate: {rate:.0f}% ({posting.get('successes', 0)}/{posting.get('total', 0)})",
            "severity": "good" if rate >= 80 else "warning" if rate >= 50 else "critical",
        })
    else:
        insights.append({
            "type": "posting_performance",
            "message": "No posting activity recorded",
            "severity": "info",
        })

    # Queue health insight
    if queue.get("status") == "active":
        insights.append({
            "type": "queue_health",
            "message": f"Queue active: {queue.get('days', 0)} days, {queue.get('total_items', 0)} items, latest: {queue.get('latest_day', 'N/A')}",
            "severity": "good",
        })
    else:
        insights.append({
            "type": "queue_health",
            "message": "Queue is empty — no content ready for publishing",
            "severity": "warning",
        })

    # Agent health insight
    if agents.get("complete", 0) == agents.get("total", 0):
        insights.append({
            "type": "agent_health",
            "message": f"All {agents.get('total', 0)} agents fully documented",
            "severity": "good",
        })
    else:
        incomplete = agents.get("incomplete", 0)
        insights.append({
            "type": "agent_health",
            "message": f"{incomplete} of {agents.get('total', 0)} agents have missing documentation",
            "severity": "warning",
        })

    # Monitoring / feedback insight
    if monitoring.get("events", 0) > 0:
        insights.append({
            "type": "monitoring",
            "message": "{} audience events detected - check insight briefs".format(monitoring.get("events", 0)),
            "severity": "info",
        })

    # MCP health insight
    if mcp.get("healthy", 0) == mcp.get("total", 0) and mcp.get("total", 0) > 0:
        insights.append({
            "type": "mcp_health",
            "message": f"All {mcp.get('total', 0)} MCP servers healthy",
            "severity": "good",
        })
    elif mcp.get("healthy", 0) < mcp.get("total", 0):
        insights.append({
            "type": "mcp_health",
            "message": f"{mcp.get('healthy', 0)}/{mcp.get('total', 0)} MCP servers healthy",
            "severity": "warning",
        })

    # Revenue insight
    if revenue.get("count", 0) > 0:
        insights.append({
            "type": "revenue",
            "message": f"{revenue.get('count', 0)} active revenue streams",
            "severity": "good",
        })

    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "departments": departments,
        "insights": insights,
        "summary": {
            "total_agents": agents.get("total", 0),
            "complete_agents": agents.get("complete", 0),
            "queue_days": queue.get("days", 0),
            "queue_items": queue.get("total_items", 0),
            "posts_today": posting.get("total", 0),
            "posts_success": posting.get("successes", 0),
            "posts_failed": posting.get("failures", 0),
            "revenue_streams": revenue.get("count", 0),
            "tracked_revenue": revenue.get("tracked_revenue", 0.0),
            "tracked_sales": revenue.get("tracked_sales", 0),
            "leads_total": leads.get("total", 0),
            "leads_new_week": leads.get("new_this_week", 0),
            "emails_sent": email_status.get("sent", 0),
            "mcp_health": mcp.get("status", "unchecked"),
            "monitoring_events": monitoring.get("events", 0),
            "insight_count": len(insights),
        },
    }


def generate_ceo_brief(intel: dict) -> str:
    """Generate a formatted CEO brief from the intelligence data."""
    s = intel.get("summary", {})
    insights = intel.get("insights", [])

    brief = []
    brief.append("# Executive Intelligence Brief")
    brief.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    brief.append(f"**System:** Business-OS v2.0 — Multi-Platform Publishing System")
    brief.append("")
    brief.append("---")
    brief.append("")
    brief.append("## 📊 System Overview")
    brief.append("")
    brief.append(f"| Metric | Value |")
    brief.append(f"|---|---|")
    brief.append(f"| Total Agents | {s.get('total_agents', 0)} |")
    brief.append(f"| Fully Documented | {s.get('complete_agents', 0)} |")
    brief.append(f"| Content Queue Days | {s.get('queue_days', 0)} |")
    brief.append(f"| Queue Items Ready | {s.get('queue_items', 0)} |")
    brief.append(f"| Total Posts (Today) | {s.get('posts_today', 0)} |")
    brief.append(f"| Posts Succeeded | {s.get('posts_success', 0)} |")
    brief.append(f"| Posts Failed | {s.get('posts_failed', 0)} |")
    brief.append(f"| Tracked Revenue | **${s.get('tracked_revenue', 0):.2f}** |")
    brief.append(f"| Tracked Sales | **{s.get('tracked_sales', 0)}** |")
    brief.append(f"| Total Leads | {s.get('leads_total', 0)} (new/week: {s.get('leads_new_week', 0)}) |")
    brief.append(f"| Emails Sent | {s.get('emails_sent', 0)} |")
    brief.append(f"| Revenue Streams | {s.get('revenue_streams', 0)} |")
    brief.append(f"| MCP Health | {s.get('mcp_health', 'unchecked')} |")
    brief.append(f"| Monitoring Events | {s.get('monitoring_events', 0)} |")
    brief.append("")

    # Key insights
    brief.append("## 🔍 Key Intelligence")
    brief.append("")
    for ins in insights:
        icon = {"good": "✅", "warning": "⚠️", "critical": "🚨", "info": "ℹ️"}.get(ins.get("severity", "info"), "ℹ️")
        brief.append(f"- {icon} **{ins.get('message', '')}**")
    brief.append("")

    # Department breakdown
    brief.append("## 🏢 Department Status")
    brief.append("")
    brief.append("| Department | Agents | Status |")
    brief.append("|---|---|---|")
    for dept_name, dept_data in intel.get("departments", {}).items():
        agent_count = len(dept_data.get("agents", []))
        if agent_count > 0:
            brief.append(f"| {dept_name} | {agent_count} | 🟢 Active |")
    brief.append("")

    # Today's recommended priorities
    brief.append("## 🎯 Today's Priorities")
    brief.append("")
    brief.append("1. **Execute publishing cycles** at 12:00, 15:00, 18:00, 21:00")
    if s.get("queue_items", 0) == 0:
        brief.append("2. ⚠️ **Generate new queue content** — queue is empty")
    if s.get("posts_failed", 0) > 0:
        brief.append(f"3. 🔧 **Review posting failures** — {s.get('posts_failed', 0)} posts failed")
    if s.get("mcp_health", "0/0 healthy").startswith("0/"):
        brief.append("4. 🔴 **Check MCP server health** — servers need attention")

    brief.append("")
    brief.append("---")
    brief.append(f"*End of Brief — {datetime.now().strftime('%H:%M UTC')}*")

    return "\n".join(brief)


def run_full_intel_cycle() -> dict:
    """Run the complete Master Intelligence cycle."""
    print(f"\n{'='*60}")
    print(f"  🧠 MASTER INTELLIGENCE SYSTEM")
    print(f"  Business-OS Central Brain — {datetime.now().strftime('%H:%M %Y-%m-%d')}")
    print(f"{'='*60}")

    # Phase 0: Run Revenue Tracker first
    print(f"\n  ┌{'─'*56}┐")
    print(f"  │ PHASE 0: REVENUE TRACKER{' ' * 33}│")
    print(f"  └{'─'*56}┘")
    revenue_script = ROOT / "Scripts" / "executive" / "revenue_tracker.py"
    if revenue_script.exists():
        try:
            result = subprocess.run(
                [sys.executable, str(revenue_script), "--dashboard"],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(f"  ✅ Revenue tracker updated")
                output = (result.stdout or "").strip()
                if output:
                    for line in output.split("\n"):
                        if line.strip() and "ERROR" not in line and "FAIL" not in line:
                            print(f"     {line.strip()}")
            else:
                print(f"  ⚠️ Revenue tracker: exit {result.returncode}")
                if result.stderr:
                    print(f"     {result.stderr[:200]}")
        except Exception as e:
            print(f"  ⚠️ Revenue tracker trigger failed: {e}")
    else:
        print(f"  ℹ️ Revenue tracker script not found at {revenue_script}")

    # Phase 1: Collect
    print(f"\n  ┌{'─'*56}┐")
    print(f"  │ PHASE 1: DATA COLLECTION{' ' * 32}│")
    print(f"  └{'─'*56}┘")

    posting = collect_posting_logs()
    monitoring = collect_monitoring_logs()
    queue = collect_queue_status()
    agents = collect_agent_health()
    revenue = collect_revenue_intel()
    leads = collect_lead_intel()
    email_status = collect_email_intel()
    mcp = collect_mcp_health()

    print(f"\n  Data collection complete:")
    print(f"    • Posting logs:    {posting.get('total', 0)} entries ({posting.get('successes', 0)} ok, {posting.get('failures', 0)} failed)")
    print(f"    • Monitoring:      {monitoring.get('events', 0)} events")
    print(f"    • Queue:           {queue.get('days', 0)} days ({queue.get('total_items', 0)} items)")
    print(f"    • Agents:          {agents.get('total', 0)} total ({agents.get('complete', 0)} complete)")
    print(f"    • Revenue Streams: {revenue.get('count', 0)}")
    print(f"    • Leads:           {leads.get('total', 0)} total ({leads.get('new_this_week', 0)} new/week)")
    print(f"    • MCP Health:      {mcp.get('status', 'unchecked')}")

    # Phase 2: Synthesize
    print(f"\n  ┌{'─'*56}┐")
    print(f"  │ PHASE 2: INTELLIGENCE SYNTHESIS{' ' * 27}│")
    print(f"  └{'─'*56}┘")

    intel = synthesize_intelligence(posting, monitoring, queue, agents, revenue, leads, email_status, mcp)

    for ins in intel.get("insights", []):
        icon = {"good": "✅", "warning": "⚠️", "critical": "🚨", "info": "ℹ️"}.get(ins.get("severity", "info"), "ℹ️")
        print(f"  {icon} {ins.get('message', '')}")
    print(f"  Generated {len(intel.get('insights', []))} intelligence insights")

    # Phase 3: Brief Generation
    print(f"\n  ┌{'─'*56}┐")
    print(f"  │ PHASE 3: CEO BRIEF GENERATION{' ' * 27}│")
    print(f"  └{'─'*56}┘")

    brief = generate_ceo_brief(intel)
    brief_path = INTELLIGENCE_DIR / f"ceo-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
    INTELLIGENCE_DIR.mkdir(parents=True, exist_ok=True)
    brief_path.write_text(brief, encoding="utf-8")
    print(f"  ✅ CEO Brief written to {brief_path.relative_to(ROOT)}")

    # Save full structured intel for Knowledge Router consumption
    intel_json_path = INTELLIGENCE_DIR / "latest-intel.json"
    intel_json_path.write_text(json.dumps(intel, indent=2, default=str), encoding="utf-8")
    dated_json_path = INTELLIGENCE_DIR / f"intel-{datetime.now().strftime('%Y-%m-%d')}.json"
    dated_json_path.write_text(json.dumps(intel, indent=2, default=str), encoding="utf-8")
    print(f"  ✅ Structured intel saved for Knowledge Router")

    # Trigger Knowledge Router (generates 8 department-specific briefs)
    router_script = ROOT / "Scripts" / "executive" / "knowledge_router.py"
    if router_script.exists():
        try:
            result = subprocess.run(
                [sys.executable, str(router_script)],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(f"  ✅ Knowledge Router: department briefs generated")
                output = (result.stdout or "").strip()
                if output:
                    for line in output.split("\n"):
                        if line.strip():
                            print(f"     {line.strip()}")
            else:
                print(f"  ⚠️ Knowledge Router: exit {result.returncode}")
                if result.stderr:
                    print(f"     {result.stderr[:200]}")
        except Exception as e:
            print(f"  ⚠️ Knowledge Router trigger failed: {e}")
    else:
        print(f"  ℹ️ Knowledge Router script not yet created at {router_script}")

    # Trigger Report Distribution (sends CEO brief via email)
    report_script = ROOT / "Scripts" / "executive" / "report_distributor.py"
    if report_script.exists():
        try:
            result = subprocess.run(
                [sys.executable, str(report_script)],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(f"  ✅ Report Distribution: CEO brief delivered")
            else:
                print(f"  ⚠️ Report Distribution: exit {result.returncode}")
                output = (result.stdout or "").strip()
                if output:
                    for line in output.split("\n"):
                        if line.strip():
                            print(f"     {line.strip()}")
        except Exception as e:
            print(f"  ⚠️ Report Distribution trigger failed: {e}")
    else:
        print(f"  ℹ️ Report Distributor script not yet created at {report_script}")

    # Log the intelligence run
    log_intel({
        "cycle": "full",
        "posting": posting.get("total", 0),
        "monitoring": monitoring.get("events", 0),
        "queue_days": queue.get("days", 0),
        "queue_items": queue.get("total_items", 0),
        "agents": agents.get("total", 0),
        "insights": len(intel.get("insights", [])),
        "status": "complete",
    })

    print(f"\n{'='*60}")
    print(f"  ✅ MASTER INTELLIGENCE CYCLE COMPLETE")
    print(f"  Handing off to CEO-Agent")
    print(f"{'='*60}")

    return intel


def run_quick_check():
    """Quick status check — no analysis."""
    print(f"\n{'='*60}")
    print(f"  🧠 MASTER INTELLIGENCE — QUICK STATUS")
    print(f"{'='*60}")

    agents = collect_agent_health()
    queue = collect_queue_status()

    print(f"\n  Agents:     {agents.get('total', 0)} ({agents.get('complete', 0)} complete)")
    print(f"  Queue:      {queue.get('days', 0)} days, {queue.get('total_items', 0)} items")
    print(f"  Timestamp:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()


def generate_brief_only():
    """Quick brief generation without full collection cycle."""
    stage("Running quick CEO brief generation...")
    brief = generate_ceo_brief({
        "summary": {
            "total_agents": len([d for d in AGENTS_DIR.glob("*") if d.is_dir() and not d.name.startswith("_")]),
            "complete_agents": 0,
            "queue_days": 0,
            "queue_items": 0,
            "posts_today": 0,
            "posts_success": 0,
            "posts_failed": 0,
            "revenue_streams": 0,
            "mcp_health": "check",
        },
        "insights": [{"type": "info", "message": "Quick brief — run full cycle for complete data", "severity": "info"}],
        "departments": {},
    })
    brief_path = INTELLIGENCE_DIR / f"ceo-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
    INTELLIGENCE_DIR.mkdir(parents=True, exist_ok=True)
    brief_path.write_text(brief, encoding="utf-8")
    print(f"  Brief: {brief_path.relative_to(ROOT)}")


def daemon_loop():
    """24/7 background daemon — runs intelligence cycles + monitors the system.

    Uses minute-precision scheduling with guaranteed execution windows.
    Primary schedule is driven by Windows Task Scheduler; this daemon
    provides continuous monitoring as fallback.
    """
    global IS_DAEMON_RUNNING
    IS_DAEMON_RUNNING = True

    print(f"\n{'='*60}")
    print(f"  🧠 MASTER INTELLIGENCE DAEMON")
    print(f"  24/7 Background Intelligence System")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    print(f"\n  Schedule:")
    print(f"    06:20 — Full Intelligence Cycle")
    print(f"    12:00 — Mid-day Status Check")
    print(f"    18:00 — Evening Status Check")
    print(f"    23:00 — Day Wrap-up & Logging")
    print(f"    Continuous — Monitor triggers every 15 min")
    print()

    cycle_count = 0
    last_full = 0.0
    # Track which scheduled events have fired for the current window
    # Reset at each :00 mark
    scheduled_fired = set()

    while IS_DAEMON_RUNNING:
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        total_minutes = hour * 60 + minute  # Minutes since midnight

        # Reset fired tracking at the start of each minute
        if now.second < 5:
            scheduled_fired.clear()

        # Check for scheduled cycles using minute-precision
        # Each target has a 2-minute window (target minute to target minute + 1)
        # This gives 120 checks (30s interval × 2 min) to catch the event
        SIX_TWENTY = 6 * 60 + 20   # 380 minutes since midnight
        TWELVE_PM = 12 * 60         # 720
        SIX_PM = 18 * 60            # 1080
        ELEVEN_PM = 23 * 60         # 1380

        def in_window(current: int, target: int) -> bool:
            """Check if current minute is within the 2-minute execution window."""
            return target <= current < target + 2

        debounce_needed = (now.timestamp() - last_full) > 60  # 1 min debounce

        if in_window(total_minutes, SIX_TWENTY) and "0620" not in scheduled_fired and debounce_needed:
            print(f"\n>>> [{now.strftime('%H:%M')}] SCHEDULED: Full Intelligence Cycle")
            run_full_intel_cycle()
            last_full = now.timestamp()
            scheduled_fired.add("0620")
            cycle_count += 1

        elif in_window(total_minutes, TWELVE_PM) and "1200" not in scheduled_fired and debounce_needed:
            print(f"\n>>> [{now.strftime('%H:%M')}] Mid-day pulse check")
            run_quick_check()
            last_full = now.timestamp()
            scheduled_fired.add("1200")

        elif in_window(total_minutes, SIX_PM) and "1800" not in scheduled_fired and debounce_needed:
            print(f"\n>>> [{now.strftime('%H:%M')}] Evening check")
            run_quick_check()
            last_full = now.timestamp()
            scheduled_fired.add("1800")

        elif in_window(total_minutes, ELEVEN_PM) and "2300" not in scheduled_fired and debounce_needed:
            print(f"\n>>> [{now.strftime('%H:%M')}] Day wrap-up")
            log_intel({"cycle": "daily_wrap", "status": "complete", "cycles_today": cycle_count})
            last_full = now.timestamp()
            scheduled_fired.add("2300")

        # Monitor triggers every 15 minutes — check for anomalies
        if minute % 15 == 0 and now.second < 15:
            if f"monitor_{minute}" not in scheduled_fired:
                posting = collect_posting_logs()
                if posting.get("failures", 0) > 0:
                    print(f"  ⚠️ [{now.strftime('%H:%M')}] {posting.get('failures', 0)} recent posting failures detected")
                    log_intel({"cycle": "trigger_check", "failures": posting.get("failures", 0), "severity": "warning"})
                scheduled_fired.add(f"monitor_{minute}")

        time.sleep(30)


def main():
    parser = argparse.ArgumentParser(description="Master Intelligence System — The Brain of Business-OS")
    parser.add_argument("--quick", action="store_true", help="Quick status check")
    parser.add_argument("--brief", action="store_true", help="Generate CEO brief only")
    parser.add_argument("--daemon", action="store_true", help="Run as 24/7 background daemon")
    args = parser.parse_args()

    if args.quick:
        run_quick_check()
    elif args.brief:
        generate_brief_only()
    elif args.daemon:
        try:
            daemon_loop()
        except KeyboardInterrupt:
            print("\n  Daemon stopped by user.")
    else:
        run_full_intel_cycle()


if __name__ == "__main__":
    main()
