"""Chrome DevTools Protocol automation — navigate, screenshot, interact."""
import json
import sys
import time
import urllib.request

def get_tabs():
    with urllib.request.urlopen("http://localhost:9222/json") as f:
        return json.loads(f.read().decode())

def open_tab(url):
    req = urllib.request.Request(
        f"http://localhost:9222/json/new?{urllib.parse.urlencode({'': url})[1:]}",
        method="PUT"
    )
    with urllib.request.urlopen(req) as f:
        return json.loads(f.read().decode())

def navigate_tab(ws_url, target_url):
    """Navigate to a URL via CDP WebSocket."""
    import websocket
    ws = websocket.create_connection(ws_url, timeout=10)
    # Send Page.navigate
    cmd = json.dumps({"id": 1, "method": "Page.navigate", "params": {"url": target_url}})
    ws.send(cmd)
    # Wait for response
    responses = []
    timeout = time.time() + 8
    while time.time() < timeout:
        try:
            ws.settimeout(0.5)
            msg = json.loads(ws.recv())
            responses.append(msg)
            if msg.get("id") == 1 and "result" in msg:
                break
        except:
            pass
    ws.close()
    return responses

def take_screenshot(ws_url, output_path):
    """Take a screenshot via CDP."""
    import websocket
    ws = websocket.create_connection(ws_url, timeout=10)
    # Enable Page domain
    ws.send(json.dumps({"id": 1, "method": "Page.enable"}))
    time.sleep(0.5)
    # Capture screenshot
    ws.send(json.dumps({"id": 2, "method": "Page.captureScreenshot", "params": {"format": "png"}}))
    result = None
    timeout = time.time() + 10
    while time.time() < timeout:
        try:
            ws.settimeout(0.5)
            msg = json.loads(ws.recv())
            if msg.get("id") == 2 and "result" in msg:
                result = msg["result"]["data"]
                break
        except:
            pass
    ws.close()
    if result:
        import base64
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(result))
        return True
    return False

def execute_js(ws_url, js_code):
    """Execute JavaScript in the page."""
    import websocket
    ws = websocket.create_connection(ws_url, timeout=10)
    ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": js_code}}))
    result = None
    timeout = time.time() + 5
    while time.time() < timeout:
        try:
            ws.settimeout(0.3)
            msg = json.loads(ws.recv())
            if msg.get("id") == 1 and "result" in msg:
                result = msg["result"]
                break
        except:
            pass
    ws.close()
    return result

if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "status"

    if action == "status":
        tabs = get_tabs()
        print(f"Chrome: {len(tabs)} tab(s)")
        for i, t in enumerate(tabs):
            print(f"  [{i}] {t['title'][:60]} | {t['url'][:80]}")

    elif action == "open":
        url = sys.argv[2]
        result = open_tab(url)
        print(f"Opened tab: {result.get('id', 'unknown')}")

    elif action == "navigate":
        tab_idx = int(sys.argv[2])
        url = sys.argv[3]
        tabs = get_tabs()
        if tab_idx < len(tabs):
            ws_url = tabs[tab_idx]["webSocketDebuggerUrl"]
            responses = navigate_tab(ws_url, url)
            print(f"Navigated tab {tab_idx} to {url}")
        else:
            print(f"Tab {tab_idx} not found")

    elif action == "screenshot":
        tab_idx = int(sys.argv[2])
        output = sys.argv[3]
        tabs = get_tabs()
        if tab_idx < len(tabs):
            ws_url = tabs[tab_idx]["webSocketDebuggerUrl"]
            if take_screenshot(ws_url, output):
                print(f"Screenshot saved: {output}")
            else:
                print("Screenshot failed")
        else:
            print(f"Tab {tab_idx} not found")

    elif action == "click":
        tab_idx = int(sys.argv[2])
        selector = sys.argv[3]
        tabs = get_tabs()
        if tab_idx < len(tabs):
            ws_url = tabs[tab_idx]["webSocketDebuggerUrl"]
            js = f"document.querySelector('{selector}')?.click();"
            result = execute_js(ws_url, js)
            print(f"Clicked {selector}")
        else:
            print(f"Tab {tab_idx} not found")

    elif action == "type":
        tab_idx = int(sys.argv[2])
        selector = sys.argv[3]
        text = sys.argv[4]
        tabs = get_tabs()
        if tab_idx < len(tabs):
            ws_url = tabs[tab_idx]["webSocketDebuggerUrl"]
            js = f"""
            const el = document.querySelector('{selector}');
            if (el) {{ el.value = ''; el.value = {json.dumps(text)}; el.dispatchEvent(new Event('input', {{bubbles:true}})); }}
            """
            result = execute_js(ws_url, js)
            print(f"Typed into {selector}")
        else:
            print(f"Tab {tab_idx} not found")

    elif action == "get_text":
        tab_idx = int(sys.argv[2])
        selector = sys.argv[3]
        tabs = get_tabs()
        if tab_idx < len(tabs):
            ws_url = tabs[tab_idx]["webSocketDebuggerUrl"]
            js = f"document.querySelector('{selector}')?.textContent || ''"
            result = execute_js(ws_url, js)
            if result and "result" in result:
                print(result["result"].get("value", ""))
        else:
            print(f"Tab {tab_idx} not found")
