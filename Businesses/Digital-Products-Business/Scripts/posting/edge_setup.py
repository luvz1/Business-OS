#!/usr/bin/env python3
"""
Edge Setup — one-time login setup for Medium, Reddit, and Quora.

Creates the dedicated Edge business profile and helps the user log into
all three platforms. Once logged in, sessions persist for automated posting.

Usage:
    python Scripts/posting/edge_setup.py      # Launch Edge and log in
    python Scripts/posting/edge_setup.py --verify   # Check login state

How it works:
    - Launches a dedicated Edge profile at .edge-business-profile/
    - Opens Medium, Reddit, and Quora in separate tabs
    - User logs in manually (one-time)
    - Sessions are saved in the profile for all future automated posts

After login is complete, run edge_poster.py to automate posting:
    python Scripts/posting/edge_poster.py --status
"""

import sys
import time
from pathlib import Path

DPB_ROOT = Path(__file__).resolve().parent.parent.parent
EDGE_PROFILE_DIR = DPB_ROOT / ".edge-business-profile"


def launch_and_login():
    """Launches Edge with the business profile for manual one-time login."""
    print(f"\n{'='*55}")
    print(f"  EDGE LOGIN SETUP")
    print(f"{'='*55}")
    print(f"  Profile: {EDGE_PROFILE_DIR}")
    print(f"\n  This will open Edge with a fresh business profile.")
    print(f"  Log into each platform in the tabs provided.")
    print(f"  Close the Edge window when done — sessions are saved.")
    print()

    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()
    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(EDGE_PROFILE_DIR),
        channel="msedge",
        headless=False,
        no_viewport=True,
        args=["--disable-blink-features=AutomationControlled"],
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"
        ),
    )

    # Open all 3 platforms in tabs
    page_reddit = context.new_page()
    page_reddit.goto("https://www.reddit.com/login", timeout=30000)
    print(f"  [1/3] Reddit login opened")

    page_quora = context.new_page()
    page_quora.goto("https://www.quora.com/", timeout=30000)
    print(f"  [2/3] Quora opened")

    page_medium = context.new_page()
    page_medium.goto("https://medium.com/", timeout=30000)
    print(f"  [3/3] Medium opened")

    print(f"\n{'='*55}")
    print(f"  [OK] All 3 platforms opened in Edge.")
    print(f"  Log into each tab, then close this window.")
    print(f"  This script will save the profile when you close Edge.")
    print(f"{'='*55}\n")

    # Keep alive and monitor for window close
    try:
        while True:
            time.sleep(60)
            # Check if the context still works
            try:
                _ = context.pages
            except Exception:
                print("  Browser closed. Exiting.")
                break
    except KeyboardInterrupt:
        print("\n  Exiting...")
    finally:
        try:
            context.close()
        except Exception:
            pass
        try:
            playwright.stop()
        except Exception:
            pass

    print(f"  Profile saved at: {EDGE_PROFILE_DIR}")
    print(f"  Ready for automated posting!")
    print(f"  Run: python Scripts/posting/edge_poster.py --platform all")
    return True


def verify_login():
    """Check which platforms are logged in."""
    print(f"\n{'='*55}")
    print(f"  VERIFYING LOGIN STATE")
    print(f"{'='*55}")

    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()

    try:
        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(EDGE_PROFILE_DIR),
            channel="msedge",
            headless=True,
            no_viewport=True,
            args=["--disable-blink-features=AutomationControlled"],
        )
    except Exception as e:
        print(f"  [XX] Failed to launch Edge: {e}")
        print(f"  Run 'python Scripts/posting/edge_setup.py' to log in first.")
        playwright.stop()
        return

    platforms = {
        "Reddit": "https://www.reddit.com/",
        "Quora": "https://www.quora.com/",
        "Medium": "https://medium.com/",
    }

    all_ok = True
    for name, url in platforms.items():
        try:
            page = context.new_page()
            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            time.sleep(3)
            page_text = page.text_content("body") or ""

            # Check if logged in by looking for login/signup prompts
            login_keywords = ["sign in", "log in", "get started"]
            is_logged_in = True
            for kw in login_keywords:
                if kw in page_text.lower()[:3000]:
                    is_logged_in = False
                    break

            status = "[OK] Logged in" if is_logged_in else "[XX] Not logged in"
            print(f"  {status} — {name}")
            if not is_logged_in:
                all_ok = False
            page.close()
        except Exception as e:
            print(f"  [XX] Error checking {name}: {e}")
            all_ok = False

    context.close()
    playwright.stop()

    if all_ok:
        print(f"\n  [OK] All platforms logged in — ready for automation!")
    else:
        print(f"\n  [!!]  Some platforms need login.")
        print(f"     Run: python Scripts/posting/edge_setup.py")

    return all_ok


if __name__ == "__main__":
    if "--verify" in sys.argv:
        verify_login()
    else:
        launch_and_login()
