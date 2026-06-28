"""Content queue manager — create, track, and manage daily content posts."""
import json
import csv
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

BUSINESS_OS = Path(r"C:\Users\tnduk\Business-OS")
QUEUE_DIR = BUSINESS_OS / "Businesses" / "Digital-Products-Business" / "Queue"
TRACKING_DIR = BUSINESS_OS / "Tracking"
TRACKING_DIR.mkdir(parents=True, exist_ok=True)

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

POST_LOG = TRACKING_DIR / "post-log.csv"

def _init_post_log():
    """Create the post log if it doesn't exist."""
    if not POST_LOG.exists():
        POST_LOG.write_text(
            "timestamp,date,platform,content_type,content_preview,url,status\n",
            encoding="utf-8"
        )

def log_post(platform: str, content_type: str, content_preview: str,
             url: Optional[str] = None, status: str = "posted"):
    """Log a posted item to the CSV tracker."""
    _init_post_log()
    now = datetime.now(timezone.utc)
    with open(POST_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            now.isoformat(),
            now.strftime("%Y-%m-%d"),
            platform,
            content_type,
            content_preview[:100],
            url or "",
            status
        ])

def get_today_log() -> list:
    """Get all posts logged today."""
    _init_post_log()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []
    with open(POST_LOG, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("date") == today:
                results.append(row)
    return results

def get_daily_post_count(platform: Optional[str] = None) -> int:
    """Count posts today, optionally filtered by platform."""
    posts = get_today_log()
    if platform:
        return sum(1 for p in posts if p.get("platform") == platform)
    return len(posts)

def get_tracking_summary() -> dict:
    """Get a summary of all posting activity."""
    _init_post_log()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    total = 0
    platform_counts = {}
    today_posts = []

    with open(POST_LOG, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total += 1
            plat = row.get("platform", "unknown")
            platform_counts[plat] = platform_counts.get(plat, 0) + 1
            if row.get("date") == today:
                today_posts.append(row)

    return {
        "total_posts_all_time": total,
        "total_today": len(today_posts),
        "platform_breakdown": platform_counts,
        "today_posts": today_posts,
    }

if __name__ == "__main__":
    summary = get_tracking_summary()
    print("== Post Tracker ==")
    print(f"All-time posts: {summary['total_posts_all_time']}")
    print(f"Today: {summary['total_today']}")
    print(f"\nPlatforms:")
    for plat, count in sorted(summary['platform_breakdown'].items()):
        print(f"  {plat}: {count}")
    print(f"\nToday's posts:")
    for p in summary['today_posts']:
        print(f"  [{p['time']}] {p['platform']} → {p['content_preview'][:50]}")
