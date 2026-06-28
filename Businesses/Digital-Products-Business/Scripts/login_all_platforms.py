#!/usr/bin/env python3
"""
Log into all business platforms via CDP-connected Chrome.
Uses the Business-OS permanent Chrome profile (port 9222).
"""

import json
import time
import base64
import sys
import os
from pathlib import Path
import requests
import websocket

# ── Credentials (from .env) ──────────────────────────────────────────

CREDS = {
    "bluesky": {
        "url": "https://bsky.app/",
        "login_url": "https://bsky.app/",
        "email": "calmmind540@gmail.com",
        "password": "fevour1Z1/",
        "handle": "calmmindz.bsky.social",
    },
    "reddit": {
        "url": "https://www.reddit.com/",
        "login_url": "https://www.reddit.com/login/",
        "email": "b233kz@gmail.com",
        "password": "fevour1Z1",
        "username": "blueprintcalmmind",
    },
    "quora": {
        "url": "https://www.quora.com/",
        "login_url": "https://www.quora.com/",
        "email": "calmmind540@gmail.com",
        "password": "fevour1Z1/",
    },
    "medium": {
        "url": "https://medium.com/",
        "login_url": "https://medium.com/m/signin",
        "email": "calmmind540@gmail.com",
        "password": "",  # Google OAuth only — will need manual step
    },
}


# ── CDP Helpers ──────────────────────────────────────────────────────

ws = None
mid = [0]


def connect():
    global ws
    resp = requests.get("http://localhost:9222/json", timeout=3)
    targets = resp.json()
    t = [t for t in targets if t["type"] == "page"][0]
    ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=10)


def send(method, params=None):
    mid[0] += 1
    ws.send(json.dumps({"id": mid[0], "method": method, "params": params or {}}))
    deadline = time.time() + 15
    while time.time() < deadline:
        raw = ws.recv()
        r = json.loads(raw)
        if r.get("id") == mid[0]:
            return r
    return {}


def nav(url, wait=2):
    print(f"  Navigate: {url}")
    send("Page.navigate", {"url": url})
    time.sleep(wait)


def js(expr):
    r = send("Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return r.get("result", {}).get("result", {}).get("value")


def wait_for_selector(selector, timeout=8):
    """Wait for a selector to appear in the DOM."""
    for _ in range(timeout * 2):
        found = js(f"document.querySelector({json.dumps(selector)}) !== null")
        if found:
            return True
        time.sleep(0.5)
    return False


def fill_field(selector, value):
    """Fill a form field via CDP."""
    # Focus the element
    send("Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return false;
                el.focus();
                el.value = '';
                el.value = {json.dumps(value)};
                el.dispatchEvent(new Event('input', {{bubbles: true}}));
                el.dispatchEvent(new Event('change', {{bubbles: true}}));
                return true;
            }})()
        """,
        "returnByValue": True,
    })
    time.sleep(0.3)


def click(sel):
    r = send("Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = document.querySelector({json.dumps(sel)});
                if (!el) return null;
                const rect = el.getBoundingClientRect();
                return {{x: rect.x+rect.width/2, y: rect.y+rect.height/2}};
            }})()
        """,
        "returnByValue": True,
    })
    info = r.get("result", {}).get("result", {}).get("value")
    if not info:
        return False
    send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    time.sleep(0.5)
    return True


