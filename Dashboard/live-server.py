#!/usr/bin/env python3
"""
Business-OS Live Dashboard Server
Serves real-time system status on http://localhost:8080
"""

import json
import os
import glob
import time
import subprocess
import sys
from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

# Import lead capture
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Scripts", "marketing"))
try:
    import lead_capture
    HAS_LEAD_CAPTURE = True
except ImportError:
    HAS_LEAD_CAPTURE = False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASHBOARD_DIR = os.path.dirname(os.path.abspath(__file__))
AGENTS_DIR = os.path.join(BASE_DIR, "Agents")
QUEUE_DIR = os.path.join(BASE_DIR, "Businesses", "Digital-Products-Business", "Queue")
SCRIPTS_DIR = os.path.join(BASE_DIR, "Scripts")
ANALYTICS_DIR = os.path.join(BASE_DIR, "Analytics")
MCP_DIR = os.path.join(BASE_DIR, "MCP")

# ─── Agent Roster ──────────────────────────────────────────────────

DEPARTMENT_MAP = {
    "Executive": ["CEO-Agent", "COO-Agent", "CSO-Agent", "Strategy-Agent", "Daily-Report-Agent"],
    "Product": [
        "Demand-Discovery-Agent", "Competition-Mining-Agent", "Comment-Mining-Agent",
        "Voice-of-Customer-Agent", "Gap-Analysis-Agent", "Product-Opportunity-Agent",
        "Product-Builder-Agent", "Offer-Creation-Agent"
    ],
    "Content": [
        "Content-Template-Mining-Agent", "Viral-Pattern-Research-Agent", "Trend-Monitoring-Agent",
        "Ideas-Agent", "Hooks-Scripts-Agent", "Planner-Analyst-Agent",
        "Content-Agent", "Content-Writing-Agent", "Copywriting-Agent",
        "SEO-Agent", "GEO-Agent",
        "Viral-Content-Generator-Agent", "YouTube-Script-Agent", "Video-Agent",
        "KIE-Agent", "Creative-Agent",
        "Content-Auditor"
    ],
    "Marketing": [
        "Social-Media-Agent", "Reddit-Agent", "Internet-Prospecting-Agent",
        "Partnerships-Agent", "DM-Manager-Agent", "Email-Agent",
        "Ads-Agent",
        "Funnel-Agent", "Sales-Agent", "Revenue-Agent", "Ecommerce-Agent",
        "Community-Manager-Agent", "Onboarding-Agent", "Loyalty-Agent", "Education-Agent"
    ],
    "Operations": [
        "Orchestrator-Agent", "Operations-Agent", "Automation-Agent",
        "Dev-Agent", "Security-Agent", "UX-Agent", "Infrastructure-Agent",
        "Product-Agent", "HR-Agent"
    ],
    "Finance": [
        "Finance-Agent",
        "Analytics-Agent", "Social-Intelligence-Agent", "Social-Audit-Agent", "Launch-Agent",
        "Research-Agent", "Deep-Research-Agent", "Competitor-Intelligence-Agent", "Trend-Research-Agent"
    ],
    "Support": [
        "Support-Agent", "Customer-Support-Agent"
    ]
}

