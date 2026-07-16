#!/usr/bin/env python3
"""
Slot Executor — Fires the right publishing actions for each time slot.
Called by Windows Task Scheduler at each scheduled time.

Usage:
    python Scripts/posting/slot_executor.py --time 07:00
    python Scripts/posting/slot_executor.py --time 12:30
    python Scripts/posting/slot_executor.py --time flex     # all flex slots at once
    python Scripts/posting/slot_executor.py --list          # show all slots
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
DPB = ROOT / "Businesses" / "Digital-Products-Business"
LOG_DIR = DPB / "Analytics" / "posting-logs"
WOOP_POSTER = DPB / "Scripts" / "posting" / "woopsocial_post.py"
BUFFER_POSTER = DPB / "Scripts" / "posting" / "buffer_poster.py"
DIRECT_BLUESKY = DPB / "Scripts" / "posting" / "direct_bluesky_poster.py"
EDGE_POSTER = DPB / "Scripts" / "posting" / "edge_poster.py"
OUTBOX_DIR = DPB / "Production" / "Content-Factory" / "output" / "buffer-outbox"

PYTHON = sys.executable

# ── Schedule Definition ──────────────────────────────────────────────────────

SLOTS = {
    "06:30": {
        "name": "Morning Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "buffer", "platform": "bluesky", "now": True},
        ],
    },
    "07:00": {
        "name": "Morning Launch",
        "actions": [
            {"type": "woop", "platform": "tiktok"},
            {"type": "story", "platform": "instagram"},
        ],
    },
    "09:00": {
        "name": "Late Morning Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "woop", "platform": "pinterest"},
        ],
    },
    "10:00": {
        "name": "YouTube #1",
        "actions": [
            {"type": "buffer", "platform": "youtube", "now": True},
        ],
    },
    "11:00": {
        "name": "Midday Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "buffer", "platform": "bluesky", "now": True},
        ],
    },
    "12:00": {
        "name": "Instagram Reel (Video)",
        "actions": [
            {"type": "reel", "platform": "instagram"},
        ],
    },
    "12:30": {
        "name": "TikTok #2",
        "actions": [
            {"type": "woop", "platform": "tiktok"},
        ],
    },
    "13:30": {
        "name": "Early Afternoon Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "woop", "platform": "pinterest"},
        ],
    },
    "15:00": {
        "name": "Afternoon Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "buffer", "platform": "bluesky", "now": True},
        ],
    },
    "17:00": {
        "name": "Evening Push",
        "actions": [
            {"type": "woop", "platform": "tiktok"},
            {"type": "story", "platform": "instagram"},
        ],
    },
    "18:00": {
        "name": "YouTube #2",
        "actions": [
            {"type": "buffer", "platform": "youtube", "now": True},
        ],
    },
    "18:30": {
        "name": "Evening Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "woop", "platform": "pinterest"},
        ],
    },
    "20:00": {
        "name": "TikTok #4",
        "actions": [
            {"type": "woop", "platform": "tiktok"},
        ],
    },
    "21:00": {
        "name": "Instagram Story #4",
        "actions": [
            {"type": "story", "platform": "instagram"},
        ],
    },
    "22:00": {
        "name": "Night Flex",
        "actions": [
            {"type": "edge", "platforms": ["medium", "reddit", "quora"]},
            {"type": "buffer", "platform": "bluesky", "now": True},
        ],
    },
}

# ── Edge URLs for each platform ──────────────────────────────────────────────

EDGE_URLS = {
    "medium": "https://medium.com/new-story",
    "reddit": "https://www.reddit.com/r/Anxiety/submit",
    "quora": "https://www.quora.com/answer",
}


def log_slot(slot_time: str, status: str, detail: str = ""):
    """Log slot execution."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now().isoformat(),
        "slot": slot_time,
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / "slot-executor-log.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = {"ok": "[OK]", "fail": "[FAIL]", "skip": "[SKIP]"}.get(status, "[?]")
    print(f"  {icon} slot={slot_time} status={status} {detail}")


# ── Buffer Outbox Helpers ──────────────────────────────────────────────────────

OUTBOX_PLACEHOLDER_URL = "<PUBLIC_URL_REQUIRED>"


def _find_outbox(platform: str) -> Optional[Path]:
    """Find the newest unprocessed outbox file for the given platform."""
    pattern = f"{platform}_*.json"
    files = sorted(OUTBOX_DIR.glob(pattern))
    return files[-1] if files else None


