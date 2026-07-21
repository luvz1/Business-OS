#!/usr/bin/env python3
"""
Edge Browser Manager — persistent profile for automated social posting.

Manages a dedicated Microsoft Edge profile so login sessions persist
across scheduled task runs. The user logs into Medium, Reddit, and Quora
ONCE via edge_setup.py — after that, all posting scripts reuse those sessions.

Usage:
    python Scripts/posting/edge_browser.py --check       # Verify profile and sessions
    python Scripts/posting/edge_browser.py --launch      # Launch Edge with profile (interactive)
    python Scripts/posting/edge_browser.py --save-state  # Export storage state for debugging

Design:
    - Uses launch_persistent_context with channel="msedge"
    - Profile directory: .edge-business-profile in the DPB root
    - Cookies/sessions survive between runs
    - headless=False required (some sites detect headless)
    - auto_close=True for scheduled tasks (clean exit)
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Paths
DPB_ROOT = Path(__file__).resolve().parent.parent.parent
EDGE_PROFILE_DIR = DPB_ROOT / ".edge-business-profile"
LOGS_DIR = DPB_ROOT / "Analytics" / "posting-logs"

# Account config
REDDIT_USERNAME = "blueprintcalmmind"  # from .env
DEFAULT_SUBREDDIT = "Anxiety"

try:
    from dotenv import load_dotenv
    load_dotenv(DPB_ROOT / ".env", override=True)
    REDDIT_USERNAME = os.getenv("REDDIT_USERNAME", "blueprintcalmmind")
except ImportError:
    pass


def log(platform: str, status: str, detail: str = ""):
    """Log posting activity to daily log."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    log_file = LOGS_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = {"ok": "[OK]", "fail": "[FAIL]", "skip": "[SKIP]"}.get(status, "[?]")
    print(f"  {icon} {platform}: {detail}")


def get_edge_context(headless: bool = False):
    """Get a Playwright browser context connected to the persistent Edge profile.

    Uses 'channel=msedge' and the dedicated .edge-business-profile directory.
    This preserves login sessions across runs.

    Yields (context, browser) — caller must close() when done.
    Set headless=True only for tasks that don't need visual rendering.
    """
    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()
    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(EDGE_PROFILE_DIR),
        channel="msedge",
        headless=headless,
        no_viewport=True,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
        ],
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"
        ),
    )
    return context, playwright