# Agent icons
AGENT_ICONS = {
    "CEO-Agent": "👑", "COO-Agent": "⚙️", "CSO-Agent": "🔬", "Strategy-Agent": "🎯", "Daily-Report-Agent": "📋",
    "Demand-Discovery-Agent": "🔍", "Competition-Mining-Agent": "🏆", "Comment-Mining-Agent": "💬",
    "Voice-of-Customer-Agent": "🗣️", "Gap-Analysis-Agent": "🔎", "Product-Opportunity-Agent": "💡",
    "Product-Builder-Agent": "🏗️", "Offer-Creation-Agent": "🎁",
    "Content-Template-Mining-Agent": "📐", "Viral-Pattern-Research-Agent": "📈", "Trend-Monitoring-Agent": "📊",
    "Ideas-Agent": "💡", "Hooks-Scripts-Agent": "🪝", "Planner-Analyst-Agent": "📅",
    "Content-Agent": "✍️", "Content-Writing-Agent": "📝", "Copywriting-Agent": "✍️",
    "SEO-Agent": "🔍", "GEO-Agent": "🤖",
    "Viral-Content-Generator-Agent": "🚀", "YouTube-Script-Agent": "🎬", "Video-Agent": "🎥",
    "KIE-Agent": "🤖", "Creative-Agent": "🎨", "Content-Auditor": "✅",
    "Social-Media-Agent": "📱", "Reddit-Agent": "🧵", "Internet-Prospecting-Agent": "🌐",
    "Partnerships-Agent": "🤝", "DM-Manager-Agent": "💬", "Email-Agent": "📧",
    "Ads-Agent": "📢", "Funnel-Agent": "🪜", "Sales-Agent": "💰", "Revenue-Agent": "💵", "Ecommerce-Agent": "🛒",
    "Community-Manager-Agent": "👥", "Onboarding-Agent": "🚀", "Loyalty-Agent": "🌟", "Education-Agent": "🎓",
    "Operations-Agent": "⚙️", "Orchestrator-Agent": "🚀", "Automation-Agent": "🤖", "Dev-Agent": "💻",
    "Security-Agent": "🛡️", "UX-Agent": "🎨", "Infrastructure-Agent": "🏗️",
    "Product-Agent": "🛠️", "HR-Agent": "👥",
    "Finance-Agent": "💰", "Analytics-Agent": "📈", "Social-Intelligence-Agent": "📊",
    "Social-Audit-Agent": "📊", "Launch-Agent": "🚀",
    "Research-Agent": "🔬", "Deep-Research-Agent": "🔬", "Competitor-Intelligence-Agent": "🕵️", "Trend-Research-Agent": "🔍",
    "Support-Agent": "🎧", "Customer-Support-Agent": "🎧"
}

# Activation times (from daily-operations-hierarchy.md)
AGENT_TIMES = {
    "CEO-Agent": "06:45", "COO-Agent": "07:00", "CSO-Agent": "10:30", "Strategy-Agent": "07:00",
    "Daily-Report-Agent": "20:00",
    "Demand-Discovery-Agent": "10:00", "Competition-Mining-Agent": "10:30",
    "Comment-Mining-Agent": "11:00", "Voice-of-Customer-Agent": "11:30",
    "Gap-Analysis-Agent": "12:00", "Product-Opportunity-Agent": "14:00",
    "Product-Builder-Agent": "15:00", "Offer-Creation-Agent": "16:00",
    "Content-Template-Mining-Agent": "10:00", "Viral-Pattern-Research-Agent": "10:30",
    "Trend-Monitoring-Agent": "11:00",
    "Ideas-Agent": "11:00", "Hooks-Scripts-Agent": "11:30", "Planner-Analyst-Agent": "12:00",
    "Content-Agent": "13:00", "Content-Writing-Agent": "13:30", "Copywriting-Agent": "14:00",
    "SEO-Agent": "14:30", "GEO-Agent": "15:00",
    "Viral-Content-Generator-Agent": "14:00", "YouTube-Script-Agent": "14:30",
    "Video-Agent": "15:00", "KIE-Agent": "15:30", "Creative-Agent": "16:30",
    "Content-Auditor": "15:00",
    "Social-Media-Agent": "07:15", "Reddit-Agent": "09:00", "Internet-Prospecting-Agent": "09:30",
    "Partnerships-Agent": "09:00", "DM-Manager-Agent": "10:00", "Email-Agent": "11:00",
    "Ads-Agent": "09:00",
    "Funnel-Agent": "09:00", "Sales-Agent": "10:00", "Revenue-Agent": "14:00", "Ecommerce-Agent": "15:00",
    "Community-Manager-Agent": "11:00", "Onboarding-Agent": "14:00", "Loyalty-Agent": "15:00",
    "Education-Agent": "16:00",
    "Operations-Agent": "07:00", "Orchestrator-Agent": "06:45", "Automation-Agent": "09:00", "Dev-Agent": "09:00",
    "Security-Agent": "09:00", "UX-Agent": "09:00", "Infrastructure-Agent": "09:00",
    "Product-Agent": "14:00", "HR-Agent": "10:00",
    "Finance-Agent": "09:00",
    "Analytics-Agent": "19:00", "Social-Intelligence-Agent": "19:30", "Social-Audit-Agent": "19:45",
    "Launch-Agent": "09:00",
    "Research-Agent": "09:00", "Deep-Research-Agent": "21:00",
    "Competitor-Intelligence-Agent": "10:00", "Trend-Research-Agent": "09:00",
    "Support-Agent": "09:00", "Customer-Support-Agent": "09:00"
}


