"""
Sync live-metrics.json with actual posting logs.
Reads Analytics/posting-logs/post-log-*.jsonl and updates live-metrics.json with real counts.
No new architecture — just connects existing data.
"""
import json
from pathlib import Path
from datetime import datetime

DPB_ROOT = Path(__file__).resolve().parent.parent.parent
ANALYTICS_DIR = DPB_ROOT / "Analytics"
POSTING_LOGS_DIR = ANALYTICS_DIR / "posting-logs"
LIVE_METRICS = DPB_ROOT.parent.parent / "Analytics" / "live-metrics.json"
PUBLISH_LOG = ANALYTICS_DIR / "publish-log.jsonl"

def read_posting_logs():
    """Read all posting log files and return parsed entries."""
    entries = []
    if not POSTING_LOGS_DIR.exists():
        print(f"[WARN] Posting logs directory not found: {POSTING_LOGS_DIR}")
        return entries
    for log_file in sorted(POSTING_LOGS_DIR.glob("post-log-*.jsonl")):
        if not log_file.is_file():
            continue
        with open(log_file, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        print(f"[WARN] Skipping invalid JSON line in {log_file.name}")
    return entries

def read_publish_log():
    """Read the consolidated publish-log.jsonl if it exists."""
    entries = []
    if PUBLISH_LOG.exists():
        with open(PUBLISH_LOG, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass  # silently skip bad lines
    return entries

def update_metrics():
    # Read actual posting logs
    post_log_entries = read_posting_logs()
    publish_log_entries = read_publish_log()

    # Count successes per platform (from posting logs — the raw API results)
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    platform_counts = {}
    today_count = 0
    all_time_count = 0

    for entry in post_log_entries:
        platform = entry.get("platform", "unknown")
        status = entry.get("status", "unknown")
        ts = entry.get("timestamp", "")

        is_today = ts.startswith(today_str)

        if status == "success":
            all_time_count += 1
            platform_counts[platform] = platform_counts.get(platform, 0) + 1
            if is_today:
                today_count += 1

    # Also count from publish-log.jsonl for additional days
    for entry in publish_log_entries:
        day = entry.get("day", "")
        platform = entry.get("platform", "unknown")
        status = entry.get("status", "ok")
        ts = entry.get("timestamp", "")

        is_today = ts.startswith(today_str)

        if status == "ok":
            # Avoid double-counting today's entries already in posting logs
            if not is_today:
                all_time_count += 1
                platform_counts[platform] = platform_counts.get(platform, 0) + 1
            elif today_count == 0:
                # Only count if posting logs didn't have today's data
                today_count += 1
                all_time_count += 1
                platform_counts[platform] = platform_counts.get(platform, 0) + 1

    # Read current live-metrics.json
    if LIVE_METRICS.exists():
        with open(LIVE_METRICS, "r") as f:
            metrics = json.load(f)
    else:
        metrics = {}

    # Update only the posts section — leave other sections intact
    metrics["posts"] = {
        "today": today_count,
        "all_time": all_time_count,
        "by_platform": dict(sorted(platform_counts.items()))
    }
    metrics["last_synced"] = datetime.utcnow().isoformat() + "Z"

    # Write back
    with open(LIVE_METRICS, "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"[OK] live-metrics.json updated")
    print(f"     Today: {today_count} successful posts")
    print(f"     All-time: {all_time_count} successful posts")
    print(f"     By platform: {json.dumps(platform_counts)}")

if __name__ == "__main__":
    update_metrics()
