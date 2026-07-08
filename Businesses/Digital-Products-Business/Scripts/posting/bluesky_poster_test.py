#!/usr/bin/env python3
"""
Attempt a real post to Bluesky via CDP-connected Chrome.
"""
import json, time, base64
from pathlib import Path
import requests, websocket

SHOTS = Path("Reports/live-posting-screenshots")
SHOTS.mkdir(parents=True, exist_ok=True)

# Connect
resp = requests.get("http://localhost:9222/json", timeout=3)
targets = resp.json()
t = [t for t in targets if t["type"] == "page"][0]
ws = websocket.create_connection(t["webSocketDebuggerUrl"], timeout=10)
mid = [0]

def send(method, params=None):
    mid[0] += 1
    ws.send(json.dumps({"id": mid[0], "method": method, "params": params or {}}))
    deadline = time.time() + 15
    while time.time() < deadline:
        raw = ws.recv()
        r = json.loads(raw)
        if r.get("id") == mid[0]:
            return r

def nav(url, wait=5):
    print(f"  Navigate: {url}")
    send("Page.navigate", {"url": url})
    time.sleep(wait)

def ss(name):
    r = send("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    data = r.get("result", {}).get("data", "")
    if not data:
        return
    path = SHOTS / f"{name}.png"
    path.write_bytes(base64.b64decode(data))
    print(f"  Screenshot: {path.name} ({len(data)} bytes)")

def js(expr):
    r = send("Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return r.get("result", {}).get("result", {}).get("value")

def title():
    return js("document.title")

def text():
    return js("document.body?.innerText?.substring(0,3000) || ''")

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
        "returnByValue": True
    })
    info = r.get("result", {}).get("result", {}).get("value")
    if not info:
        return False
    send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    time.sleep(0.5)
    return True

def click_by_text(text_substring):
    """Click an element whose text content contains the given string."""
    r = send("Runtime.evaluate", {
        "expression": f"""
            (() => {{
                const el = Array.from(document.querySelectorAll('div[role="button"], button, a'))
                    .find(e => (e.textContent || '').trim().toLowerCase().includes({json.dumps(text_substring.lower())}));
                if (!el) return null;
                const rect = el.getBoundingClientRect();
                return {{x: rect.x+rect.width/2, y: rect.y+rect.height/2, text: (el.textContent||'').trim().substring(0,60)}};
            }})()
        """,
        "returnByValue": True
    })
    info = r.get("result", {}).get("result", {}).get("value")
    if not info:
        print(f"  No clickable with text containing '{text_substring}'")
        return False
    print(f"  Clicking element with text: '{info.get('text','')}'")
    send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": info["x"], "y": info["y"], "button": "left", "clickCount": 1})
    time.sleep(0.5)
    return True

print("=" * 60)
print("  BLUESKY LIVE POST TEST")
print("=" * 60)

nav("https://bsky.app/", wait=4)
ss("01-bluesky-home")
print(f"  Title: {title()}")

# Verify logged in
page_text = text()
if "sign in" in page_text.lower() and "create account" in page_text.lower():
    print("  ❌ NOT LOGGED IN. Aborting.")
    ws.close()
    exit(1)

print("  ✅ Logged in to Bluesky")

# Step 1: Click "New Post" button
# Bluesky desktop: the compose button is in the left sidebar or floating
print("\n  Step 1: Clicking New Post button...")

# Try aria-label first
clicked = click('[aria-label="New Post"]')
if not clicked:
    # Try data-testid
    clicked = click('[data-testid="compose"]')
if not clicked:
    # Try to find button with text "New Post"
    clicked = click_by_text("New Post")
if not clicked:
    # Try the floating compose button (at bottom-right on desktop)
    clicked = click('[data-tooltip="New Post"]')

if not clicked:
    print("  ❌ Could not find New Post button")
    # Check what's available
    all_btns = js("""
        Array.from(document.querySelectorAll('div[role="button"], button, a[role="button"]'))
            .map(e => ({
                text: (e.textContent||'').trim().substring(0,40),
                aria: e.getAttribute('aria-label')||'',
                testid: e.getAttribute('data-testid')||'',
                tag: e.tagName
            }))
            .filter(e => e.text || e.aria)
            .slice(0, 15)
    """)
    print(f"  Available interactive elements: {json.dumps(all_btns, indent=2)[:1000]}")
else:
    print("  ✅ New Post button clicked")
    time.sleep(2)
    ss("02-bluesky-composer")

# Step 2: Find the text editor and type
print("\n  Step 2: Looking for text input...")

# Check what's available for input
editor_info = js("""
    (() => {
        const inputs = [];
        const ce = document.querySelector('[contenteditable="true"]');
        if (ce) inputs.push({type: 'contenteditable', placeholder: ce.getAttribute('placeholder')||'', text: ce.textContent?.trim()?.substring(0,40)||''});
        const ta = document.querySelector('textarea');
        if (ta) inputs.push({type: 'textarea', placeholder: ta.getAttribute('placeholder')||''});
        const ph = document.querySelectorAll('[placeholder]');
        ph.forEach(el => { if (!inputs.find(i => el.isSameNode?.(document.querySelector('[contenteditable]')))) { inputs.push({type: el.tagName, placeholder: el.getAttribute('placeholder')||'', class: el.className?.substring(0,40)}); }});
        return inputs;
    })()
""")
print(f"  Input elements found: {json.dumps(editor_info, indent=2)}")

# Try to type into the contenteditable
if editor_info:
    # Focus the contenteditable
    send("Runtime.evaluate", {
        "expression": """
            (() => {
                const ce = document.querySelector('[contenteditable="true"]');
                if (!ce) return false;
                ce.focus();
                // Clear existing content
                ce.innerHTML = '';
                // Insert text
                const textNode = document.createTextNode('Testing the physiological sigh technique - a quick automated verification post. Ignore this.');
                ce.appendChild(textNode);
                ce.dispatchEvent(new Event('input', {bubbles: true}));
                ce.dispatchEvent(new Event('change', {bubbles: true}));
                return true;
            })()
        """,
        "returnByValue": True
    })
    print("  ✅ Text inserted into composer")
    time.sleep(1)
    ss("03-bluesky-text-filled")

# Step 3: Click the Post button
print("\n  Step 3: Clicking Post button...")
time.sleep(1)

# Find post/submit button in the composer
clicked = click('[data-testid="composerPostButton"]')
if not clicked:
    clicked = click_by_text("Post")
if not clicked:
    # Try aria-label
    clicked = click('[aria-label*="Post" i]')

if clicked:
    print("  ✅ Post button clicked!")
    time.sleep(3)
    ss("04-bluesky-after-post")
    print(f"  Final URL: {js('window.location.href')}")
    print(f"  Final title: {title()}")
else:
    print("  ❌ Could not find Post button")
    # Show what buttons exist
    post_btns = js("""
        Array.from(document.querySelectorAll('div[role="button"], button'))
            .map(e => ({text: (e.textContent||'').trim().substring(0,40), aria: e.getAttribute('aria-label')||''}))
            .filter(e => e.text === 'Post' || e.aria === 'Post')
    """)
    print(f"  Post buttons found: {json.dumps(post_btns, indent=2)}")

# Check if post went through by looking for the post in the feed
time.sleep(2)
ss("05-bluesky-final")

ws.close()
print("\nDone!")