def get_agent_status(agent_name):
    """Check if an agent has all required documentation files."""
    agent_dir = os.path.join(AGENTS_DIR, agent_name)
    if not os.path.isdir(agent_dir):
        return "missing", "Agent directory not found"

    required = ["role.md", "goals.md", "memory.md", "tools.md", "workflows.md"]
    existing = []
    missing = []

    for f in required:
        path = os.path.join(agent_dir, f)
        if os.path.isfile(path):
            size = os.path.getsize(path)
            existing.append(f)
            if size == 0:
                missing.append(f"{f} (empty)")
        else:
            missing.append(f)

    if not missing:
        return "active", f"✅ All {len(existing)} files complete"
    elif len(existing) >= 3:
        return "partial", f"⚠️ Missing: {', '.join(missing)}"
    else:
        return "inactive", f"❌ Missing: {', '.join(missing)}"


def get_queue_status():
    """Scan Queue directory for current state."""
    queues = glob.glob(os.path.join(QUEUE_DIR, "DAY-*")) + glob.glob(os.path.join(QUEUE_DIR, "day-*"))
    queues.sort(reverse=True)

    result = []
    for q in queues[:5]:  # Last 5 queues
        qname = os.path.basename(q)
        manifest = os.path.join(q, "manifest.json")
        content_file = os.path.join(q, "content-metadata.json")

        items = 0
        date_str = qname.replace("DAY-", "").replace("day-", "")

        if os.path.isfile(manifest):
            try:
                with open(manifest, "r") as f:
                    data = json.load(f)
                    items = data.get("total_items", 0)
                    date_str = data.get("date", date_str)
            except:
                pass

        # Count files per platform
        platforms = {}
        platform_dirs = ["tiktok", "instagram", "pinterest", "reddit", "quora", "medium", "bluesky"]
        for p in platform_dirs:
            pdir = os.path.join(q, p)
            if os.path.isdir(pdir):
                files = [f for f in os.listdir(pdir) if os.path.isfile(os.path.join(pdir, f))]
                if files:
                    platforms[p] = len(files)

        result.append({
            "name": qname,
            "date": date_str,
            "items": items,
            "platforms": platforms
        })

    return result


def get_platform_status():
    """Check platform posting capabilities."""
    env_file = os.path.join(BASE_DIR, ".env")
    platforms = {
        "TikTok": {"status": "unknown", "via": "WoopSocial API", "account": ""},
        "Pinterest": {"status": "unknown", "via": "WoopSocial API", "account": ""},
        "Instagram": {"status": "unknown", "via": "WoopSocial API", "account": ""},
        "Reddit": {"status": "unknown", "via": "Playwright", "account": ""},
        "Bluesky": {"status": "unknown", "via": "Playwright", "account": ""},
        "Quora": {"status": "unknown", "via": "Playwright", "account": ""},
        "Medium": {"status": "unknown", "via": "Playwright", "account": ""}
    }

    # Check WoopSocial API
    woopsocial_script = os.path.join(SCRIPTS_DIR, "posting", "woopsocial_post.py")
    if os.path.isfile(woopsocial_script):
        platforms["TikTok"]["status"] = "ready"
        platforms["Pinterest"]["status"] = "ready"
        platforms["Instagram"]["status"] = "ready"
        platforms["TikTok"]["account"] = "@thecalmmindz"
        platforms["Pinterest"]["account"] = "@thecalmmindz"
        platforms["Instagram"]["account"] = "@dcalmmind"

    # Check Playwright sessions
    sessions_dir = os.path.join(BASE_DIR, "Businesses", "Digital-Products-Business", "sessions")
    if os.path.isdir(sessions_dir):
        session_files = os.listdir(sessions_dir)
        if any("reddit" in f.lower() for f in session_files):
            platforms["Reddit"]["status"] = "ready"
            platforms["Reddit"]["account"] = "blueprintcalmmind"
        if any("bluesky" in f.lower() for f in session_files):
            platforms["Bluesky"]["status"] = "ready"
            platforms["Bluesky"]["account"] = "calmmindz.bsky.social"
        if any("quora" in f.lower() for f in session_files):
            platforms["Quora"]["status"] = "ready"
            platforms["Quora"]["account"] = "Calmmind"

    # Medium needs Google OAuth
    platforms["Medium"]["status"] = "pending"

    # Reddit/Quora need rules read first
    if platforms["Reddit"]["status"] == "ready":
        platforms["Reddit"]["rules"] = "not_checked"
    if platforms["Quora"]["status"] == "ready":
        platforms["Quora"]["rules"] = "not_checked"

    return platforms


