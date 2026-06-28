#!/usr/bin/env python3
"""
Browser Session Manager — persistent Chrome profile launcher.

Opens Chrome with the Claude/Business-OS profile (Profile 7)
with remote debugging enabled. Use this before any browser automation.

Usage:
    python Scripts/browser_session.py          # Launch Chrome profile
    python Scripts/browser_session.py --check  # Verify profile is running
    python Scripts/browser_session.py --status # Show logged-in accounts
"""

import argparse
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]

# Permanent Business-OS Chrome profile — uses non-default user-data-dir
# so Chrome remote debugging works (Chrome requires non-default dir for --remote-debugging-port)
BUSINESS_PROFILE_DIR = r"C:\Users\tnduk\Business-OS\.chrome-business-profile"


def find_chrome():
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    return None


def launch():
    chrome = find_chrome()
    if not chrome:
        print("❌ Chrome not found at any expected path.")
        return False

    args = [
        chrome,
        f'--user-data-dir="{BUSINESS_PROFILE_DIR}"',
        "--remote-debugging-port=9222",
        "--remote-allow-origins=*",
        "--no-first-run",
        "--hide-crash-restore-bubble",
    ]

    print(f"Launching Chrome with Business-OS profile")
    print(f"   Profile: {BUSINESS_PROFILE_DIR}")
    print(f"   Debug port: 9222")
    subprocess.Popen(args, shell=True)
    time.sleep(2)
    return True


def check():
    try:
        resp = urllib.request.urlopen("http://localhost:9222/json/version", timeout=3)
        data = json.loads(resp.read().decode())
        print(f"Chrome running on port 9222")
        print(f"   Browser: {data.get('Browser', '?')}")
        print(f"   User Data: {data.get('user-data-dir', '?')}")
        if data.get('user-data-dir', '') == BUSINESS_PROFILE_DIR:
            print(f"   Correct profile active")
        else:
            print(f"   Warning: Different profile active")
        return True
    except Exception as e:
        print(f"Chrome not reachable on port 9222: {e}")
        return False


def status():
    if not check():
        return

    try:
        resp = urllib.request.urlopen("http://localhost:9222/json", timeout=3)
        targets = json.loads(resp.read().decode())
        print(f"\n📊 Connected targets: {len(targets)}")

        # Get a page to check login state
        pages = [t for t in targets if t.get("type") == "page"]
        if pages:
            url = pages[0].get("url", "about:blank")
            title = pages[0].get("title", "?")
            print(f"   Active page: {title}")
            print(f"   URL: {url[:100]}")
    except Exception as e:
        print(f"❌ Status check failed: {e}")


def main():
    parser = argparse.ArgumentParser(description="Browser session manager")
    parser.add_argument("--check", action="store_true", help="Check if Chrome is running")
    parser.add_argument("--status", action="store_true", help="Show logged-in accounts")
    parser.add_argument("--launch", action="store_true", default=True, help="Launch Chrome (default)")
    args = parser.parse_args()

    if args.check:
        check()
    elif args.status:
        status()
    else:
        launch()
        time.sleep(1)
        check()


if __name__ == "__main__":
    main()
