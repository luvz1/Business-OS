#!/usr/bin/env python3
"""Business-OS Dashboard Server -- Live web UI for system status.

Serves a browser-viewable dashboard at http://localhost:9090 with:
  - Live phase status (read directly from orchestrator state)
  - Real-time queue and post metrics (computed live, not from stale cache)
  - Daemon heartbeat (uptime, PID, last action)
  - MCP health indicators
  - Recent trigger events
  - System health overview

Zero dependencies -- uses Python's built-in http.server.
"""

import argparse
import csv
import json
import os
import sys
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
STATE_FILE = Path(__file__).resolve().parent / ".orchestrator-state.json"
METRICS_FILE = ROOT / "Analytics" / "live-metrics.json"
HEARTBEAT_FILE = Path(__file__).resolve().parent / ".daemon-heartbeat.json"
TRIGGER_LOG = Path(__file__).resolve().parent / ".trigger-log.json"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
POST_LOG = ROOT / "Tracking" / "post-log.csv"


def load_json(path) -> dict | list | None:
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return None


def count_queue_live() -> dict:
    """Compute queue metrics directly from Queue/ directory -- always live."""
    counts = {"total": 0, "days": 0, "by_platform": {}}
    if not QUEUE_DIR.exists():
        return counts
    for d in sorted(QUEUE_DIR.iterdir()):
        if d.is_dir() and d.name.startswith("day-"):
            counts["days"] += 1
            manifest = d / "manifest.json"
            if manifest.exists():
                try:
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                    counts["total"] += data.get("total_items", 0)
                    for platform, items in data.get("platforms", {}).items():
                        counts["by_platform"][platform] = (
                            counts["by_platform"].get(platform, 0) + len(items)
                        )
                except Exception:
                    pass
    return counts