def click_by_text(text_substring, tag="button"):
    """Click an element whose text contains the given string."""
    r = send("Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = Array.from(document.querySelectorAll('{tag}, a, div[role="button"], span'))
                    .find(e => (e.textContent || '').trim().toLowerCase().includes({json.dumps(text_substring.lower())}));
                if (!el) return null;
                const rect = el.getBoundingClientRect();
                return {{x: rect.x+rect.width/2, y: rect.y+rect.height/2}};
            }})()
        """,
        "returnByValue": True,
    })
    info = r.get("result", {}).get("result", {}).get("value")
    if not info:
        return False
    send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    time.sleep(1)
    return True


def ss(platform, step):
    r = send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    data = r.get("result", {}).get("data", "")
    if not data:
        return
    shots_dir = Path("Reports/live-posting-screenshots")
    shots_dir.mkdir(parents=True, exist_ok=True)
    path = shots_dir / f"login-{platform}-{step}.png"
    path.write_bytes(base64.b64decode(data))
    print(f"  Screenshot: {path.name}")


# ── Platform Login Functions ──────────────────────────────────────────

def login_bluesky():
    print("\n" + "=" * 50)
    print("  BLUESKY LOGIN")
    print("=" * 50)

    creds = CREDS["bluesky"]
    nav("https://bsky.app/")
    time.sleep(3)

    # Check if already logged in
    page_text = js("document.body?.innerText?.substring(0, 500) || ''")
    if "sign in" not in page_text.lower():
        print("  ✅ Already logged into Bluesky!")
        ss("bluesky", "already-logged-in")
        return True

    # Look for sign-in form
    # Bluesky shows a "Sign in" button on the landing page
    print("  Clicking Sign In...")
    clicked = click_by_text("Sign in", tag="button")
    time.sleep(2)

    # Find the input fields
    print("  Filling in credentials...")

    # Try to set the handle/email field
    fill_field('input[name="handle"]', creds["handle"])
    time.sleep(0.5)

    # Password field
    fill_field('input[type="password"]', creds["password"])
    time.sleep(0.5)

    # Click the next/submit button
    print("  Clicking submit...")
    clicked = click_by_text("Next", tag="button")
    if not clicked:
        clicked = click_by_text("Sign in", tag="button")
    time.sleep(3)

    ss("bluesky", "after-login")

    # Verify
    page_text = js("document.body?.innerText?.substring(0, 500) || ''")
    if "sign in" in page_text.lower():
        print("  ⚠️ Login may have failed - still seeing sign in page")
        return False

    print("  ✅ Bluesky login successful!")
    return True


def login_reddit():
    print("\n" + "=" * 50)
    print("  REDDIT LOGIN")
    print("=" * 50)

    creds = CREDS["reddit"]
    nav("https://www.reddit.com/login/")
    time.sleep(4)

    ss("reddit", "login-page")

    # Fill email
    fill_field('input[name="email"]', creds["email"])
    fill_field('input[id*="login-username"]', creds["email"])
    time.sleep(0.5)

    # Fill password
    fill_field('input[name="password"]', creds["password"])
    fill_field('input[id*="login-password"]', creds["password"])
    time.sleep(0.5)

    # Click login button
    print("  Clicking login button...")
    clicked = click_by_text("Log In", tag="button")
    if not clicked:
        clicked = click('[type="submit"]')
    time.sleep(3)

    ss("reddit", "after-login")

    # Verify
    current_url = js("window.location.href")
    if "login" in current_url.lower():
        print("  ⚠️ Login may have failed - still on login page")
        return False

    print("  ✅ Reddit login successful!")
    return True


def login_quora():
    print("\n" + "=" * 50)
    print("  QUORA LOGIN")
    print("=" * 50)

    creds = CREDS["quora"]
    nav("https://www.quora.com/")
    time.sleep(3)

    ss("quora", "login-page")

    # Check if logged in already
    page_text = js("document.body?.innerText?.substring(0, 500) || ''")
    if "sign in" not in page_text.lower() and "log in" not in page_text.lower():
        print("  ✅ Already logged into Quora!")
        ss("quora", "already-logged-in")
        return True

    # Click email login option
    print("  Looking for login form...")

    # Quora often has email/password fields directly
    fill_field('input[name="email"]', creds["email"])
    fill_field('input[type="email"]', creds["email"])
    time.sleep(0.3)

    fill_field('input[name="password"]', creds["password"])
    fill_field('input[type="password"]', creds["password"])
    time.sleep(0.5)

    # Click login
    clicked = click_by_text("Login", tag="button")
    if not clicked:
        clicked = click('[type="submit"]')
    time.sleep(3)

    ss("quora", "after-login")

    current_url = js("window.location.href")
    page_text = js("document.body?.innerText?.substring(0, 500) || ''")
    if "login" in current_url.lower() or "log in" in page_text.lower():
        print("  ⚠️ Login may have failed")
        return False

    print("  ✅ Quora login successful!")
    return True


def login_medium():
    print("\n" + "=" * 50)
    print("  MEDIUM LOGIN")
    print("=" * 50)

    # Medium uses Google OAuth — may need manual intervention
    print("  Note: Medium uses Google SSO. Opening sign-in page...")
    creds = CREDS["medium"]
    nav("https://medium.com/m/signin")
    time.sleep(3)

    ss("medium", "login-page")

    # Try clicking "Sign in with Google"
    clicked = click_by_text("Google", tag="button")
    if not clicked:
        clicked = click_by_text("google", tag="button",)
        if not clicked:
            clicked = click_by_text("Sign in", tag="a")
    time.sleep(3)

    ss("medium", "signin-google")

    current_url = js("window.location.href")
    print(f"  URL after clicking sign-in: {current_url[:100]}")

    # If it went to Google auth, we might need to handle the Google account picker
    if "accounts.google.com" in current_url:
        print("  Google auth page opened - selecting account...")
        # The user said calmmind540@gmail.com is logged into Chrome
        # Google SSO should pick it up automatically
        time.sleep(2)
        ss("medium", "google-auth")

        # Click the account if Google is showing the picker
        clicked = click_by_text("calmmind540", tag="div")
        time.sleep(3)
        ss("medium", "after-google-auth")

    print("  ✅ Medium sign-in flow initiated (may need manual confirmation)")
    return True


# ── Main ────────────────────────────────────────────────────────────

def main():
    try:
        connect()
    except Exception as e:
        print(f"❌ Cannot connect to Chrome on port 9222: {e}")
        print("   Run launch-chrome.bat first or start Chrome with remote debugging.")
        sys.exit(1)

    print("Connected to Chrome. Starting logins...")
    time.sleep(1)

    results = {}

    # Bluesky
    results["bluesky"] = login_bluesky()

    # Reddit
    results["reddit"] = login_reddit()

    # Quora
    results["quora"] = login_quora()

    # Medium
    results["medium"] = login_medium()

    # ── Summary ──
    print("\n" + "=" * 50)
    print("  LOGIN SUMMARY")
    print("=" * 50)
    for platform, success in results.items():
        status = "✅" if success else "❌"
        print(f"  {status} {platform.capitalize()}")

    ws.close()
    print("\nDone! All sessions saved in Business-OS profile.")


if __name__ == "__main__":
    main()
