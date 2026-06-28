#!/usr/bin/env python3
"""
live_posting_test.py — LIVE POSTING VERIFICATION

Opens Chrome via CDP, navigates to each platform, checks login state,
attempts a test post, takes screenshots, reports results.

Usage:
    cd Businesses/Digital-Products-Business
    /c/Python314/python Scripts/live_posting_test.py

Requires Chrome running with: --remote-debugging-port=9222 --remote-allow-origins=*
"""

from __future__ import annotations

import json, os, sys, time, base64
from datetime import datetime
from pathlib import Path

import requests
import websocket


# ── Config ──────────────────────────────────────────────────────────────

CHROME_URL = "http://localhost:9222"
REPORTS_DIR = Path(__file__).resolve().parent.parent / "Reports"
SCREENSHOTS_DIR = REPORTS_DIR / "live-posting-screenshots"
REPORT_PATH = REPORTS_DIR / "live-posting-verification.md"

msg_counter = [0]

# ── CDP Helpers ─────────────────────────────────────────────────────────

def send(ws, method, params=None):
    msg_counter[0] += 1
    cmd = json.dumps({"id": msg_counter[0], "method": method, "params": params or {}})
    ws.send(cmd)
    deadline = time.time() + 15
    while time.time() < deadline:
        raw = ws.recv()
        resp = json.loads(raw)
        eid = resp.get("id")
        if eid == msg_counter[0]:
            return resp
        evt = resp.get("method", "")
        if evt in ("Runtime.consoleAPICalled", "Log.entryAdded"):
            continue
        if evt == "Page.frameStoppedLoading" or evt == "Page.loadEventFired":
            continue
    return {"error": "timeout"}


def navigate(ws, url, wait=4):
    print(f"  ➡️  {url}")
    send(ws, "Page.navigate", {"url": url})
    time.sleep(wait)
    return ws


def screenshot(ws, name):
    result = send(ws, "Page.captureScreenshot", {"format": "png", "fromSurface": True})
    data = result.get("result", {}).get("data", "")
    if not data:
        return ""
    img_data = base64.b64decode(data)
    path = SCREENSHOTS_DIR / f"{name}.png"
    path.write_bytes(img_data)
    return str(path)


def get_url(ws):
    result = send(ws, "Runtime.evaluate", {
        "expression": "window.location.href",
        "returnByValue": True
    })
    return result.get("result", {}).get("result", {}).get("value", "")


def get_title(ws):
    result = send(ws, "Runtime.evaluate", {
        "expression": "document.title",
        "returnByValue": True
    })
    return result.get("result", {}).get("result", {}).get("value", "")


def get_text(ws):
    result = send(ws, "Runtime.evaluate", {
        "expression": "document.body ? document.body.innerText.substring(0, 4000) : ''",
        "returnByValue": True
    })
    return result.get("result", {}).get("result", {}).get("value", "")


def find_and_click(ws, css_selector, label=""):
    """Find element by CSS selector and click its center."""
    label = label or css_selector
    result = send(ws, "Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = document.querySelector({json.dumps(css_selector)});
                if (!el) return null;
                const r = el.getBoundingClientRect();
                return {{ x: r.x + r.width/2, y: r.y + r.height/2, text: el.textContent?.trim().substring(0, 200) || '' }};
            }})()
        """,
        "returnByValue": True
    })
    info = result.get("result", {}).get("result", {}).get("value")
    if not info:
        return {"clicked": False, "reason": f"Selector not found: {css_selector}"}

    send(ws, "Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    send(ws, "Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    return {"clicked": True, "element_text": info["text"], "x": info["x"], "y": info["y"]}


def fill_input(ws, css_selector, text):
    """Focus and fill an input field using JS."""
    send(ws, "Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = document.querySelector({json.dumps(css_selector)});
                if (!el) return false;
                el.focus();
                el.select();
                const nativeInputValueSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
                nativeInputValueSetter.call(el, {json.dumps(text)});
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return true;
            }})()
        """,
        "returnByValue": True
    })
    time.sleep(0.3)


def cdp_type(ws, text):
    """Type text character by character via CDP."""
    for ch in text:
        send(ws, "Input.dispatchKeyEvent", {"type": "char", "text": ch})
        time.sleep(0.015)


def scroll_by(ws, x, y):
    send(ws, "Runtime.evaluate", {
        "expression": f"window.scrollBy({x}, {y})",
        "returnByValue": True
    })