def count_posts_live() -> dict:
    """Count posts directly from post-log.csv -- always live."""
    today = datetime.now().strftime("%Y-%m-%d")
    counts = {"today": 0, "all_time": 0, "by_platform": {}}
    if not POST_LOG.exists():
        return counts
    try:
        with open(POST_LOG, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                counts["all_time"] += 1
                plat = row.get("platform", "unknown")
                counts["by_platform"][plat] = counts["by_platform"].get(plat, 0) + 1
                if row.get("date") == today:
                    counts["today"] += 1
    except Exception:
        pass
    return counts


def get_dashboard_data() -> dict:
    """Collect all data for the dashboard -- computed live, not from cache."""
    state = load_json(STATE_FILE) or {}
    heartbeat = load_json(HEARTBEAT_FILE) or {}
    metrics = load_json(METRICS_FILE) or {}
    triggers = load_json(TRIGGER_LOG) or []

    today = datetime.now().strftime("%Y-%m-%d")
    today_state = state.get("today", {})

    # Phase status -- from orchestrator state (always live)
    phases = []
    phase_names = {
        "1": "Research", "2": "Strategy", "3": "Content",
        "4": "Distribution", "5": "Sales", "6": "Customer Success",
        "7": "Product", "8": "Finance", "9": "Reporting",
    }
    completed = 0
    for num in sorted(phase_names.keys()):
        ps = today_state.get(num, {})
        status = ps.get("status", "pending")
        if status == "completed":
            completed += 1
        phases.append({
            "num": num,
            "name": phase_names[num],
            "status": status,
        })

    # Queue and post data -- computed LIVE from disk
    queue_data = count_queue_live()
    posts_data = count_posts_live()

    # MCP health -- from periodic monitor (can't be live without MCP pings)
    mcp_data = metrics.get("mcp", {})

    # Daemon heartbeat -- updated every 2 minutes and instantly after phases
    daemon_status = "offline"
    if heartbeat:
        hb_age = (datetime.now() - datetime.fromisoformat(heartbeat["timestamp"])).seconds if heartbeat.get("timestamp") else 999
        daemon_status = "running" if hb_age < 300 else "stale"  # 5 min threshold

    # Recent triggers
    recent_triggers = triggers[-20:] if triggers else []

    # Day directories
    day_dirs = sorted(
        [d.name for d in QUEUE_DIR.iterdir()
         if d.is_dir() and d.name.startswith("day-")]
    ) if QUEUE_DIR.exists() else []

    # Next scheduled phases
    now = datetime.now()
    next_phases = []
    schedule = [
        ("05:00", "Research", 1),
        ("06:00", "Strategy", 2),
        ("07:00", "Content", 3),
        ("09:00", "Distribution", 4),
        ("17:00", "Customer Success", 6),
        ("21:00", "Reporting", 9),
    ]
    for time_str, name, num in schedule:
        h, m = map(int, time_str.split(":"))
        sched = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if sched < now:
            continue
        next_phases.append({"time": time_str, "name": name, "num": num})

    return {
        "timestamp": datetime.now().isoformat(),
        "today": today,
        "phases": phases,
        "completed": completed,
        "total_phases": 9,
        "queue": queue_data,
        "posts": posts_data,
        "mcp": mcp_data,
        "orchestrator": {
            "days_run": state.get("total_days_run", 0),
            "last_full_run": state.get("last_full_run", "never"),
        },
        "daemon": {
            "status": daemon_status,
            "pid": heartbeat.get("daemon_pid"),
            "uptime": heartbeat.get("daemon_uptime"),
            "last_action": heartbeat.get("daemon_action"),
            "last_phase": heartbeat.get("daemon_phase"),
            "last_heartbeat": heartbeat.get("timestamp"),
        },
        "triggers": recent_triggers,
        "content_days": day_dirs,
        "next_phases": next_phases,
    }


DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Business-OS Dashboard</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: #0d1117; color: #c9d1d9; padding: 24px;
  }
  .container { max-width: 1400px; margin: 0 auto; }
  .header {
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 24px; padding-bottom: 16px;
    border-bottom: 1px solid #30363d;
  }
  .header h1 { font-size: 24px; color: #58a6ff; }
  .header .time { color: #8b949e; font-size: 13px; }
  .header .badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: 600; margin-left: 8px; }
  .badge-ok { background: #1b3a1b; color: #3fb950; }
  .badge-warn { background: #3d2e00; color: #d29922; }
  .badge-err { background: #3d1111; color: #f85149; }
  .badge-info { background: #1f3a5f; color: #58a6ff; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; margin-bottom: 24px; }
  .card {
    background: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 20px;
    transition: border-color 0.2s;
  }
  .card:hover { border-color: #58a6ff; }
  .card h2 { font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; color: #8b949e; margin-bottom: 12px; }
  .card .value { font-size: 32px; font-weight: 700; color: #f0f6fc; }
  .card .label { font-size: 12px; color: #8b949e; margin-top: 4px; }
  .phase-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
  .phase-item {
    padding: 8px 12px; border-radius: 6px; font-size: 13px;
    display: flex; align-items: center; gap: 6px;
  }
  .phase-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
  .dot-completed { background: #3fb950; }
  .dot-pending { background: #484f58; }
  .dot-failed { background: #f85149; }
  .dot-skipped { background: #d29922; }
  .phase-time { font-size: 11px; color: #8b949e; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { text-align: left; padding: 8px; color: #8b949e; font-weight: 600; border-bottom: 1px solid #30363d; }
  td { padding: 8px; border-bottom: 1px solid #21262d; }
  .status-online { color: #3fb950; }
  .status-offline { color: #f85149; }
  .status-unknown { color: #d29922; }
  .trigger-entry { padding: 6px 0; border-bottom: 1px solid #21262d; font-size: 12px; }
  .trigger-entry:last-child { border-bottom: none; }
  .trigger-time { color: #484f58; font-size: 11px; }
  .flex-row { display: flex; justify-content: space-between; align-items: center; }
  .footer { margin-top: 24px; padding-top: 16px; border-top: 1px solid #30363d; font-size: 12px; color: #484f58; text-align: center; }
  .mt-16 { margin-top: 16px; }
  .schedule-item { display: flex; justify-content: space-between; padding: 6px 0; font-size: 13px; border-bottom: 1px solid #21262d; }
  .schedule-item:last-child { border-bottom: none; }
  .loading { text-align: center; padding: 40px; color: #8b949e; }
  @media (max-width: 768px) {
    .grid { grid-template-columns: 1fr; }
    .phase-grid { grid-template-columns: repeat(2, 1fr); }
    body { padding: 12px; }
  }
</style>
</head>
<body>
<div class="container" id="app">
  <div class="loading">Loading dashboard...</div>
</div>
<script>
async function loadDashboard() {
  try {
    const res = await fetch('/api/status');
    const d = await res.json();
    render(d);
  } catch(e) {
    document.getElementById('app').innerHTML =
      '<div class="loading">Failed to connect. Is the dashboard server running?</div>';
  }
}

function render(d) {
  const app = document.getElementById('app');

  const allOk = !d.phases.find(p => p.status === 'failed');
  const badgeClass = allOk ? 'badge-ok' : 'badge-err';
  const badgeText = allOk ? 'All Systems Normal' : 'Issues Detected';

  const phaseStatus = s => ({
    completed: '<span class="phase-dot dot-completed"></span>',
    pending: '<span class="phase-dot dot-pending"></span>',
    failed: '<span class="phase-dot dot-failed"></span>',
    skipped: '<span class="phase-dot dot-skipped"></span>',
  }[s] || '<span class="phase-dot dot-pending"></span>');

  const mcpRows = Object.entries(d.mcp).map(([name, data]) => `
    <tr>
      <td>${name}</td>
      <td class="${'status-' + (data.status || 'unknown')}">${data.status || 'unknown'}</td>
      <td>${data.tools || '-'}</td>
    </tr>
  `).join('');

  const triggerRows = d.triggers.slice(-10).reverse().map(t => `
    <div class="trigger-entry">
      <span class="trigger-time">${(t.time || '').slice(11,19)}</span>
      <strong>${t.type || t.event || 'event'}</strong>
      ${t.phase ? 'phase ' + t.phase : ''}
      ${t.source ? 'from ' + t.source : ''}
      ${t.product ? '- ' + t.product : ''}
    </div>
  `).join('');

  const phaseRows = d.phases.map(p => `
    <div class="phase-item">
      ${phaseStatus(p.status)}
      <span>Phase ${p.num}: ${p.name}</span>
      <span class="phase-time">${p.status}</span>
    </div>
  `).join('');

  const scheduleRows = d.next_phases.map(p => `
    <div class="schedule-item">
      <span>${p.time} - ${p.name}</span>
    </div>
  `).join('');

  app.innerHTML = `
    <div class="header">
      <div>
        <h1>Business-OS <span class="badge ${badgeClass}">${badgeText}</span></h1>
        <div class="time">${d.today} &middot; Last updated: ${d.timestamp.slice(11,19)}</div>
      </div>
      <div>
        <span class="badge badge-info">${d.completed}/${d.total_phases} phases today</span>
        <span class="badge badge-info">${d.orchestrator.days_run} days automated</span>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Queue Items</h2>
        <div class="value">${d.queue.total}</div>
        <div class="label">across ${d.queue.days} content days</div>
      </div>
      <div class="card">
        <h2>Posts Today</h2>
        <div class="value">${d.posts.today}</div>
        <div class="label">${d.posts.all_time} all-time</div>
      </div>
      <div class="card">
        <h2>Content Days</h2>
        <div class="value">${d.content_days.length}</div>
        <div class="label">${d.queue.by_platform ? Object.keys(d.queue.by_platform).length : 0} platforms</div>
      </div>
      <div class="card">
        <h2>Last Full Cycle</h2>
        <div class="value">${d.orchestrator.last_full_run || 'never'}</div>
        <div class="label">${d.orchestrator.days_run} total automated days</div>
      </div>
      <div class="card">
        <h2>Daemon</h2>
        <div class="value">${d.daemon.status}</div>
        <div class="label">PID ${d.daemon.pid || '--'}&middot; up ${d.daemon.uptime || '--'}</div>
        <div style="font-size:11px;color:#484f58;margin-top:4px;">
          last: ${d.daemon.last_action || '--'} ${d.daemon.last_phase ? 'phase ' + d.daemon.last_phase : ''}
        </div>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Today's Phases</h2>
        <div class="phase-grid">${phaseRows}</div>
      </div>
      <div class="card">
        <h2>Next Scheduled</h2>
        ${scheduleRows || '<div style="color: #8b949e; font-size: 13px;">No more phases today</div>'}
      </div>
      <div class="card" style="max-height: 300px; overflow-y: auto;">
        <h2>Recent Triggers</h2>
        ${triggerRows || '<div style="color: #8b949e; font-size: 13px;">No recent triggers</div>'}
      </div>
    </div>

    ${mcpRows ? `
    <div class="card">
      <h2>MCP Server Health</h2>
      <table>
        <thead><tr><th>Server</th><th>Status</th><th>Tools</th></tr></thead>
        <tbody>${mcpRows}</tbody>
      </table>
    </div>
    ` : ''}

    <div class="footer">
      Business-OS &middot; Live data (refreshes every 5s) &middot;
      <a href="/api/status" style="color: #58a6ff;">JSON API</a>
    </div>
  `;
}

loadDashboard();
setInterval(loadDashboard, 5000);
</script>
</body>
</html>"""


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP handler for dashboard server."""

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/api/status":
            data = get_dashboard_data()
            self._send_json(200, data)
        elif path == "/" or path == "/index.html":
            self._send_html(200, DASHBOARD_HTML)
        elif path == "/health":
            self._send_json(200, {"status": "ok", "server": "Business-OS Dashboard"})
        else:
            self._send_json(404, {"error": "not found"})

    def _send_json(self, code: int, data: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def _send_html(self, code: int, html: str):
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description="Business-OS Dashboard Server")
    parser.add_argument("--port", type=int, default=9090, help="HTTP port (default: 9090)")
    args = parser.parse_args()

    print(f"[DASHBOARD] Business-OS Dashboard Server starting...")
    print(f"[DASHBOARD] Open http://localhost:{args.port} in your browser")
    print(f"[DASHBOARD] JSON API: http://localhost:{args.port}/api/status")
    print(f"[DASHBOARD] PID: {os.getpid()}")

    server = HTTPServer(("0.0.0.0", args.port), DashboardHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("[DASHBOARD] Shutting down")
        server.shutdown()


if __name__ == "__main__":
    main()