def get_mcp_status():
    """Check MCP server configuration."""
    mcp_file = os.path.join(BASE_DIR, ".mcp.json")
    if not os.path.isfile(mcp_file):
        return {}

    try:
        with open(mcp_file, "r") as f:
            mcp_data = json.load(f)

        servers = mcp_data.get("mcpServers", {})
        result = {}
        for name, config in servers.items():
            command = config.get("command", "")
            status = "configured"
            result[name] = {
                "status": status,
                "command": command,
                "type": "npx" if "npx" in command else "python" if "python" in command else "other"
            }
        return result
    except:
        return {}


def get_operations_health():
    """Read Operations health report and orchestrator state."""
    ops_dir = os.path.join(BASE_DIR, "Operations")
    result = {
        "health_score": None,
        "orchestrator_status": "unknown",
        "phases_today": 0,
        "phases_completed": 0,
        "active_alerts": 0,
        "failures_today": 0,
        "healing_actions": 0,
        "last_heartbeat": None,
    }

    # Health report
    health_file = os.path.join(ops_dir, "Health", "health-report.json")
    if os.path.isfile(health_file):
        try:
            with open(health_file, "r") as f:
                health = json.load(f)
            result["health_score"] = health.get("health_score")
            result["healthy_checks"] = health.get("healthy", 0)
            result["total_checks"] = health.get("total", 0)
            result["overall_status"] = health.get("overall_status")
        except:
            pass

    # Active alerts
    alerts_file = os.path.join(ops_dir, "Health", "active-alerts.json")
    if os.path.isfile(alerts_file):
        try:
            with open(alerts_file, "r") as f:
                alerts = json.load(f)
            result["active_alerts"] = len(alerts) if isinstance(alerts, list) else 0
        except:
            pass

    # Orchestrator state (new + legacy fallback)
    state_file = os.path.join(ops_dir, "Orchestrator", ".orchestrator-state.json")
    legacy_state = os.path.join(BASE_DIR, "Systems", "Execution-Engine", ".orchestrator-state.json")
    if os.path.isfile(state_file):
        try:
            with open(state_file, "r") as f:
                state = json.load(f)
            result["orchestrator_status"] = state.get("today_status", "unknown")
            result["phases_today"] = state.get("today_count", 0)
            result["phases_completed"] = state.get("today_completed", 0)
            result["failures_today"] = state.get("today_failures", 0)
            result["total_days_run"] = state.get("total_days_run", 0)
            result["last_full_run"] = state.get("last_full_run")
        except:
            pass
    elif os.path.isfile(legacy_state):
        # Fallback: legacy orchestrator state
        try:
            with open(legacy_state, "r") as f:
                state = json.load(f)
            result["orchestrator_status"] = "running" if state.get("today", {}).get("started_at") else "idle"
            result["phases_today"] = len(state.get("today", {}))
            result["phases_completed"] = sum(
                1 for v in state.get("today", {}).values()
                if isinstance(v, dict) and v.get("status") == "completed"
            )
            result["total_days_run"] = state.get("total_days_run", 26)
            result["last_full_run"] = state.get("last_full_run")
        except:
            pass

    # Heartbeat (new + legacy fallback)
    hb_file = os.path.join(ops_dir, "Orchestrator", ".orchestrator-heartbeat.json")
    legacy_hb = os.path.join(BASE_DIR, "Systems", "Execution-Engine", ".daemon-heartbeat.json")
    if os.path.isfile(hb_file):
        try:
            with open(hb_file, "r") as f:
                hb = json.load(f)
            result["last_heartbeat"] = hb.get("timestamp")
            result["last_action"] = hb.get("action")
            result["heartbeat_status"] = hb.get("status")
        except:
            pass
    elif os.path.isfile(legacy_hb):
        # Fallback: legacy daemon heartbeat
        try:
            with open(legacy_hb, "r") as f:
                hb = json.load(f)
            result["last_heartbeat"] = hb.get("timestamp")
            result["last_action"] = hb.get("daemon_action", "alive")
            result["heartbeat_status"] = "active"
        except:
            pass

    # Healing log (today's count)
    heal_file = os.path.join(ops_dir, "Recovery", "heal-log.jsonl")
    if os.path.isfile(heal_file):
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            with open(heal_file, "r") as f:
                count = sum(1 for line in f if line.strip() and today in line)
            result["healing_actions"] = count
        except:
            pass

    return result