def _read_outbox(filepath: Path) -> dict:
    """Parse an outbox JSON file and return the parsed content."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _archive_outbox(filepath: Path) -> None:
    """Move a processed outbox file to the archive directory."""
    archive_dir = filepath.parent / "archived"
    archive_dir.mkdir(parents=True, exist_ok=True)
    filepath.rename(archive_dir / filepath.name)


def run_edge_post(platforms: list[str]) -> bool:
    """Post to Edge-based platforms (Medium, Reddit, Quora) via edge_poster.py.

    Each platform is handled sequentially — posts to each, logs results.
    """
    all_ok = True
    for platform in platforms:
        if platform not in ("medium", "reddit", "quora"):
            print(f"  [SKIP] Unknown Edge platform: {platform}")
            continue
        cmd = [PYTHON, str(EDGE_POSTER), "--platform", platform]
        print(f"  >> Running: {' '.join(cmd)}")
        result = subprocess.run(cmd)
        if result.returncode == 0:
            log_slot("edge", "ok", f"{platform} posted")
        else:
            log_slot("edge", "fail", f"{platform} exit={result.returncode}")
            all_ok = False
    return all_ok


def run_woop(platform: str) -> bool:
    """Run woopsocial_post.py for a given platform.
    Instagram content uses action types 'story' and 'reel' (not 'woop'),
    so this function only handles tiktok, pinterest, etc."""
    cmd = [PYTHON, str(WOOP_POSTER), "--platform", platform]
    print(f"  >> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode == 0:
        log_slot("woop", "ok", f"{platform} posted")
        return True
    else:
        log_slot("woop", "fail", f"{platform} exit={result.returncode}")
        return False


def run_story() -> bool:
    """Post an Instagram Story from the queue."""
    # Stories come from the instagram/ directory in the queue
    cmd = [PYTHON, str(WOOP_POSTER), "--platform", "story"]
    print(f"  >> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode == 0:
        log_slot("story", "ok", "Instagram Story posted")
        return True
    else:
        log_slot("story", "fail", f"exit={result.returncode}")
        return False


def run_reel() -> bool:
    """Post an Instagram Reel (video) from the queue."""
    cmd = [PYTHON, str(WOOP_POSTER), "--platform", "instagram"]
    print(f"  >> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    if result.returncode == 0:
        log_slot("reel", "ok", "Instagram Reel posted")
        return True
    else:
        log_slot("reel", "fail", f"exit={result.returncode}")
        return False


def run_buffer(platform: str, now: bool = True) -> bool:
    """Run buffer_poster.py for a given platform (Bluesky, YouTube).

    Reads content from the buffer-outbox directory so buffer_poster.py receives
    the actual text, title, and media links generated by publishing_bridge.py.
    On success the outbox file is archived; on failure it stays for retry.
    """
    outbox = _find_outbox(platform)
    if not outbox:
        log_slot("buffer", "skip", f"No outbox file found for {platform}")
        return True  # Not an error — nothing to do this cycle

    data = _read_outbox(outbox)
    content = data.get("content", {})
    media = data.get("media", {})
    bmcp = data.get("buffer_mcp", {})
    bmcp_assets = bmcp.get("assets", [])

    # ── Build CLI args ─────────────────────────────────────────────────────
    text = (content.get("text") or "").strip()

    if platform == "youtube":
        title = (content.get("title") or "").strip()
        # Determine the video public URL
        video_url = ""
        if bmcp_assets and "video" in bmcp_assets[0]:
            video_url = (bmcp_assets[0]["video"].get("url") or "").strip()
        if not video_url or video_url == OUTBOX_PLACEHOLDER_URL:
            log_slot("buffer", "skip",
                     f"YouTube outbox {outbox.name} — no public video URL yet")
            return True

        if not title and not text:
            log_slot("buffer", "skip",
                     f"YouTube outbox {outbox.name} — empty title and text")
            return True

        cmd = [
            PYTHON, str(BUFFER_POSTER),
            "--platform", "youtube",
            "--title", title or text[:80],
            "--link", video_url,
        ]
        if text:
            cmd.extend(["--text", text])
        if now:
            cmd.append("--now")

    else:  # bluesky / other Buffer platforms
        if not text:
            log_slot("buffer", "skip",
                     f"Bluesky outbox {outbox.name} — no text content")
            return True

        cmd = [
            PYTHON, str(BUFFER_POSTER),
            "--platform", platform,
            "--text", text,
        ]
        if now:
            cmd.append("--now")

        # Attach a public image URL if available
        image_url = ""
        public_url = (media.get("public_url") or "").strip()
        if public_url:
            image_url = public_url
        elif bmcp_assets and "image" in bmcp_assets[0]:
            image_url = (bmcp_assets[0]["image"].get("url") or "").strip()
        if image_url:
            cmd.extend(["--link", image_url])

    # ── Execute ────────────────────────────────────────────────────────────
    print(f"  >> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd)

    if result.returncode == 0:
        log_slot("buffer", "ok", f"{platform} posted ({outbox.name})")
        _archive_outbox(outbox)
        return True
    else:
        log_slot("buffer", "fail", f"{platform} exit={result.returncode}")
        return False


# ── Action Dispatch ──────────────────────────────────────────────────────────

def execute_action(action: dict) -> bool:
    """Execute a single action based on its type."""
    atype = action.get("type")

    if atype == "edge":
        platforms = action.get("platforms", [])
        if platforms:
            print(f"    Edge Automation → {', '.join(platforms)}")
            return run_edge_post(platforms)
        return True

    elif atype == "woop":
        platform = action.get("platform", "")
        print(f"    WoopSocial → {platform}")
        return run_woop(platform)

    elif atype == "story":
        print(f"    Instagram Story")
        return run_story()

    elif atype == "reel":
        print(f"    Instagram Reel")
        return run_reel()

    elif atype == "buffer":
        platform = action.get("platform", "")
        now = action.get("now", True)
        print(f"    Buffer → {platform}")
        return run_buffer(platform, now)

    else:
        print(f"    [SKIP] Unknown action type: {atype}")
        return False


def execute_slot(slot_time: str) -> bool:
    """Execute all actions for a given time slot."""
    if slot_time not in SLOTS:
        print(f"  [X] Unknown slot: {slot_time}")
        return False

    slot = SLOTS[slot_time]
    print(f"\n{'='*55}")
    print(f"  SLOT {slot_time} — {slot['name']}")
    print(f"{'='*55}")

    all_ok = True
    for action in slot["actions"]:
        if not execute_action(action):
            all_ok = False

    status = "ok" if all_ok else "partial"
    log_slot(slot_time, status, slot["name"])
    print(f"  >> Slot {slot_time} complete: {status}\n")
    return all_ok


def list_slots():
    """Print all configured slots."""
    print(f"\n{'='*55}")
    print(f"  PUBLISHING SCHEDULE — All Slots")
    print(f"{'='*55}\n")
    for time_key in sorted(SLOTS.keys()):
        slot = SLOTS[time_key]
        actions_desc = []
        for a in slot["actions"]:
            atype = a.get("type")
            if atype == "edge":
                actions_desc.append(f"Edge({','.join(a['platforms'])})")
            elif atype == "woop":
                actions_desc.append(f"Woop({a['platform']})")
            elif atype == "story":
                actions_desc.append("Woop(Instagram Story)")
            elif atype == "reel":
                actions_desc.append("Woop(Instagram Reel)")
            elif atype == "buffer":
                actions_desc.append(f"Buffer({a['platform']})")
        print(f"  {time_key:>5s} — {slot['name']:30s} {', '.join(actions_desc)}")
    print()


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Publishing Slot Executor")
    parser.add_argument("--time", type=str, help="Time slot to execute (HH:MM format)")
    parser.add_argument("--list", action="store_true", help="List all configured slots")
    args = parser.parse_args()

    if args.list:
        list_slots()
        return

    if args.time:
        if args.time == "flex":
            # Run ALL flex slots
            flex_times = [t for t in sorted(SLOTS.keys()) if "Flex" in SLOTS[t]["name"]]
            print(f"\n  Running {len(flex_times)} flex slots...")
            for ft in flex_times:
                execute_slot(ft)
        else:
            execute_slot(args.time)
        return

    # Default: run the current time slot
    now = datetime.now().strftime("%H:%M")
    # Round to nearest configured slot
    configured = sorted(SLOTS.keys())
    closest = max([t for t in configured if t <= now], default=configured[0])
    execute_slot(closest)


if __name__ == "__main__":
    main()
