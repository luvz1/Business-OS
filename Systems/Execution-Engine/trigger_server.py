#!/usr/bin/env python3
"""Business-OS Trigger Server -- Real-time webhook handler + file watcher.

Listens for external events and triggers orchestrator phases on demand.
Runs alongside daemon.py and dashboard_server.py.

Endpoints:
  POST /webhook/gumroad     -- New Gumroad purchase
  POST /webhook/github      -- GitHub event (push, PR, issue)
  POST /webhook/generic     -- Generic JSON webhook
  POST /trigger/phase       -- Manually trigger a phase {"phase": 3}
  POST /trigger/event       -- Named event {"event": "new_customer"}
  GET  /health              -- Health check
  GET  /status              -- Recent triggers and events

File watcher monitors Queue/ for new day directories and content files.
"""

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ORCHESTRATOR = Path(__file__).resolve().parent / "orchestrator.py"
MONITOR = Path(__file__).resolve().parent / "monitor.py"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
TRIGGER_LOG = Path(__file__).resolve().parent / ".trigger-log.json"

# Load trigger log
def load_log() -> list:
    if TRIGGER_LOG.exists():
        try:
            return json.loads(TRIGGER_LOG.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []

def append_log(entry: dict):
    log_data = load_log()
    log_data.append(entry)
    log_data = log_data[-500:]  # keep last 500
    TRIGGER_LOG.write_text(json.dumps(log_data, indent=2), encoding="utf-8")


def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[TRIGGER][{ts}] {msg}")


def run_orchestrator(phase: int = None):
    """Run orchestrator for a specific phase or full cycle."""
    log(f"Event firing: orchestrator phase={phase or 'full'}")
    try:
        args = [sys.executable, str(ORCHESTRATOR)]
        if phase:
            args.extend(["--phase", str(phase)])
        else:
            args.append("--force")
        result = subprocess.run(args, capture_output=True, text=True, timeout=300)
        status = "completed" if result.returncode == 0 else "failed"
        log(f"  Orchestrator result: {status}")
        return status
    except subprocess.TimeoutExpired:
        log("  Orchestrator timed out")
        return "timeout"
    except Exception as e:
        log(f"  Orchestrator error: {e}")
        return "error"


def run_monitor():
    """Run a health check cycle."""
    try:
        subprocess.run(
            [sys.executable, str(MONITOR)],
            capture_output=True, text=True, timeout=60,
        )
    except Exception:
        pass


OSS = ["linux", "darwin", "windows"]


class TriggerHandler(BaseHTTPRequestHandler):
    """HTTP request handler for trigger webhooks."""

    def log_message(self, format, *args):
        """Suppress default HTTP log, use ours."""
        pass

    def _send_json(self, code: int, data: dict):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _read_body(self) -> dict:
        content_len = int(self.headers.get("Content-Length", 0))
        if content_len == 0:
            return {}
        raw = self.rfile.read(content_len)
        try:
            return json.loads(raw.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return {"_raw": raw.decode("utf-8", errors="replace")}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/health":
            self._send_json(200, {
                "status": "ok",
                "server": "Business-OS Trigger Server",
                "time": datetime.now().isoformat(),
            })
        elif path == "/status":
            logs = load_log()
            self._send_json(200, {
                "total_triggers": len(logs),
                "recent": logs[-50:],
            })
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self):
        path = self.path.split("?")[0]
        body = self._read_body()

        result = self._route_webhook(path, body)
        self._send_json(result.get("code", 200), result)

    def _route_webhook(self, path: str, body: dict) -> dict:
        ts = datetime.now().isoformat()

        # -- Trigger a phase manually ---------------------------------
        if path == "/trigger/phase":
            phase = body.get("phase")
            if not phase:
                return {"code": 400, "error": "missing 'phase' field"}
            threading.Thread(target=run_orchestrator, args=(phase,), daemon=True).start()
            append_log({"type": "trigger_phase", "phase": phase, "time": ts, "body": body})
            return {"code": 200, "status": "triggered", "phase": phase}

        # -- Named event ----------------------------------------------
        elif path == "/trigger/event":
            event = body.get("event", "unknown")
            log(f"Event received: {event}")
            append_log({"type": "event", "event": event, "time": ts, "body": body})

            # Map events to phases
            event_map = {
                "new_customer": 6,       # Customer Success
                "new_purchase": 6,       # Customer Success
                "new_refund": 6,         # Customer Success
                "content_ready": 4,      # Distribution
                "daily_report": 9,       # Reporting
                "sale": 5,               # Sales
                "new_affiliate": 5,      # Sales
                "negative_review": 6,    # Customer Success
                "github_push": None,     # Full cycle
                "startup": None,         # Full cycle
            }

            phase = event_map.get(event)
            if phase:
                threading.Thread(target=run_orchestrator, args=(phase,), daemon=True).start()
                return {"code": 200, "status": "triggered", "phase": phase, "event": event}
            elif event in event_map:
                threading.Thread(target=run_orchestrator, daemon=True).start()
                return {"code": 200, "status": "triggered", "phase": "full", "event": event}
            else:
                log(f"  Unmapped event: {event}, running health check")
                threading.Thread(target=run_monitor, daemon=True).start()
                return {"code": 200, "status": "health_check", "event": event}

        # -- Gumroad webhook ------------------------------------------
        elif path == "/webhook/gumroad":
            sale = body.get("sale", {})
            email = sale.get("email", "unknown")
            product = sale.get("product_name", "unknown")
            log(f"Gumroad sale: {product} -> {email}")
            append_log({"type": "gumroad_sale", "product": product, "email": email, "time": ts})

            # New purchase -> trigger customer success + sales
            threading.Thread(target=run_orchestrator, args=(6,), daemon=True).start()
            return {"code": 200, "status": "processed", "action": "new_customer"}

        # -- GitHub webhook -------------------------------------------
        elif path == "/webhook/github":
            event_type = self.headers.get("X-GitHub-Event", "push")
            repo = body.get("repository", {}).get("full_name", "unknown")
            log(f"GitHub event: {event_type} on {repo}")
            append_log({"type": "github", "event": event_type, "repo": repo, "time": ts})
            return {"code": 200, "status": "logged"}

        # -- Generic webhook ------------------------------------------
        elif path == "/webhook/generic":
            source = body.get("source", "unknown")
            log(f"Generic webhook from {source}")
            append_log({"type": "generic_webhook", "source": source, "time": ts, "body": body})

            # Try to auto-map based on source/type
            auto_run = body.get("auto_run", body.get("trigger", None))
            if auto_run:
                threading.Thread(target=run_orchestrator, daemon=True).start()
            return {"code": 200, "status": "received", "source": source}

        else:
            return {"code": 404, "error": f"unknown endpoint: {path}"}


class FileWatcher(threading.Thread):
    """Monitor Queue/ for new day directories and content."""

    def __init__(self, interval: float = 10.0):
        super().__init__(daemon=True)
        self.interval = interval
        self._known_dirs = set()
        self._known_files = set()
        self._stopped = threading.Event()

    def run(self):
        log(f"File watcher started (interval={self.interval}s)")
        QUEUE_DIR.mkdir(parents=True, exist_ok=True)

        # Seed known state
        self._refresh()

        while not self._stopped.is_set():
            time.sleep(self.interval)
            try:
                self._check_for_new()
            except Exception as e:
                log(f"File watcher error: {e}")

    def _refresh(self):
        """Record current state of Queue directory."""
        if not QUEUE_DIR.exists():
            return
        for d in QUEUE_DIR.iterdir():
            if d.is_dir() and d.name.startswith("day-"):
                self._known_dirs.add(str(d))
                for f in d.iterdir():
                    if f.is_file():
                        self._known_files.add(str(f))

    def _check_for_new(self):
        """Detect new day directories or content files."""
        if not QUEUE_DIR.exists():
            return

        new_dirs = []
        new_files = []
        for d in QUEUE_DIR.iterdir():
            if d.is_dir() and d.name.startswith("day-"):
                d_str = str(d)
                if d_str not in self._known_dirs:
                    self._known_dirs.add(d_str)
                    new_dirs.append(d.name)
                else:
                    # Check for new files in existing dir
                    for f in d.iterdir():
                        f_str = str(f)
                        if f.is_file() and f_str not in self._known_files:
                            self._known_files.add(f_str)
                            new_files.append(f.name)

        if new_dirs:
            log(f"New content directories detected: {', '.join(new_dirs)}")
            # Content ready -> trigger distribution
            if self.server and hasattr(self.server, 'pending_events'):
                self.server.pending_events.append("content_ready")

        if new_files:
            log(f"New content files detected: {', '.join(new_files[:5])}")

    def stop(self):
        self._stopped.set()


def main():
    parser = argparse.ArgumentParser(description="Business-OS Trigger Server")
    parser.add_argument("--port", type=int, default=8080, help="HTTP port (default: 8080)")
    parser.add_argument("--watch-interval", type=float, default=10.0, help="File watcher interval (seconds)")
    args = parser.parse_args()

    log("=" * 50)
    log("BUSINESS-OS TRIGGER SERVER")
    log(f"Port: {args.port}")
    log(f"PID: {os.getpid()}")
    log("=" * 50)

    # Start file watcher
    watcher = FileWatcher(interval=args.watch_interval)
    watcher.start()

    # Start HTTP server
    server = HTTPServer(("0.0.0.0", args.port), TriggerHandler)
    server.pending_events = []
    watcher.server = server

    log(f"Listening on http://0.0.0.0:{args.port}")
    log(f"  POST /trigger/phase     - Trigger a phase")
    log(f"  POST /trigger/event     - Trigger a named event")
    log(f"  POST /webhook/gumroad   - Gumroad purchase webhook")
    log(f"  POST /webhook/github    - GitHub webhook")
    log(f"  POST /webhook/generic   - Generic webhook")
    log(f"  GET  /health            - Health check")
    log(f"  GET  /status            - Trigger log")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("Shutting down")
        watcher.stop()
        server.shutdown()


if __name__ == "__main__":
    main()