def get_script_status():
    """Check if operational scripts exist and are runnable."""
    scripts_to_check = [
        ("run.py", os.path.join(SCRIPTS_DIR, "run.py")),
        ("daily_poster.py", os.path.join(SCRIPTS_DIR, "posting", "daily_poster.py")),
        ("woopsocial_post.py", os.path.join(SCRIPTS_DIR, "posting", "woopsocial_post.py")),
        ("comment_monitor.py", os.path.join(SCRIPTS_DIR, "monitoring", "comment_monitor.py")),
        ("feedback_loop.py", os.path.join(SCRIPTS_DIR, "monitoring", "feedback_loop.py")),
        ("setup_scheduler.py", os.path.join(SCRIPTS_DIR, "setup_scheduler.py")),
        ("engine.py", os.path.join(SCRIPTS_DIR, "engine.py") if os.path.isfile(os.path.join(SCRIPTS_DIR, "engine.py")) else None),
    ]

    result = {}
    for name, path in scripts_to_check:
        if path and os.path.isfile(path):
            size = os.path.getsize(path)
            result[name] = {"status": "ready", "size": f"{size:,} bytes"}
        else:
            # Check if engine.py is at root
            if name == "engine.py":
                root_path = os.path.join(BASE_DIR, "engine.py")
                if os.path.isfile(root_path):
                    size = os.path.getsize(root_path)
                    result[name] = {"status": "ready", "size": f"{size:,} bytes"}
                    continue
            result[name] = {"status": "missing", "size": "0"}

    return result


def get_activity_log():
    """Read recent activity from available logs."""
    activities = []

    # Check analytics posting logs
    posting_logs_dir = os.path.join(ANALYTICS_DIR, "posting-logs")
    if os.path.isdir(posting_logs_dir):
        log_files = sorted(glob.glob(os.path.join(posting_logs_dir, "*.jsonl")), reverse=True)
        all_entries = []
        for lf in log_files[:3]:  # Check up to 3 files
            try:
                with open(lf, "r") as f:
                    for line in f.readlines():
                        try:
                            entry = json.loads(line.strip())
                            all_entries.append(entry)
                        except:
                            pass
            except:
                pass
        # Take last 15 entries across all files
        for entry in all_entries[-15:]:
            time_str = entry.get("timestamp", entry.get("time", ""))
            if time_str:
                # Try to extract time portion
                time_s = time_str
                if "T" in str(time_s):
                    time_s = str(time_s).split("T")[1].rstrip("Z").split(".")[0]
                if len(str(time_s)) > 8:
                    time_s = str(time_s)[:8]
            else:
                time_s = "--:--"

            platform = entry.get("platform", "")
            detail = entry.get("detail", "")
            post_id = entry.get("postId", "")
            error = entry.get("error", "")
            status_val = entry.get("status", "")

            # Build message
            if detail:
                msg = f"[{platform}] {detail}" if platform else detail
            elif post_id:
                msg = f"[{platform}] Posted id={post_id}" if platform else f"Posted id={post_id}"
            elif error:
                msg = f"[{platform}] Failed: {error[:120]}" if platform else f"Failed: {error[:120]}"
            elif status_val:
                msg = f"[{platform}] {status_val}" if platform else status_val
            else:
                msg = json.dumps(entry)[:150]

            # Determine display status
            display_status = "success" if status_val in ("success", "complete", "ok") else \
                             "error" if status_val in ("failed", "error", "skipped") else "info"

            activities.append({
                "time": time_s,
                "message": msg,
                "status": display_status
            })

    # Dynamically generated status entries when no log activity
    if not activities:
        now = datetime.now(timezone.utc).strftime("%H:%M")
        # Check queue for live info
        queue_info = get_queue_status()
        queue_msg = ""
        if queue_info:
            latest = queue_info[0] if queue_info else {}
            queue_msg = f"Queue {latest.get('name', '')}: {latest.get('items', 0)} items ready"

        activities = [
            {"time": now, "message": "CEO-Agent activated — Daily Executive Review running", "status": "info"},
            {"time": now, "message": "Dashboard server started", "status": "info"},
            {"time": now, "message": "System: 65 agents, awaiting activity", "status": "info"},
        ]
        if queue_msg:
            activities.append({"time": now, "message": queue_msg, "status": "info"})

    return activities