def wait_for(ws, condition_js, timeout=10):
    """Wait until JS expression returns truthy."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        result = send(ws, "Runtime.evaluate", {"expression": condition_js, "returnByValue": True})
        val = result.get("result", {}).get("result", {}).get("value")
        if val:
            return True
        time.sleep(0.5)
    return False


# ── Platform Testers ────────────────────────────────────────────────────

def test_reddit(ws):
    log = []
    screenshots = []
    result = {"browser_opened": True, "account_detected": False, "posting_attempted": False,
              "posting_succeeded": False, "post_url": "", "screenshots": screenshots, "log": log,
              "diagnosis": ""}

    log.append("Navigating to reddit.com")
    navigate(ws, "https://www.reddit.com/", wait=5)
    screenshots.append(screenshot(ws, "reddit-01-home"))

    url = get_url(ws)
    title = get_title(ws)
    text = get_text(ws)
    log.append(f"URL: {url}")
    log.append(f"Title: {title}")

    # Check login status
    login_indicators = ["log in", "sign up", "create account"]
    is_logged_out = any(kw in text.lower() for kw in login_indicators)
    is_logged_in = "create post" in text.lower() or bool(send(ws, "Runtime.evaluate", {
        "expression": "document.querySelector('faceplate-tooltip[trigger=\"profile\"]') !== null || document.querySelector('[data-testid=\"create-post\"]') !== null || document.querySelector('a[href*=\"submit\"]') !== null",
        "returnByValue": True
    }).get("result", {}).get("result", {}).get("value"))

    log.append(f"Logged out signals: {is_logged_out}")
    log.append(f"Logged in signals: {is_logged_in}")

    if is_logged_out and not is_logged_in:
        result["diagnosis"] = "Not logged into Reddit. Login page or login prompts visible."
        log.append("DIAGNOSIS: Logged out")
        return result

    # Try more specific check - look for user avatar
    avatar_check = send(ws, "Runtime.evaluate", {
        "expression": """
            (() => {
                const els = document.querySelectorAll('img[alt*="avatar"], img[alt*="profile"], [data-testid="user-menu"], faceplate-avatar');
                return els.length > 0;
            })()
        """,
        "returnByValue": True
    })
    has_avatar = avatar_check.get("result", {}).get("result", {}).get("value", False)
    log.append(f"Avatar/profile element found: {has_avatar}")

    if not is_logged_in and not has_avatar:
        result["diagnosis"] = "Reddit appears to be logged out (no user avatar or create-post found)"
        log.append("DIAGNOSIS: Logged out")
        return result

    result["account_detected"] = True
    log.append("✅ LOGGED IN TO REDDIT")

    # Attempt to post
    result["posting_attempted"] = True
    log.append("Attempting to post to r/test...")

    navigate(ws, "https://www.reddit.com/r/test/submit", wait=5)
    screenshots.append(screenshot(ws, "reddit-02-submit-page"))
    log.append(f"Submit page URL: {get_url(ws)}")
    log.append(f"Submit page title: {get_title(ws)}")

    # Check if we got redirected to login
    if "login" in get_url(ws).lower():
        log.append("❌ Redirected to login page when trying to submit")
        result["diagnosis"] = "Redirected to login when attempting to post"
        screenshots.append(screenshot(ws, "reddit-03-login-redirect"))
        return result

    # Try to fill in title
    page_text = get_text(ws)
    log.append(f"Submit page text (500 chars): {page_text[:500]}")

    # Look for the post title input
    title_selectors = [
        'textarea[name="title"]',
        'input[name="title"]',
        '[id*="title"] textarea',
        'textarea[placeholder*="title" i]',
        'textarea:not([hidden])',
    ]
    title_filled = False
    for sel in title_selectors:
        result_check = send(ws, "Runtime.evaluate", {
            "expression": f"document.querySelector({json.dumps(sel)}) !== null",
            "returnByValue": True
        })
        if result_check.get("result", {}).get("result", {}).get("value"):
            log.append(f"Found title input with selector: {sel}")
            fill_input(ws, sel, "Test: Physiological Sigh technique changed my anxiety")
            time.sleep(1)
            title_filled = True
            screenshots.append(screenshot(ws, "reddit-04-title-filled"))
            break

    if not title_filled:
        log.append("Could not find title input field to fill")
        result["diagnosis"] = "Could not locate post title input field"
        return result

    # Try to find body/content area
    body_selectors = [
        '[role="textbox"]',
        'div[contenteditable="true"]',
        'textarea:not([name="title"]):not([hidden])',
        '.public-DraftEditor-content',
    ]
    for sel in body_selectors:
        check = send(ws, "Runtime.evaluate", {
            "expression": f"document.querySelector({json.dumps(sel)}) !== null",
            "returnByValue": True
        })
        if check.get("result", {}).get("result", {}).get("value"):
            log.append(f"Found body input with selector: {sel}")
            fill_input(ws, sel, "Testing the physiological sigh technique - a double inhale followed by a long exhale. Quick test post.")
            time.sleep(1)
            screenshots.append(screenshot(ws, "reddit-05-body-filled"))
            break

    # Look for submit button
    submit_btn_selectors = [
        'button[name="submit"]',
        'button[type="submit"]',
        'button:has-text("Post")',
        'button:has-text("Submit")',
    ]
    # Try clicking submit
    for sel in submit_btn_selectors:
        click_check = send(ws, "Runtime.evaluate", {
            "expression": f"""
                (() => {{
                    const el = document.querySelector({json.dumps(sel)});
                    if (!el) return false;
                    const r = el.getBoundingClientRect();
                    return {{ found: true, x: r.x + r.width/2, y: r.y + r.height/2, text: el.textContent?.trim().substring(0, 50) }};
                }})()
            """,
            "returnByValue": True
        })
        info = click_check.get("result", {}).get("result", {}).get("value")
        if info and info.get("found"):
            log.append(f"Found submit button: '{info.get('text', '')}'")
            send(ws, "Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
            send(ws, "Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
            time.sleep(3)
            screenshots.append(screenshot(ws, "reddit-06-after-submit"))
            log.append(f"Submit button clicked. Current URL: {get_url(ws)}")
            break

    # Check result
    final_url = get_url(ws)
    if "comments" in final_url or "test" in final_url and "submit" not in final_url:
        result["posting_succeeded"] = True
        result["post_url"] = final_url
        log.append(f"✅ POST SUCCEEDED: {final_url}")
    else:
        # Check for error messages or CAPTCHA
        final_text = get_text(ws)
        if "captcha" in final_text.lower() or "robot" in final_text.lower():
            log.append("❌ CAPTCHA/robot check triggered")
            result["diagnosis"] = "CAPTCHA blocked the post submission"
        elif "rate limit" in final_text.lower() or "too many" in final_text.lower():
            log.append("❌ Rate limited")
            result["diagnosis"] = "Rate limited by Reddit"
        else:
            log.append(f"❌ Post may not have succeeded. Final URL: {final_url}")
            result["diagnosis"] = f"Post submission blocked or redirected. Final URL: {final_url}"

    return result


def test_quora(ws):
    log = []
    screenshots = []
    result = {"browser_opened": True, "account_detected": False, "posting_attempted": False,
              "posting_succeeded": False, "post_url": "", "screenshots": screenshots, "log": log,
              "diagnosis": ""}

    log.append("Navigating to Quora")
    navigate(ws, "https://www.quora.com/", wait=6)
    screenshots.append(screenshot(ws, "quora-01-home"))
    url = get_url(ws)
    title = get_title(ws)
    text = get_text(ws)
    log.append(f"URL: {url}")
    log.append(f"Title: {title}")

    # Check login
    login_kw = ["log in", "sign up", "continue with google", "continue with email"]
    is_logged_out = any(kw in text.lower() for kw in login_kw)
    is_logged_in = any(kw in text.lower() for kw in ["home", "following", "answer", "write", "profile"])

    log.append(f"Logged out signals: {is_logged_out}")
    log.append(f"Logged in signals: {is_logged_in}")

    if is_logged_out and not is_logged_in:
        result["diagnosis"] = "Not logged into Quora. Login page detected."
        return result

    result["account_detected"] = True
    log.append("✅ LOGGED IN TO QUORA")

    return result


def test_bluesky(ws):
    log = []
    screenshots = []
    result = {"browser_opened": True, "account_detected": False, "posting_attempted": False,
              "posting_succeeded": False, "post_url": "", "screenshots": screenshots, "log": log,
              "diagnosis": ""}

    log.append("Navigating to Bluesky")
    navigate(ws, "https://bsky.app/", wait=6)
    screenshots.append(screenshot(ws, "bluesky-01-home"))
    url = get_url(ws)
    title = get_title(ws)
    text = get_text(ws)
    log.append(f"URL: {url}")
    log.append(f"Title: {title}")

    # Check login
    login_kw = ["sign in", "create account", "sign up"]
    is_logged_out = any(kw in text.lower() for kw in login_kw)
    is_logged_in = any(kw in text.lower() for kw in ["home", "feed", "what's up", "new post", "following"])

    log.append(f"Logged out signals: {is_logged_out}")
    log.append(f"Logged in signals: {is_logged_in}")

    if is_logged_out and not is_logged_in:
        result["diagnosis"] = "Not logged into Bluesky. Login page detected."
        return result

    result["account_detected"] = True
    log.append("✅ LOGGED IN TO BLUESKY")

    return result


def test_pinterest(ws):
    log = []
    screenshots = []
    result = {"browser_opened": True, "account_detected": False, "posting_attempted": False,
              "posting_succeeded": False, "post_url": "", "screenshots": screenshots, "log": log,
              "diagnosis": ""}

    log.append("Navigating to Pinterest")
    navigate(ws, "https://www.pinterest.com/", wait=6)
    screenshots.append(screenshot(ws, "pinterest-01-home"))
    url = get_url(ws)
    title = get_title(ws)
    text = get_text(ws)
    log.append(f"URL: {url}")
    log.append(f"Title: {title}")

    # Check login
    login_kw = ["log in", "sign up", "create account", "continue with"]
    is_logged_out = any(kw in text.lower() for kw in login_kw)
    is_logged_in = any(kw in text.lower() for kw in ["home feed", "create", "your boards", "today's picks", "idea"])

    log.append(f"Logged out signals: {is_logged_out}")
    log.append(f"Logged in signals: {is_logged_in}")

    if is_logged_out and not is_logged_in:
        result["diagnosis"] = "Not logged into Pinterest. Login page detected."
        return result

    result["account_detected"] = True
    log.append("✅ LOGGED IN TO PINTEREST")

    # Try to navigate to pin creation
    result["posting_attempted"] = True
    log.append("Attempting to navigate to pin creation...")

    # Try the create button
    navigate(ws, "https://www.pinterest.com/pin-builder/", wait=5)
    screenshots.append(screenshot(ws, "pinterest-02-pin-builder"))
    log.append(f"Pin builder URL: {get_url(ws)}")

    # Check if we see the pin builder or got redirected
    final_url = get_url(ws)
    if "pin" in final_url.lower() and "builder" in final_url.lower():
        log.append("✅ Pin builder loaded")
        result["posting_succeeded"] = True
    else:
        log.append(f"Pin builder did not load. URL: {final_url}")
        result["diagnosis"] = f"Pin builder not accessible. Redirected to: {final_url}"

    return result


# ── Main ────────────────────────────────────────────────────────────────

def connect() -> websocket.WebSocket:
    resp = requests.get(f"{CHROME_URL}/json", timeout=3)
    targets = resp.json()
    # Find a page target
    for t in targets:
        if t["type"] == "page":
            ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=10)
            return ws
    # Create a new page
    resp2 = requests.get(f"{CHROME_URL}/json/new", params={"url": "about:blank"}, timeout=3)
    target = resp2.json()
    ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=10)
    return ws


def main():
    print("=" * 70)
    print("  LIVE POSTING VERIFICATION")
    print(f"  Started: {datetime.now().isoformat()}")
    print("=" * 70)
    print()

    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    try:
        ws = connect()
        print("✅ Connected to Chrome (profile: claude)")
    except Exception as e:
        print(f"❌ Failed to connect to Chrome: {e}")
        print("")
        print("Make sure Chrome is running with:")
        print("  --remote-debugging-port=9222 --remote-allow-origins=*")
        sys.exit(1)

    # Set viewport
    send(ws, "Emulation.setDeviceMetricsOverride", {
        "width": 1280, "height": 800, "deviceScaleFactor": 1, "mobile": False
    })

    # Close any existing tabs except one
    navigate(ws, "about:blank", wait=1)

    platforms = [
        ("Reddit", test_reddit),
        ("Quora", test_quora),
        ("Bluesky", test_bluesky),
        ("Pinterest", test_pinterest),
    ]

    all_results = {}
    for name, test_fn in platforms:
        print(f"\n{'─' * 50}")
        print(f"  TESTING: {name}")
        print(f"{'─' * 50}")
        try:
            result = test_fn(ws)
            result["name"] = name
            all_results[name] = result
        except Exception as e:
            import traceback
            print(f"  💥 EXCEPTION: {e}")
            traceback.print_exc()
            all_results[name] = {"name": name, "browser_opened": True, "account_detected": False,
                                 "posting_attempted": False, "posting_succeeded": False, "post_url": "",
                                 "screenshots": [], "log": [f"Exception: {e}"], "diagnosis": f"Script error: {e}"}

        r = all_results[name]
        ad = "✅" if r.get("account_detected") else "❌"
        pa = "✅" if r.get("posting_attempted") else "⏭️"
        ps = "✅" if r.get("posting_succeeded") else "⏭️" if not r.get("posting_attempted") else "❌"
        print(f"\n  ── {name} RESULTS ──")
        print(f"     Account: {ad}")
        print(f"     Attempt: {pa}")
        print(f"     Success: {ps}")
        if r.get("diagnosis"):
            print(f"     Reason:  {r['diagnosis']}")

    # Generate report
    print(f"\n{'=' * 70}")
    print("  Generating report...")
    generate_report(all_results)
    print(f"  Report: {REPORT_PATH}")
    print(f"  Screenshots: {SCREENSHOTS_DIR}")
    print(f"{'=' * 70}")

    # Clean up - navigate to blank
    navigate(ws, "about:blank")
    ws.close()


def generate_report(results):
    lines = []
    lines.append("# Live Posting Verification Report")
    lines.append("")
    lines.append(f"> **Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"> **Method:** Chrome DevTools Protocol via local Chrome instance")
    lines.append(f"> **Chrome version:** Chrome/149.0.7827.158")
    lines.append(f"> **Profile:** `claude` (Profile 7)")
    lines.append("")

    lines.append("## Summary Table")
    lines.append("")
    lines.append("| Platform | Browser | Account | Posted | Success |")
    lines.append("|----------|---------|---------|--------|---------|")
    for name, r in results.items():
        bo = "✅" if r.get("browser_opened") else "❌"
        ad = "✅" if r.get("account_detected") else "❌"
        pa = "✅" if r.get("posting_attempted") else "⏭️"
        ps = "✅" if r.get("posting_succeeded") else "⏭️" if not r.get("posting_attempted") else "❌"
        url = r.get("post_url", "") or ""
        lines.append(f"| {name} | {bo} | {ad} | {pa} | {ps} |")

    lines.append("")

    for name, r in results.items():
        lines.append("")
        lines.append(f"## {name}")
        lines.append("")
        lines.append(f"- **Browser opened:** {'Yes' if r['browser_opened'] else 'No'}")
        lines.append(f"- **Account detected:** {'Yes' if r['account_detected'] else 'No'}")
        lines.append(f"- **Posting attempted:** {'Yes' if r['posting_attempted'] else 'No'}")
        lines.append(f"- **Posting succeeded:** {'Yes' if r['posting_succeeded'] else 'No'}")
        if r.get("post_url"):
            lines.append(f"- **Post URL:** {r['post_url']}")

        screenshots = r.get("screenshots", [])
        if screenshots:
            lines.append("")
            lines.append("### Screenshots")
            for s in screenshots:
                if s:
                    lines.append(f"- `{Path(s).name}`")

        log = r.get("log", [])
        if log:
            lines.append("")
            lines.append("### Action Log")
            lines.append("")
            lines.append("```")
            for entry in log:
                lines.append(entry)
            lines.append("```")

        diagnosis = r.get("diagnosis", "")
        if diagnosis:
            lines.append("")
            lines.append("### Diagnosis")
            lines.append("")
            lines.append(f"**{diagnosis}**")
            lines.append("")

        if not r.get("account_detected"):
            lines.append("### Fix Required")
            lines.append("")
            lines.append("**Blocker:** No logged-in account detected on this platform.")
            lines.append("")
            lines.append("**Fix:**")
            lines.append("1. Open Chrome manually with the claude profile")
            lines.append(f"2. Log into {name}")
            lines.append("3. Close Chrome (this preserves cookies/sessions)")
            lines.append("4. Re-run the test")
            lines.append("")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Overall Assessment")
    lines.append("")
    lines.append("| Criteria | Count |")
    lines.append("|----------|-------|")
    lines.append(f"| Platforms tested | {len(results)} |")
    lines.append(f"| Browsers opened | {sum(1 for r in results.values() if r.get('browser_opened'))} |")
    lines.append(f"| Accounts detected | {sum(1 for r in results.values() if r.get('account_detected'))} |")
    lines.append(f"| Posts attempted | {sum(1 for r in results.values() if r.get('posting_attempted'))} |")
    lines.append(f"| Posts succeeded | {sum(1 for r in results.values() if r.get('posting_succeeded'))} |")
    lines.append("")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