def load_latest_queue() -> Optional[dict]:
    """Load the most recent day queue with manifest."""
    queue_base = DPB_ROOT / "Queue"
    day_dirs = sorted(
        [d for d in queue_base.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No queue directories found.")
        return None
    day_dir = day_dirs[0]
    manifest_path = day_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"  [X] No manifest in {day_dir.name}")
        return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {"dir": day_dir, "manifest": manifest}


def get_queue_files(platform: str) -> list[Path]:
    """Get all .md queue files for a specific platform from the latest queue."""
    queue = load_latest_queue()
    if not queue:
        return []
    platform_dir = queue["dir"] / platform
    if not platform_dir.exists():
        return []
    return sorted(platform_dir.glob("*.md"))


def parse_md_content(file_path: Path) -> dict:
    """Parse a platform queue .md file into structured content.

    Returns dict with:
        - title (str): first # heading
        - body (str): content after --- separator
        - platform (str): from metadata
        - category (str): from metadata
        - hashtags (list): from metadata
        - cta (str): from metadata
        - raw (str): full content
    """
    content = file_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    result = {
        "title": "",
        "body": "",
        "platform": "",
        "category": "",
        "topic": "",
        "hashtags": [],
        "cta": "",
        "raw": content,
    }

    # Parse first # as title
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("<!--"):
            result["title"] = stripped[2:].strip()
            break

    # Parse metadata (**Field:** value)
    in_meta = True
    meta_lines = []
    body_lines = []
    for line in lines:
        if line.strip().startswith("---") and in_meta:
            in_meta = False
            continue
        if in_meta:
            meta_lines.append(line)
        else:
            body_lines.append(line)

    for line in meta_lines:
        stripped = line.strip()
        if stripped.startswith("**Platform:**"):
            result["platform"] = stripped.replace("**Platform:**", "").strip().lower()
        elif stripped.startswith("**Category:**"):
            result["category"] = stripped.replace("**Category:**", "").strip().lower()
        elif stripped.startswith("**Topic:**"):
            result["topic"] = stripped.replace("**Topic:**", "").strip()
        elif stripped.startswith("**Hashtags:**"):
            tags = stripped.replace("**Hashtags:**", "").strip()
            result["hashtags"] = [t.strip() for t in tags.split("#") if t.strip()]
        elif stripped.startswith("**CTA:**"):
            result["cta"] = stripped.replace("**CTA:**", "").strip()
        elif stripped.startswith("**Title:**"):
            result["title"] = stripped.replace("**Title:**", "").strip()

    result["body"] = "\n".join(body_lines).strip()
    return result


def check_edge_profile():
    """Check the status of the Edge business profile."""
    EDGE_PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\n{'='*55}")
    print(f"  EDGE BUSINESS PROFILE")
    print(f"{'='*55}")
    print(f"  Profile: {EDGE_PROFILE_DIR}")

    # Check if profile has data
    has_data = any(EDGE_PROFILE_DIR.iterdir()) if EDGE_PROFILE_DIR.exists() else False
    if has_data:
        print(f"  Status: ✅ Profile exists with data")
        # Check for cookie files (indicates login state)
        cookies = list(EDGE_PROFILE_DIR.rglob("Cookies")) + list(EDGE_PROFILE_DIR.rglob("Network/Cookies"))
        print(f"  Cookie stores: {len(cookies)}")
        # Show profile size
        total_size = sum(f.stat().st_size for f in EDGE_PROFILE_DIR.rglob("*") if f.is_file())
        size_mb = total_size / 1024 / 1024
        print(f"  Profile size: {size_mb:.1f} MB")
    else:
        print(f"  Status: ⚠️ Empty — run edge_setup.py to log in")
        print(f"  Run: python Scripts/posting/edge_setup.py")

    # Try to detect if sessions are live
    print(f"\n  To verify login state, run with --verify-sessions")
    print()
    return has_data


def verify_sessions():
    """Launch Edge and check which platforms are logged in."""
    print(f"\n{'='*55}")
    print(f"  VERIFYING SESSION STATE")
    print(f"{'='*55}")

    try:
        context, pw = get_edge_context(headless=True)
    except Exception as e:
        print(f"  ❌ Failed to launch Edge: {e}")
        return

    platforms = {
        "Reddit": "https://www.reddit.com/",
        "Quora": "https://www.quora.com/",
        "Medium": "https://medium.com/",
    }

    sessions = {}
    for name, url in platforms.items():
        try:
            page = context.new_page()
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            time.sleep(3)
            page_text = page.text_content("body") or ""

            # Determine if logged in by checking for login prompts
            login_keywords = ["sign in", "log in", "get started"]
            is_logged_in = True
            for kw in login_keywords:
                if kw in page_text.lower()[:3000]:
                    is_logged_in = False
                    break

            sessions[name] = is_logged_in
            status = "✅ Logged in" if is_logged_in else "❌ Not logged in"
            print(f"  {status} — {name}")
            page.close()
        except Exception as e:
            sessions[name] = False
            print(f"  ❌ Error checking {name}: {e}")

    context.close()
    pw.stop()

    all_ok = all(sessions.values())
    if all_ok:
        print(f"\n  ✅ All platforms logged in — ready for automation!")
    else:
        missing = [k for k, v in sessions.items() if not v]
        print(f"\n  ⚠️  Run edge_setup.py to log into: {', '.join(missing)}")
        print(f"     python Scripts/posting/edge_setup.py")

    return sessions


def launch_browser():
    """Launch Edge with the business profile (interactive login session)."""
    print(f"\n  Launching Edge with Business-OS profile...")
    print(f"  Profile: {EDGE_PROFILE_DIR}")
    print(f"  Log into Medium, Reddit, and Quora in this window.")
    print(f"  Close the window when done — sessions will be saved.")
    print()

    try:
        context, pw = get_edge_context(headless=False)
        page = context.new_page()
        page.goto("https://www.reddit.com/")
        print(f"  Edge opened. Log into platforms, then close this script with Ctrl+C.")
        # Keep alive until user closes
        try:
            while True:
                time.sleep(60)
                # Check if page context died
                try:
                    _ = page.title
                except Exception:
                    print("  Browser window closed. Exiting.")
                    break
        except KeyboardInterrupt:
            print("\n  Exiting...")
        finally:
            context.close()
            pw.stop()
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        return False
    return True


def export_storage_state():
    """Export storage state from the Edge profile for debugging."""
    print(f"\n  Exporting storage state...")
    try:
        context, pw = get_edge_context(headless=True)
        state = context.storage_state()
        output_path = DPB_ROOT / "Analytics" / "edge-storage-state.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
        origin_count = len(state.get("origins", []))
        cookie_count = len(state.get("cookies", []))
        print(f"  Exported: {output_path}")
        print(f"  Cookies: {cookie_count}")
        print(f"  Origins: {origin_count}")
        context.close()
        pw.stop()
        return True
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Edge Browser Manager")
    parser.add_argument("--check", action="store_true", help="Check profile status")
    parser.add_argument("--launch", action="store_true", help="Launch Edge with profile (interactive)")
    parser.add_argument("--verify-sessions", action="store_true", help="Check which platforms are logged in")
    parser.add_argument("--save-state", action="store_true", help="Export storage state for debugging")
    args = parser.parse_args()

    if args.check:
        check_edge_profile()
    elif args.verify_sessions:
        verify_sessions()
    elif args.save_state:
        export_storage_state()
    elif args.launch:
        launch_browser()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
