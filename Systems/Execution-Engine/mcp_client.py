"""MCP Client — Call MCP servers from Python for automation.

Handles both standard HTTP JSON-RPC and Streamable HTTP transports.
Supports session initialization, SSE response parsing, and query-param auth.

Servers:
  - WooSocial (social posting) — Streamable HTTP + ?api_key= auth
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent


def load_env():
    """Load .env file into os.environ if not already loaded."""
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key not in os.environ:
                os.environ[key] = val


def _parse_sse_response(raw: str) -> dict:
    """Parse an SSE-format response (text/event-stream) into a dict.

    The format is:
        event: message
        data: {...json...}

    Returns the parsed JSON from the 'data' line, or empty dict if not found.
    """
    data_match = re.search(r'^data:\s*(\{.+\})', raw, re.MULTILINE)
    if data_match:
        try:
            return json.loads(data_match.group(1))
        except json.JSONDecodeError:
            pass
    return {}


class HttpMcpClient:
    """Simple HTTP MCP client for standard JSON-RPC over HTTP.

    Used for non-Streamable HTTP MCP servers that respond directly
    with JSON-RPC responses (not SSE).
    """

    def __init__(self, name: str, url: str, api_key_env: Optional[str] = None):
        self.name = name
        self.url = url
        self.api_key = os.environ.get(api_key_env) if api_key_env else None
        self._req_id = 0

    def _headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["x-api-key"] = self.api_key
        return h

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    def _do_request(self, payload: dict) -> dict:
        """Send a JSON-RPC request and return the parsed result."""
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.url, data=data, headers=self._headers(), method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
            if "error" in result:
                return {"success": False, "error": str(result["error"])}
            return {"success": True, "data": result.get("result", {})}
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            return {"success": False, "error": f"HTTP {e.code}: {body[:200]}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def call_tool(self, name: str, arguments: dict = None) -> dict:
        """Call an MCP tool via JSON-RPC over HTTP."""
        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        }
        result = self._do_request(payload)
        if result.get("success"):
            data = result.get("data", {})
            content = data.get("content", [])
            texts = [c["text"] for c in content if c.get("type") == "text"]
            parsed = None
            for t in texts:
                try:
                    parsed = json.loads(t)
                    break
                except json.JSONDecodeError:
                    continue
            return {
                "success": True,
                "data": parsed,
                "raw": texts,
                "text": texts[0] if texts else "",
            }
        return result

    def list_tools(self) -> list:
        """List available tools on this MCP server."""
        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": "tools/list",
            "params": {},
        }
        result = self._do_request(payload)
        if result.get("success"):
            tools = result.get("data", {}).get("tools", [])
            return [t["name"] for t in tools]
        return []


class StreamableHttpMcpClient:
    """MCP client for Streamable HTTP transport.

    Handles:
      - Session initialization (initialize -> notifications/initialized)
      - SSE response parsing (event: message / data: {...})
      - Mcp-Session-Id header management
      - Query parameter API key auth (?api_key=...)
      - tools/list and tools/call methods
    """

    def __init__(self, name: str, base_url: str, api_key_env: Optional[str] = None):
        self.name = name
        self.base_url = base_url
        self.api_key = os.environ.get(api_key_env) if api_key_env else None
        self._session_id: Optional[str] = None
        self._initialized = False
        self._req_id = 0
        # SSE-specific headers
        self._accept_header = "application/json, text/event-stream"
        # Max retries for session init
        self._init_retries = 2

    def _get_url(self) -> str:
        """Build URL with API key as query parameter if provided."""
        if self.api_key:
            separator = "&" if "?" in self.base_url else "?"
            return f"{self.base_url}{separator}api_key={self.api_key}"
        return self.base_url

    def _headers(self) -> dict:
        h = {
            "Accept": self._accept_header,
            "Content-Type": "application/json",
        }
        if self._session_id:
            h["Mcp-Session-Id"] = self._session_id
        return h

    def _next_id(self) -> int:
        self._req_id += 1
        return self._req_id

    def _do_raw_request(self, payload: dict) -> dict:
        """Send request and return parsed JSON-RPC result.

        Handles SSE response parsing (text/event-stream) and
        standard JSON responses.
        """
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self._get_url(), data=data, headers=self._headers(), method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read().decode("utf-8")

            # Check for session ID in response headers
            session_id = resp.headers.get("Mcp-Session-Id")
            if session_id:
                self._session_id = session_id

            # Parse response
            ct = resp.headers.get("Content-Type", "")

            if "text/event-stream" in ct:
                return _parse_sse_response(body)
            else:
                return json.loads(body)

        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:300]
            return {"jsonrpc": "2.0", "error": {
                "code": e.code,
                "message": f"HTTP {e.code}: {body}"
            }}
        except Exception as e:
            return {"jsonrpc": "2.0", "error": {
                "code": -1,
                "message": str(e)
            }}

    def _ensure_initialized(self) -> bool:
        """Initialize session if not already done. Returns True if ready."""
        if self._initialized:
            return True

        for attempt in range(self._init_retries + 1):
            # Step 1: Send initialize
            init_payload = {
                "jsonrpc": "2.0",
                "id": self._next_id(),
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {},
                    "clientInfo": {
                        "name": "business-os",
                        "version": "1.0.0",
                    },
                },
            }
            result = self._do_raw_request(init_payload)

            # Check for error
            if result.get("error"):
                if attempt < self._init_retries:
                    time.sleep(1)
                    continue
                return False

            # Step 2: Send initialized notification (no response expected)
            notif_payload = {
                "jsonrpc": "2.0",
                "method": "notifications/initialized",
                "params": {},
            }
            try:
                notif_data = json.dumps(notif_payload).encode("utf-8")
                notif_req = urllib.request.Request(
                    self._get_url(), data=notif_data,
                    headers=self._headers(), method="POST"
                )
                # Fire and forget - notification gets 202 No Content
                urllib.request.urlopen(notif_req, timeout=10)
            except Exception:
                pass  # Notification is fire-and-forget

            self._initialized = True
            return True

        return False

    def call_tool(self, name: str, arguments: dict = None) -> dict:
        """Call an MCP tool. Ensures session is initialized first."""
        if not self._ensure_initialized():
            return {"success": False, "error": "Session initialization failed"}

        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments or {}},
        }
        result = self._do_raw_request(payload)

        if result.get("error"):
            err = result["error"]
            return {
                "success": False,
                "error": err.get("message", str(err)),
                "code": err.get("code"),
            }

        rpc_result = result.get("result", {})
        content = rpc_result.get("content", [])
        texts = [c["text"] for c in content if c.get("type") == "text"]
        parsed = None
        for t in texts:
            try:
                parsed = json.loads(t)
                break
            except json.JSONDecodeError:
                continue

        return {
            "success": True,
            "data": parsed,
            "raw": texts,
            "text": texts[0] if texts else "",
        }

    def list_tools(self) -> list:
        """List available tools. Ensures session is initialized first."""
        if not self._ensure_initialized():
            return []

        payload = {
            "jsonrpc": "2.0",
            "id": self._next_id(),
            "method": "tools/list",
            "params": {},
        }
        result = self._do_raw_request(payload)

        if result.get("error"):
            return []

        tools = result.get("result", {}).get("tools", [])
        return [t["name"] for t in tools]


# ─── Factory ─────────────────────────────────────────────────

# WooSocial MCP (Streamable HTTP with query param auth)
WOOSOCIAL_URL = "https://api.woopsocial.com/mcp"
WOOSOCIAL_KEY_ENV = "WOOP_API_KEY"


def woosocial() -> StreamableHttpMcpClient:
    """Get a configured WooSocial MCP client (Streamable HTTP)."""
    return StreamableHttpMcpClient(
        "woosocial", WOOSOCIAL_URL, WOOSOCIAL_KEY_ENV
    )


# ─── Convenience ─────────────────────────────────────────────

def post_to_social(platform: str, content_text: str,
                   social_account_id: str = None,
                   media_url: str = None) -> dict:
    """Post content to a social platform via WooSocial MCP.

    This is a convenience wrapper around WooSocial's posts_create tool.
    Creates the post with PUBLISH_NOW schedule.

    Args:
        platform: Platform name e.g. "PINTEREST", "TIKTOK"
        content_text: Text content to post
        social_account_id: WooSocial social account ID (auto-lookup if not provided)
        media_url: Optional media URL

    Returns:
        dict with success status and post data
    """
    client = woosocial()

    # If no social_account_id provided, look up available accounts
    sid = social_account_id
    if not sid:
        accounts_result = client.call_tool("social_accounts_list")
        if not accounts_result.get("success"):
            return {"success": False,
                    "error": f"Cannot list accounts: {accounts_result.get('error')}"}
        accounts_raw = accounts_result.get("text", "[]")
        try:
            accounts = json.loads(accounts_raw) if isinstance(accounts_raw, str) else accounts_raw
        except json.JSONDecodeError:
            accounts = []

        # Find matching account
        platform_upper = platform.upper()
        for acc in accounts:
            if acc.get("platform", "").upper() == platform_upper:
                sid = acc.get("id")
                break

        if not sid:
            return {"success": False,
                    "error": f"No connected social account found for {platform}"}

    params = _build_post_params(sid, platform, content_text, media_url)
    return client.call_tool("posts_create", params)


def _build_post_params(social_account_id: str, platform: str,
                       content_text: str, media_url: str = None) -> dict:
    """Build the posts_create parameters for a given platform.

    Returns a dict with content, schedule, and socialAccounts.
    """
    # Basic post item
    content_item = {"text": content_text}
    if media_url:
        content_item["media"] = [{"url": media_url}]

    # Social account config — use the minimal variant
    social_account = {
        "socialAccountId": social_account_id,
        "platform": platform.upper(),
    }

    # Platform-specific required fields
    plat = platform.upper()
    if plat == "PINTEREST":
        # Pinterest requires pinterestBoardId
        social_account["pinterestBoardId"] = ""
    elif plat == "TIKTOK":
        social_account.update({
            "postType": "VIDEO",
            "privacyLevel": "PUBLIC_TO_EVERYONE",
            "allowComment": True,
            "allowDuet": True,
            "allowStitch": True,
            "isYourBrand": True,
            "isBrandedContent": False,
            "autoAddMusic": False,
        })
    elif plat in ("INSTAGRAM",):
        social_account.update({
            "postType": "CAROUSEL",
        })
    elif plat in ("YOUTUBE",):
        social_account.update({
            "title": "Business-OS Post",
            "privacy": "PUBLIC",
            "madeForKids": False,
        })
    # Twitter, LinkedIn, Facebook use the simple variant (just platform + socialAccountId)

    return {
        "content": [content_item],
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [social_account],
    }


def check_platform_health() -> dict:
    """Check all MCP connections are alive."""
    load_env()
    results = {}

    # WooSocial health check using health_get tool
    try:
        client = woosocial()
        result = client.call_tool("health_get", {})
        results["woosocial"] = {
            "status": "ok" if result.get("success") else "error",
            "detail": result.get("text", "")[:100] if result.get("success")
                      else result.get("error", ""),
        }
    except Exception as e:
        results["woosocial"] = {"status": "error", "error": str(e)}

    return results


if __name__ == "__main__":
    load_env()
    print("=== MCP Health Check ===")
    results = check_platform_health()
    for name, status in results.items():
        icon = "[OK]" if status.get("status") == "ok" else "[FAIL]"
        print(f"  {icon} {name}: {status.get('detail', status.get('error', 'unknown'))}")
    print("Done.")