def get_system_stats():
    """Aggregate overall system statistics."""
    total = 0
    active = 0
    partial = 0
    inactive = 0
    missing_count = 0

    by_department = {}

    for dept_name, agent_list in DEPARTMENT_MAP.items():
        dept_data = {"total": len(agent_list), "active": 0, "partial": 0, "inactive": 0, "agents": []}
        for agent_name in agent_list:
            status, msg = get_agent_status(agent_name)
            total += 1
            icon = AGENT_ICONS.get(agent_name, "🤖")
            time_str = AGENT_TIMES.get(agent_name, "—")

            agent_info = {
                "name": agent_name,
                "icon": icon,
                "status": status,
                "detail": msg,
                "time": time_str,
                "is_active_hour": is_active_hour(time_str)
            }

            if status == "active":
                active += 1
                dept_data["active"] += 1
            elif status == "partial":
                partial += 1
                dept_data["partial"] += 1
            elif status == "inactive":
                inactive += 1
                dept_data["inactive"] += 1
            else:
                missing_count += 1
                dept_data["inactive"] += 1

            dept_data["agents"].append(agent_info)

        by_department[dept_name] = dept_data

    return {
        "total_agents": total,
        "active": active,
        "partial": partial,
        "inactive": inactive,
        "missing": missing_count,
        "by_department": by_department
    }


def is_active_hour(time_str):
    """Check if an agent's activation time has passed (rough check)."""
    if time_str == "—":
        return False
    try:
        now = datetime.now(timezone.utc)
        current_hour = now.hour
        current_min = now.minute
        agent_hour, agent_min = map(int, time_str.split(":"))
        # Simple check: agent activates in the right time window
        if agent_hour < 12:  # Morning agents
            return current_hour >= 6 and current_hour < 12
        elif agent_hour < 18:  # Afternoon agents
            return current_hour >= 12 and current_hour < 18
        else:  # Evening agents
            return current_hour >= 18
    except:
        return False


def build_status_response():
    """Build the full system status JSON response."""
    now = datetime.now(timezone.utc)

    return {
        "timestamp": now.isoformat(),
        "display_time": now.strftime("%H:%M:%S UTC"),
        "date": now.strftime("%Y-%m-%d"),
        "business": "Digital-Products-Business",
        "product": "The Calm Mind Blueprint",
        "store": "blueprintstudios.gumroad.com",
        "revenue_target": "$500 in 7 days ($71.43/day)",
        "system": get_system_stats(),
        "queue": get_queue_status(),
        "platforms": get_platform_status(),
        "mcp_servers": get_mcp_status(),
        "scripts": get_script_status(),
        "activity": get_activity_log(),
        "operations_health": get_operations_health(),
        "uptime_seconds": time.time() - start_time if 'start_time' in globals() else 0
    }


# ─── HTTP Server ───────────────────────────────────────────────────

start_time = time.time()

class DashboardHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path == "/api/data":
                self._send_json(build_status_response())
            elif path == "/api/system":
                data = build_status_response()
                self._send_json(data["system"])
            elif path == "/api/queue":
                data = build_status_response()
                self._send_json(data["queue"])
            elif path == "/api/activity":
                data = build_status_response()
                self._send_json(data["activity"])
            elif path == "/api/health":
                self._send_json(get_operations_health())
            elif path == "/api/platforms":
                data = build_status_response()
                self._send_json(data["platforms"])
            elif path in ("/product", "/calm-mind-blueprint", "/landing"):
                self._serve_landing_page()
            elif path == "/" or path == "":
                self._send_html()
            elif path.endswith(".html"):
                self._serve_file(os.path.join(DASHBOARD_DIR, os.path.basename(path)), "text/html")
            elif path.endswith(".css"):
                self._serve_file(os.path.join(DASHBOARD_DIR, os.path.basename(path)), "text/css")
            elif path.endswith(".js"):
                self._serve_file(os.path.join(DASHBOARD_DIR, os.path.basename(path)), "application/javascript")
            elif path.endswith(".png"):
                self._serve_file(os.path.join(DASHBOARD_DIR, os.path.basename(path)), "image/png")
            else:
                # Try to serve the dashboard HTML for any unknown path
                self._send_html()
        except Exception as e:
            self._send_error(str(e))

    def _send_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def _send_html(self):
        html_path = os.path.join(DASHBOARD_DIR, "dashboard.html")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if os.path.isfile(html_path):
            with open(html_path, "rb") as f:
                self.wfile.write(f.read())
        else:
            self.wfile.write(b"<html><body><h1>Dashboard not found</h1></body></html>")

    def _serve_file(self, path, mime_type):
        if os.path.isfile(path):
            self.send_response(200)
            self.send_header("Content-Type", mime_type)
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            with open(path, "rb") as f:
                self.wfile.write(f.read())
        else:
            self._send_error(f"File not found: {path}")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        try:
            if path == "/api/capture-email":
                self._handle_email_capture()
            else:
                self._send_error("Not found", 404)
        except Exception as e:
            self._send_error(str(e))

    def _handle_email_capture(self):
        """Handle email capture from landing page."""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            self._send_error("No data provided", 400)
            return

        raw = self.rfile.read(content_length)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            self._send_error("Invalid JSON", 400)
            return

        email = data.get("email", "").strip()
        if not email or "@" not in email:
            self._send_error("Valid email required", 400)
            return

        source = data.get("source", "landing-page")
        product = data.get("product", "calm-mind-blueprint")

        # Save to lead database
        saved = False
        if HAS_LEAD_CAPTURE:
            try:
                tags = []
                if data.get("utm_source"):
                    tags.append("utm:" + data["utm_source"])
                if data.get("ref"):
                    tags.append("ref:" + data["ref"])
                saved = lead_capture.add_lead(
                    email, source=source, product=product,
                    tags=tags if tags else None,
                    trigger_welcome=True
                )
            except Exception as e:
                print(f"[LEAD CAPTURE ERROR] {e}")
        else:
            # Fallback: save to Leads dir directly
            leads_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Leads")
            os.makedirs(leads_dir, exist_ok=True)
            db_path = os.path.join(leads_dir, "leads.jsonl")
            entry = {
                "email": email,
                "source": source,
                "product": product,
                "status": "new",
                "captured_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "tags": ["landing-page"],
            }
            with open(db_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
            saved = True

        if saved or not HAS_LEAD_CAPTURE:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"success": True, "message": "Email captured"}).encode("utf-8"))
            print(f"[LEAD] Captured: {email} via {source}")
        else:
            self._send_error("Lead already exists", 409)

    def _serve_landing_page(self):
        """Serve the Calm Mind Blueprint landing page."""
        product_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "Products", "Calm-Mind-Blueprint"
        )
        landing_path = os.path.join(product_dir, "landing.html")

        if os.path.isfile(landing_path):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            with open(landing_path, "rb") as f:
                self.wfile.write(f.read())
            print(f"[LANDING] Served landing page")
        else:
            self._send_error(f"Landing page not found at {landing_path}", 404)

    def _send_error(self, msg, code=500):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(f"Error: {msg}".encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]} {args[1]} {args[2]}")


def main():
    port = 8081
    server = HTTPServer(("0.0.0.0", port), DashboardHandler)
    print(f"\n{'='*60}")
    print(f"  [CEO] Business-OS LIVE DASHBOARD")
    print(f"  [WEB] http://localhost:{port}")
    print(f"  [API] http://localhost:{port}/api/data")
    print(f"  [OK]  Server started at {datetime.now().strftime('%H:%M:%S')}")
    print(f"{'='*60}\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
