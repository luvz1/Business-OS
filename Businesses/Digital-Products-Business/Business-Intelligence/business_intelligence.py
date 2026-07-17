#!/usr/bin/env python3
"""Business Intelligence Department — Daily Intelligence Agent.

Collects data from all live business sources, detects anomalies,
generates daily intelligence reports per the standard schema, and
routes findings to the Executive Decision Department.

Usage:
    python business_intelligence.py                          # Full report
    python business_intelligence.py --check-health           # Quick health check
    python business_intelligence.py --anomalies-only         # Anomaly detection only
    python business_intelligence.py --publish                # Generate + route to Executive
    python business_intelligence.py --json                   # Output report as JSON to stdout
    python business_intelligence.py --date 2026-07-16        # Report for specific date
"""

from __future__ import annotations

import json
import os
import sys
import glob
import uuid
import time
import traceback
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional

from dotenv import load_dotenv

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent
BI_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BI_DIR / "reports"
SCHEMAS_DIR = BI_DIR / "schemas"
COMMS_DIR = BUSINESS_DIR / "Department-Communication"
INBOX_DIR = COMMS_DIR / "inbox"
OUTBOX_DIR = COMMS_DIR / "outbox"
EXEC_DIR = BUSINESS_DIR / "Decision-Executive"
DECISIONS_LOG = EXEC_DIR / "decisions-log.md"
DISPATCHES_DIR = EXEC_DIR / "dispatches"
CEO_DASHBOARD_DIR = BUSINESS_DIR / "CEO-Dashboard"
CEO_BRIEFING = CEO_DASHBOARD_DIR / "latest-briefing.json"
ANALYTICS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "Analytics"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
INTEL_DIR = ANALYTICS_DIR / "master-intel"
KPIS_DIR = ANALYTICS_DIR
POSTING_LOGS_DIR = ANALYTICS_DIR / "posting-logs"
QUEUE_DIR = BUSINESS_DIR / "Queue"

# ── Load environment ──────────────────────────────────────────────────────────
load_dotenv(BUSINESS_DIR / ".env")

# Ensure import paths
sys.path.insert(0, str(EXEC_DIR))
sys.path.insert(0, str(BUSINESS_DIR))

for d in [REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── GSC OAuth paths ────────────────────────────────────────────────────────────
GSC_TOKEN_FILE = Path(os.path.expanduser("~/.gsc-mcp/oauth-token.json"))
GSC_CLIENT_SECRETS_FILE = os.environ.get(
    "GSC_OAUTH_SECRETS_FILE",
    ""
)
GSC_SITE_URL = "https://blueprintstudios.site/"


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    return uuid.uuid4().hex[:8].upper()


def _safe_read_json(path: Path) -> dict:
    """Safely read a JSON file, returning empty dict on failure."""
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, OSError):
        pass
    return {}


def _safe_read_text(path: Path, max_len: int = 0) -> str:
    """Safely read a text file."""
    try:
        if path.exists():
            if max_len:
                return path.read_text(encoding="utf-8")[:max_len]
            return path.read_text(encoding="utf-8")
    except OSError:
        pass
    return ""


# ═══════════════════════════════════════════════════════════════════════════════
# DATA COLLECTORS
# ═══════════════════════════════════════════════════════════════════════════════


def collect_ceo_dashboard() -> dict:
    """Collect data from the CEO Dashboard latest briefing."""
    briefing = _safe_read_json(CEO_BRIEFING)
    if not briefing:
        return {"status": "not_available", "message": "CEO Dashboard briefing not found"}

    summary = briefing.get("summary", {})
    dashboard = briefing.get("dashboard", {})
    products = briefing.get("products", {})
    publishing = briefing.get("publishing", {})
    dispatches = briefing.get("dispatches", {})
    inboxes = briefing.get("inboxes", {})
    queue = briefing.get("queue", {})
    production = briefing.get("production", {})
    health = briefing.get("department_health", {})
    kpis = briefing.get("kpis", {})

    return {
        "status": "collected",
        "generated_at": dashboard.get("generated_at", ""),
        "date": dashboard.get("date", ""),
        "summary": summary,
        "products": {
            "total": products.get("total", 0),
            "by_status": products.get("by_status", {}),
            "price_range": products.get("price_range", {}),
            "total_value": products.get("total_value", 0),
        },
        "publishing": {
            "total_posts_logged": publishing.get("total_posts_logged", 0),
            "successful_posts": publishing.get("successful_posts", 0),
            "platforms": publishing.get("platforms", []),
            "last_publish_date": publishing.get("last_publish_date", ""),
            "days_since_last_post": publishing.get("days_since_last_post", 0),
        },
        "dispatches": {
            "total": dispatches.get("total_dispatches", 0),
            "evidence_files": dispatches.get("evidence_files", 0),
        },
        "inboxes": {
            "total_pending": inboxes.get("total_pending_directives", 0),
            "total_acknowledged": inboxes.get("total_acknowledged", 0),
            "departments_with_pending": inboxes.get("departments_with_pending", []),
        },
        "queue": {
            "day_directories": queue.get("day_directories", 0),
            "estimated_content_items": queue.get("estimated_content_items", 0),
        },
        "production": {
            "script_outputs": production.get("script_outputs", 0),
            "product_content_outputs": production.get("product_content_outputs", 0),
            "pipeline_runs_logged": production.get("pipeline_runs_logged", 0),
        },
        "department_health": {
            "exists_with_code": sum(1 for d in health.values() if d.get("has_python_code")),
            "exists_doc_only": sum(1 for d in health.values() if d.get("exists") and not d.get("has_python_code")),
            "missing": sum(1 for d in health.values() if not d.get("exists")),
            "total": len(health),
        },
        "kpis": {
            "kpi_files_count": kpis.get("kpi_files_count", 0),
            "kpi_reports_count": kpis.get("kpi_reports_count", 0),
            "kpi_history_days": kpis.get("kpi_history_days", 0),
        },
    }


def collect_decision_executive() -> dict:
    """Collect data from Decision Executive — decisions log and quality scores."""
    # Read decisions-log.md
    log_text = _safe_read_text(DECISIONS_LOG)
    decisions = []
    if log_text:
        lines = log_text.strip().split("\n")
        for line in lines:
            if line.startswith("|") and "|" in line[1:]:
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 6:
                    decisions.append({
                        "date": parts[1] if len(parts) > 1 else "",
                        "id": parts[2] if len(parts) > 2 else "",
                        "type": parts[3] if len(parts) > 3 else "",
                        "decision": parts[4] if len(parts) > 4 else "",
                        "status": parts[5] if len(parts) > 5 else "",
                    })

    # Read quality scores from Decision-Executive/quality/
    quality_dir = EXEC_DIR / "quality"
    quality_scores = []
    if quality_dir.exists():
        for qf in sorted(quality_dir.glob("Q-*.json")):
            qdata = _safe_read_json(qf)
            if qdata:
                quality_scores.append({
                    "dispatch_id": qdata.get("dispatch_id", ""),
                    "overall_score": qdata.get("overall_score", 0),
                    "grade": qdata.get("grade", ""),
                    "dimensions": qdata.get("dimensions", {}),
                })

    # Read dispatch log files
    dispatch_files = sorted(glob.glob(str(DISPATCHES_DIR / "DSP-*.json")))
    dispatch_count = len(dispatch_files)

    # Read latest broadcast
    broadcasts_dir = EXEC_DIR / "broadcasts"
    latest_broadcast = {}
    if broadcasts_dir.exists():
        bcasts = sorted(broadcasts_dir.glob("BRD-*.json"), reverse=True)
        if bcasts:
            latest_broadcast = _safe_read_json(bcasts[0])

    avg_quality = 0.0
    if quality_scores:
        avg_quality = sum(q.get("overall_score", 0) for q in quality_scores) / len(quality_scores)

    return {
        "status": "collected",
        "decisions_log_count": len(decisions),
        "dispatch_count": dispatch_count,
        "quality_scores_count": len(quality_scores),
        "average_quality_score": round(avg_quality, 1),
        "latest_broadcast_date": latest_broadcast.get("date", ""),
        "recent_decisions": decisions[-5:] if decisions else [],
    }


def collect_analytics_data() -> dict:
    """Collect data from Analytics directory — KPI history, intel, revenue."""
    # KPI history
    kpi_history_path = KPIS_DIR / "kpi-history.json"
    kpi_history = _safe_read_json(kpi_history_path)
    if isinstance(kpi_history, list):
        pass  # already a list
    elif isinstance(kpi_history, dict):
        kpi_history = [kpi_history]
    else:
        kpi_history = []

    # Latest KPI file
    kpi_files = sorted(glob.glob(str(KPIS_DIR / "kpi-*.json")))
    latest_kpi = {}
    if kpi_files:
        latest_kpi = _safe_read_json(Path(kpi_files[-1]))

    # Intel log files — read last few entries
    intel_files = sorted(glob.glob(str(INTEL_DIR / "intel-*.jsonl")))
    intel_entries = []
    for ifp in intel_files[-5:]:  # last 5 days
        try:
            with open(ifp, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            intel_entries.append(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        except OSError:
            continue

    # Recent revenue data
    revenue_files = sorted(glob.glob(str(REVENUE_DIR / "revenue-dashboard-*.json")))
    latest_revenue = {}
    if revenue_files:
        latest_revenue = _safe_read_json(Path(revenue_files[-1]))

    # Content performance
    content_csv = KPIS_DIR / "content-performance.csv"
    content_items = 0
    if content_csv.exists():
        try:
            with open(content_csv, "r", encoding="utf-8") as f:
                content_items = sum(1 for _ in f) - 1  # minus header
        except OSError:
            pass

    # Posting logs
    post_logs = sorted(glob.glob(str(POSTING_LOGS_DIR / "*.jsonl")))
    total_posts_logged = 0
    post_platforms = defaultdict(int)
    for plf in post_logs[-3:]:  # last 3 files
        try:
            with open(plf, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            entry = json.loads(line)
                            total_posts_logged += 1
                            plat = entry.get("platform", "unknown")
                            post_platforms[plat] += 1
                        except json.JSONDecodeError:
                            pass
        except OSError:
            continue

    # Build trend baseline from KPI history
    trend = {"queue_total_history": [], "posts_history": [], "days_automated_history": []}
    for entry in kpi_history:
        if isinstance(entry, dict):
            if "queue" in entry:
                q = entry.get("queue", {})
                if isinstance(q, dict):
                    trend["queue_total_history"].append(q.get("total", 0))
                elif isinstance(q, (int, float)):
                    trend["queue_total_history"].append(q)
            posts = entry.get("posts", entry.get("posts_today", None))
            if posts is not None:
                if isinstance(posts, dict):
                    trend["posts_history"].append(posts.get("today", 0))
                elif isinstance(posts, (int, float)):
                    trend["posts_history"].append(posts)

    return {
        "status": "collected",
        "kpi_history_days": len(kpi_history),
        "kpi_files_count": len(kpi_files),
        "latest_kpi": latest_kpi,
        "intel_entries_count": len(intel_entries),
        "latest_revenue": latest_revenue,
        "content_csv_items": content_items,
        "posting_log_files": len(post_logs),
        "total_posts_in_logs": total_posts_logged,
        "post_platforms": dict(post_platforms),
        "trend_baseline": trend,
    }


def collect_department_comms() -> dict:
    """Collect Department Communication activity — responses, acknowledgments."""
    responses_dir = COMMS_DIR / "responses"
    ack_dir = COMMS_DIR / "acknowledgments"
    archive_dir = COMMS_DIR / "archive"
    outbox_dir = COMMS_DIR / "outbox"

    response_count = 0
    if responses_dir.exists():
        response_count = len(list(responses_dir.glob("*.json")))

    ack_count = 0
    if ack_dir.exists():
        ack_count = len(list(ack_dir.glob("*.json")))

    archive_count = 0
    if archive_dir.exists():
        archive_count = len(list(archive_dir.glob("*.json")))

    outbox_count = 0
    if outbox_dir.exists():
        outbox_count = len(list(outbox_dir.glob("*.json")))

    # Check BI inbox for any pending directives
    bi_inbox = INBOX_DIR / "Business-Intelligence"
    bi_pending = 0
    if bi_inbox.exists():
        bi_pending = len(list(bi_inbox.glob("*.json")))

    return {
        "status": "collected",
        "total_responses": response_count,
        "total_acknowledgments": ack_count,
        "total_archived": archive_count,
        "total_outbox": outbox_count,
        "bi_inbox_pending": bi_pending,
    }


def _mcp_http_call(url: str, headers: dict, tool: str, args: dict = None,
                   timeout: int = 30) -> dict:
    """Call an HTTP MCP server tool via JSON-RPC POST and return the result."""
    try:
        import requests
    except ImportError:
        return {"status": "error", "message": "requests library not installed"}

    payload = {
        "jsonrpc": "2.0",
        "id": "1",
        "method": "tools/call",
        "params": {"name": tool, "arguments": args or {}},
    }
    request_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        **headers,
    }
    try:
        resp = requests.post(url, json=payload, headers=request_headers,
                             timeout=timeout)
        if resp.status_code not in (200, 202):
            return {"status": "error",
                    "message": f"HTTP {resp.status_code}: {resp.text[:200]}"}
        data = resp.json()
        result = data.get("result", {})
        content = result.get("content", [])
        if result.get("isError"):
            error_text = content[0].get("text", "Unknown MCP error") if content else "Unknown"
            return {"status": "error", "message": error_text}
        # Parse the text content from MCP response
        texts = []
        for item in content:
            if item.get("type") == "text":
                try:
                    texts.append(json.loads(item["text"]))
                except (json.JSONDecodeError, KeyError):
                    texts.append(item.get("text", ""))
        return {"status": "collected", "data": texts[0] if len(texts) == 1 else texts}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def _gsc_token_refresh() -> Optional[str]:
    """Refresh the GSC OAuth token if expired, return access token or None."""
    if not GSC_TOKEN_FILE.exists():
        return None
    try:
        with open(GSC_TOKEN_FILE, "r", encoding="utf-8") as f:
            token_data = json.load(f)
    except (OSError, json.JSONDecodeError):
        return None

    access_token = token_data.get("access_token", "")
    expiry = token_data.get("expiry_date", 0)
    refresh_token = token_data.get("refresh_token", "")

    # If token is still valid (with 5 min buffer), return it
    if expiry and int(time.time() * 1000) < expiry - 300000:
        return access_token

    # Need to refresh
    if not refresh_token:
        return None

    try:
        import requests
        # Get client_id and client_secret from secrets file or env
        client_id = os.environ.get("GSC_OAUTH_CLIENT_ID", "")
        client_secret = os.environ.get("GSC_OAUTH_CLIENT_SECRET", "")
        if not client_id and GSC_CLIENT_SECRETS_FILE:
            try:
                with open(GSC_CLIENT_SECRETS_FILE, "r", encoding="utf-8") as f:
                    secrets = json.load(f)
                client_id = secrets.get("web", {}).get("client_id", "")
                client_secret = secrets.get("web", {}).get("client_secret", "")
            except (OSError, json.JSONDecodeError):
                pass

        if not client_id or not client_secret or not refresh_token:
            return access_token  # Return existing token, might still work

        resp = requests.post(
            "https://oauth2.googleapis.com/token",
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
                "client_id": client_id,
                "client_secret": client_secret,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            new_data = resp.json()
            token_data["access_token"] = new_data.get("access_token", access_token)
            if "expires_in" in new_data:
                token_data["expiry_date"] = int(time.time() * 1000) + new_data["expires_in"] * 1000
            try:
                with open(GSC_TOKEN_FILE, "w", encoding="utf-8") as f:
                    json.dump(token_data, f, indent=2)
            except OSError:
                pass
            return token_data["access_token"]
        return access_token
    except Exception:
        return access_token


def collect_gumroad() -> dict:
    """Collect data from Gumroad REST API."""
    token = os.environ.get("GUMROAD_API_KEY", "")
    if not token:
        return {"status": "not_available", "message": "GUMROAD_API_KEY not set"}

    try:
        import requests
        resp = requests.get(
            f"https://api.gumroad.com/v2/products?access_token={token}",
            timeout=30,
        )
        if resp.status_code != 200:
            return {"status": "error",
                    "message": f"Gumroad API returned HTTP {resp.status_code}"}

        data = resp.json()
        if not data.get("success"):
            return {"status": "error", "message": "Gumroad API returned success=false"}

        products = data.get("products", [])
        published = [p for p in products if p.get("published")]
        total_sales = sum(p.get("sales_count", 0) for p in products)
        total_revenue = sum(
            float(p.get("sales_usd_cents", 0)) for p in products
        ) / 100

        return {
            "status": "collected",
            "total_products": len(products),
            "published_count": len(published),
            "draft_count": len(products) - len(published),
            "catalog_value": sum(float(p.get("price", 0)) / 100 for p in products),
            "total_sales": total_sales,
            "total_revenue": total_revenue,
            "products": [
                {
                    "name": p.get("name", "Unnamed"),
                    "price": float(p.get("price", 0)) / 100,
                    "published": p.get("published", False),
                    "sales_count": p.get("sales_count", 0),
                    "permalink": p.get("custom_permalink", ""),
                }
                for p in products
            ],
        }
    except ImportError:
        return {"status": "not_available", "message": "requests library not installed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def collect_woopsocial() -> dict:
    """Collect data from WoopSocial via direct REST API."""
    api_key = os.environ.get("WOOP_API_KEY", "")
    if not api_key:
        return {"status": "not_available", "message": "WOOP_API_KEY not set"}

    import requests

    base = "https://api.woopsocial.com/v1"
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}

    # Get social accounts
    try:
        resp = requests.get(f"{base}/social-accounts", headers=headers, timeout=30)
        if resp.status_code != 200:
            return {"status": "error",
                    "message": f"WoopSocial REST API returned HTTP {resp.status_code}: {resp.text[:200]}"}
        accounts = resp.json()
    except Exception as e:
        return {"status": "error", "message": f"WoopSocial accounts request failed: {e}"}

    if not isinstance(accounts, list):
        return {"status": "error", "message": "Unexpected response format from WoopSocial accounts API"}

    # Get recent published posts
    try:
        posts_resp = requests.get(
            f"{base}/social-account-posts?limit=25&deliveryStatus=PUBLISHED",
            headers=headers, timeout=30,
        )
        posts_data = {}
        if posts_resp.status_code == 200:
            posts_data = posts_resp.json()
    except Exception:
        posts_data = {}

    # Aggregate by platform
    accounts_by_platform = {}
    for acc in accounts:
        if isinstance(acc, dict):
            plat = acc.get("platform", "unknown").lower()
            accounts_by_platform[plat] = {
                "username": acc.get("username", ""),
            }

    # Extract post stats
    sa_posts = posts_data.get("socialAccountPosts", []) if isinstance(posts_data, dict) else []
    posts_by_platform = {}
    for sp in sa_posts:
        plat = sp.get("platform", "unknown").lower()
        posts_by_platform[plat] = posts_by_platform.get(plat, 0) + 1

    return {
        "status": "collected",
        "accounts_count": len(accounts),
        "accounts_by_platform": accounts_by_platform,
        "recent_published_posts": len(sa_posts),
        "posts_by_platform": posts_by_platform,
    }


def collect_buffer() -> dict:
    """Collect data from Buffer via HTTP MCP JSON-RPC."""
    token = os.environ.get("BUFFER_ACCESS_TOKEN", "")
    if not token:
        return {"status": "not_available", "message": "BUFFER_ACCESS_TOKEN not set"}

    url = "https://mcp.buffer.com/mcp"
    headers = {"Authorization": f"Bearer {token}"}

    # Get account / organization
    account_result = _mcp_http_call(url, headers, "get_account")
    if account_result.get("status") != "collected":
        return account_result

    account_data = account_result.get("data", {})
    if isinstance(account_data, dict):
        orgs = account_data.get("organizations", [])
        if not orgs:
            return {"status": "error", "message": "No organizations found in Buffer account"}
        org_id = orgs[0].get("id", "")
        org_name = orgs[0].get("name", "")
    else:
        org_id = ""
        org_name = ""

    if not org_id:
        return {"status": "error", "message": "Could not determine Buffer organization ID"}

    # List channels
    channels_result = _mcp_http_call(
        url, headers, "list_channels", {"organizationId": org_id}
    )
    channels = channels_result.get("data", []) if channels_result.get("status") == "collected" else []
    if isinstance(channels, dict) and "error" in channels:
        channels = []

    channel_list = []
    for ch in (channels if isinstance(channels, list) else []):
        if isinstance(ch, dict):
            channel_list.append({
                "name": ch.get("name", ""),
                "display_name": ch.get("displayName", ""),
                "service": ch.get("service", ""),
                "type": ch.get("type", ""),
                "status": "connected",
            })

    return {
        "status": "collected",
        "organization": org_name,
        "organization_id": org_id,
        "connected_channels": len(channel_list),
        "channels": channel_list,
    }


def collect_gsc() -> dict:
    """Collect Google Search Console data via direct REST API with OAuth."""
    access_token = _gsc_token_refresh()
    if not access_token:
        return {"status": "not_available",
                "message": "No GSC OAuth token available"}

    try:
        import requests
    except ImportError:
        return {"status": "not_available", "message": "requests library not installed"}

    today = _today_str()
    end_date = today
    start_date = (datetime.now(timezone.utc) - timedelta(days=28)).strftime("%Y-%m-%d")

    # URL-encode the site URL for the path
    from urllib.parse import quote
    site_encoded = quote(GSC_SITE_URL, safe="")

    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}
    query_url = f"https://www.googleapis.com/webmasters/v3/sites/{site_encoded}/searchAnalytics/query"

    try:
        # Aggregate query (no dimensions) for totals
        resp = requests.post(
            query_url,
            json={"startDate": start_date, "endDate": end_date},
            headers=headers,
            timeout=15,
        )
        if resp.status_code == 403:
            return {"status": "not_available",
                    "message": f"GSC access denied for {GSC_SITE_URL}"}
        if resp.status_code != 200:
            return {"status": "error",
                    "message": f"GSC API HTTP {resp.status_code}"}

        aggregate = resp.json()
        rows = aggregate.get("rows", [])
        if rows:
            row = rows[0]
            clicks = row.get("clicks", 0)
            impressions = row.get("impressions", 0)
            ctr = row.get("ctr", 0.0)
            position = row.get("position", 0.0)
        else:
            clicks = 0
            impressions = 0
            ctr = 0.0
            position = 0.0

        # Query with dimensions for top queries
        query_resp = requests.post(
            query_url,
            json={
                "startDate": start_date,
                "endDate": end_date,
                "dimensions": ["query"],
                "rowLimit": 5,
            },
            headers=headers,
            timeout=15,
        )
        top_queries = []
        if query_resp.status_code == 200:
            q_data = query_resp.json()
            for q_row in q_data.get("rows", []):
                top_queries.append({
                    "query": q_row.get("keys", [""])[0],
                    "clicks": q_row.get("clicks", 0),
                    "impressions": q_row.get("impressions", 0),
                    "ctr": q_row.get("ctr", 0.0),
                    "position": q_row.get("position", 0.0),
                })

        return {
            "status": "collected",
            "site_url": GSC_SITE_URL,
            "period": {"start": start_date, "end": end_date},
            "clicks": clicks,
            "impressions": impressions,
            "ctr": round(ctr, 4),
            "avg_position": round(position, 1),
            "top_queries": top_queries,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ═══════════════════════════════════════════════════════════════════════════════
# ANOMALY DETECTION
# ═══════════════════════════════════════════════════════════════════════════════


def detect_anomalies(ceo_data: dict, analytics_data: dict, exec_data: dict) -> list[dict]:
    """Detect anomalies by comparing current metrics against historical trends."""
    anomalies = []
    today = _today_str()
    alert_seq = 0

    # ── 1. Revenue anomaly (if revenue exists) ──────────────────────────────
    summary = ceo_data.get("summary", {})
    revenue = summary.get("revenue", 0)
    if revenue and revenue < 0:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "total_revenue",
            "source": "CEO Dashboard",
            "current_value": revenue,
            "expected_range": {"min": 0, "max": None, "mean": 0},
            "deviation_pct": -100.0,
            "severity": "high",
            "description": f"Negative revenue detected: ${revenue}",
            "possible_causes": ["Refund processing", "Data collection error"],
            "recommended_action": "Verify revenue data source immediately",
            "status": "new",
        })

    # ── 2. Publishing pipeline anomaly ──────────────────────────────────────
    publishing = ceo_data.get("publishing", {})
    days_since_last_post = publishing.get("days_since_last_post", 0)
    if days_since_last_post > 7:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "days_since_last_post",
            "source": "Publishing Logs",
            "current_value": days_since_last_post,
            "expected_range": {"min": 0, "max": 3, "mean": 1},
            "deviation_pct": ((days_since_last_post - 1) / 1) * 100,
            "severity": "critical" if days_since_last_post > 14 else "high",
            "description": f"Publishing pipeline silent for {days_since_last_post} days",
            "possible_causes": ["Scheduler not running", "Pipeline failure", "No content in queue"],
            "recommended_action": "Restart publishing pipeline and verify scheduler",
            "status": "new",
        })
    elif days_since_last_post > 3:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "days_since_last_post",
            "source": "Publishing Logs",
            "current_value": days_since_last_post,
            "expected_range": {"min": 0, "max": 3, "mean": 1},
            "deviation_pct": ((days_since_last_post - 1) / 1) * 100,
            "severity": "medium",
            "description": f"Publishing pipeline quiet for {days_since_last_post} days",
            "possible_causes": ["Scheduler may need restart", "Low content volume"],
            "recommended_action": "Monitor publishing activity; restart if inactive for 7+ days",
            "status": "new",
        })

    # ── 3. Pending directives anomaly ───────────────────────────────────────
    inboxes = ceo_data.get("inboxes", {})
    total_pending = inboxes.get("total_pending", 0)
    if total_pending > 20:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "pending_directives",
            "source": "Department Communication",
            "current_value": total_pending,
            "expected_range": {"min": 0, "max": 10, "mean": 5},
            "deviation_pct": ((total_pending - 5) / 5) * 100,
            "severity": "high",
            "description": f"{total_pending} pending directives across {len(inboxes.get('departments_with_pending', []))} departments",
            "possible_causes": ["Directives not processed", "Department receiver not running", "Executive backlog"],
            "recommended_action": "Run inbox_processor.py to clear pending directives",
            "status": "new",
        })
    elif total_pending > 5:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "pending_directives",
            "source": "Department Communication",
            "current_value": total_pending,
            "expected_range": {"min": 0, "max": 10, "mean": 5},
            "deviation_pct": ((total_pending - 5) / 5) * 100,
            "severity": "low",
            "description": f"{total_pending} directives still pending processing",
            "possible_causes": ["Normal processing lag", "Directives recently dispatched"],
            "recommended_action": "Process if more than 24 hours old",
            "status": "new",
        })

    # ── 4. Quality score drop anomaly ───────────────────────────────────────
    avg_quality = exec_data.get("average_quality_score", 100)
    if avg_quality < 70:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "average_decision_quality",
            "source": "Decision Executive",
            "current_value": avg_quality,
            "expected_range": {"min": 70, "max": 100, "mean": 90},
            "deviation_pct": ((avg_quality - 90) / 90) * 100 if avg_quality <= 90 else 0,
            "severity": "critical" if avg_quality < 50 else "high",
            "description": f"Decision quality score dropped to {avg_quality}/100",
            "possible_causes": ["Quality criteria not being met", "Missing evidence in dispatches"],
            "recommended_action": "Review decision quality tracker for failing dimensions",
            "status": "new",
        })

    # ── 5. Data source health — check CEO Dashboard availability ────────────
    if ceo_data.get("status") != "collected":
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "data_source_health",
            "source": "CEO Dashboard",
            "current_value": "unavailable",
            "expected_range": {"min": None, "max": None, "mean": None},
            "deviation_pct": 100.0,
            "severity": "critical",
            "description": "CEO Dashboard briefing is not available — core data source offline",
            "possible_causes": ["ceo_dashboard.py never run", "File corruption", "Directory structure changed"],
            "recommended_action": "Run 'python ceo_dashboard.py' to generate briefing",
            "status": "new",
        })

    # ── 6. Content queue anomaly ────────────────────────────────────────────
    queue = ceo_data.get("queue", {})
    day_dirs = queue.get("day_directories", 0)
    est_items = queue.get("estimated_content_items", 0)
    if day_dirs > 0 and est_items == 0:
        alert_seq += 1
        anomalies.append({
            "alert_id": f"ALT-{today.replace('-', '')}-{alert_seq:03d}",
            "date": _now_iso(),
            "metric": "content_queue_items",
            "source": "Queue Directory",
            "current_value": 0,
            "expected_range": {"min": 1, "max": None, "mean": None},
            "deviation_pct": -100.0,
            "severity": "medium",
            "description": f"{day_dirs} day directories exist but no content items detected",
            "possible_calls": ["Content items may be in non-standard format", "Directory structure changed"],
            "recommended_action": "Verify Queue directory content integrity",
            "status": "new",
        })

    return anomalies


# ═══════════════════════════════════════════════════════════════════════════════
# REPORT GENERATION
# ═══════════════════════════════════════════════════════════════════════════════


def generate_intelligence_report(
    ceo_data: dict,
    exec_data: dict,
    analytics_data: dict,
    comms_data: dict,
    gumroad_data: dict,
    woopsocial_data: dict,
    buffer_data: dict,
    gsc_data: dict,
    anomalies: list[dict],
    report_date: str = "",
) -> dict:
    """Generate the daily intelligence report matching the standard schema."""
    date = report_date or _today_str()
    summary_data = ceo_data.get("summary", {})
    publishing = ceo_data.get("publishing", {})

    # ── Source health ───────────────────────────────────────────────────────
    source_health = {}
    sources = {
        "CEO Dashboard": ceo_data.get("status", "not_available") == "collected",
        "Decision Executive": exec_data.get("status", "not_available") == "collected",
        "Analytics": analytics_data.get("status", "not_available") == "collected",
        "Department Communication": comms_data.get("status", "not_available") == "collected",
        "Gumroad API": gumroad_data.get("status") == "collected",
        "WoopSocial": woopsocial_data.get("status") == "collected",
        "Buffer": buffer_data.get("status") == "collected",
        "Google Search Console": gsc_data.get("status") == "collected",
    }
    for name, healthy in sources.items():
        source_health[name] = {
            "status": "healthy" if healthy else "down",
            "last_ok": _now_iso() if healthy else None,
            "error": None if healthy else "Data collection failed",
        }

    # ── Build data sources section ──────────────────────────────────────────
    def _src_status(name: str, data: dict) -> str:
        return "collected" if data.get("status") == "collected" else "failed"

    data_sources = [
        {
            "name": "CEO Dashboard",
            "status": _src_status("CEO Dashboard", ceo_data),
            "last_collected": _now_iso() if ceo_data.get("status") == "collected" else "",
        },
        {
            "name": "Decision Executive",
            "status": _src_status("Decision Executive", exec_data),
            "last_collected": _now_iso() if exec_data.get("status") == "collected" else "",
        },
        {
            "name": "Analytics",
            "status": _src_status("Analytics", analytics_data),
            "last_collected": _now_iso() if analytics_data.get("status") == "collected" else "",
        },
        {
            "name": "Department Communication",
            "status": _src_status("Department Communication", comms_data),
            "last_collected": _now_iso() if comms_data.get("status") == "collected" else "",
        },
        {
            "name": "Google Search Console",
            "status": _src_status("Google Search Console", gsc_data),
            "last_collected": _now_iso() if gsc_data.get("status") == "collected" else "",
        },
        {
            "name": "Gumroad API",
            "status": _src_status("Gumroad API", gumroad_data),
            "last_collected": _now_iso() if gumroad_data.get("status") == "collected" else "",
        },
        {
            "name": "WoopSocial",
            "status": _src_status("WoopSocial", woopsocial_data),
            "last_collected": _now_iso() if woopsocial_data.get("status") == "collected" else "",
        },
        {
            "name": "Buffer",
            "status": _src_status("Buffer", buffer_data),
            "last_collected": _now_iso() if buffer_data.get("status") == "collected" else "",
        },
    ]

    # ── Executive summary ───────────────────────────────────────────────────
    products = ceo_data.get("products", {})
    dept_health = ceo_data.get("department_health", {})

    summary_lines = []
    summary_lines.append(f"Daily Intelligence Report for {date}")
    summary_lines.append(f"Products: {products.get('total', 0)} total ({products.get('total_value', 0)} catalog value)")
    summary_lines.append(f"Revenue: ${summary_data.get('revenue', 0):.2f} — Pre-revenue phase")
    summary_lines.append(f"Publishing: {publishing.get('successful_posts', 0)} successful/{publishing.get('total_posts_logged', 0)} total posts")
    summary_lines.append(f"Dispatches: {exec_data.get('dispatch_count', 0)} executed, avg quality {exec_data.get('average_quality_score', 0)}/100")
    summary_lines.append(f"Pending Directives: {ceo_data.get('inboxes', {}).get('total_pending', 0)}")
    summary_lines.append(f"Dept Health: {dept_health.get('exists_with_code', 0)} with code / {dept_health.get('total', 0)} total")
    # ── Gumroad data for summary ────────────────────────────────────────────
    gumroad_prods = gumroad_data.get("products", []) if gumroad_data.get("status") == "collected" else []
    gumroad_revenue = gumroad_data.get("total_revenue", 0) if gumroad_data.get("status") == "collected" else 0
    gumroad_published = gumroad_data.get("published_count", 0) if gumroad_data.get("status") == "collected" else 0

    # ── GSC data ────────────────────────────────────────────────────────────
    gsc_clicks = gsc_data.get("clicks", 0) if gsc_data.get("status") == "collected" else 0
    gsc_imps = gsc_data.get("impressions", 0) if gsc_data.get("status") == "collected" else 0

    # ── Social data ─────────────────────────────────────────────────────────
    woopsocial_accounts = woopsocial_data.get("accounts_count", 0) if woopsocial_data.get("status") == "collected" else 0
    buffer_channels = buffer_data.get("connected_channels", 0) if buffer_data.get("status") == "collected" else 0

    summary_lines.append(f"Data Sources: {sum(1 for s in data_sources if s['status'] == 'collected')}/{len(data_sources)} collected")
    if gumroad_data.get("status") == "collected":
        summary_lines.append(f"Gumroad: {gumroad_published} published products, ${gumroad_data.get('catalog_value', 0):.2f} catalog value, ${gumroad_revenue:.2f} revenue, {gumroad_data.get('total_sales', 0)} sales")
    if gsc_data.get("status") == "collected":
        summary_lines.append(f"GSC: {gsc_clicks} clicks, {gsc_imps} impressions, position {gsc_data.get('avg_position', 0)}")
    if woopsocial_data.get("status") == "collected":
        summary_lines.append(f"WoopSocial: {woopsocial_accounts} accounts connected")
    if buffer_data.get("status") == "collected":
        summary_lines.append(f"Buffer: {buffer_channels} channels connected")
    summary_lines.append(f"Anomalies: {len([a for a in anomalies if a['severity'] in ('critical', 'high')])} critical/high, {len(anomalies)} total")

    # ── Build report ────────────────────────────────────────────────────────
    report = {
        "date": date,
        "generated_at": _now_iso(),
        "report_id": f"INTEL-{date}-{_short_id()}",
        "data_sources": data_sources,
        "revenue": {
            "today": summary_data.get("revenue", 0),
            "yesterday": 0.0,
            "this_week": 0.0,
            "this_month": 0.0,
            "daily_target": 71.43,
            "vs_target_pct": 0.0,
            "vs_yesterday_pct": 0.0,
            "products_sold_today": 0,
        },
        "traffic": {
            "total_visits": None,
            "top_sources": [],
            "gsc": {
                "clicks": gsc_clicks,
                "impressions": gsc_imps,
                "ctr": gsc_data.get("ctr", 0.0) if gsc_data.get("status") == "collected" else None,
                "avg_position": gsc_data.get("avg_position", None) if gsc_data.get("status") == "collected" else None,
            },
        },
        "engagement": {
            "total_social_engagement": None,
            "top_platform": publishing.get("platforms", [None])[0] if publishing.get("platforms") else None,
            "content_published_today": 0,
            "woopsocial": {
                "connected_accounts": woopsocial_accounts,
                "accounts_by_platform": woopsocial_data.get("accounts_by_platform", {}) if woopsocial_data.get("status") == "collected" else {},
                "recent_posts": woopsocial_data.get("recent_published_posts", 0) if woopsocial_data.get("status") == "collected" else 0,
            },
            "buffer": {
                "organization": buffer_data.get("organization", "") if buffer_data.get("status") == "collected" else "",
                "channels": buffer_data.get("channels", []) if buffer_data.get("status") == "collected" else [],
            },
            "gumroad": {
                "products": gumroad_data.get("products", []) if gumroad_data.get("status") == "collected" else [],
            },
        },
        "anomalies": anomalies,
        "opportunities": [],
        "source_health": source_health,
        "summary": "\n".join(summary_lines),
        # Extended section — BI-specific analysis
        "extended": {
            "products_total": products.get("total", 0),
            "products_by_status": products.get("by_status", {}),
            "products_total_value": products.get("total_value", 0),
            "products_avg_price": products.get("price_range", {}).get("avg", 0),
            "dispatches_total": exec_data.get("dispatch_count", 0),
            "decisions_logged": exec_data.get("decisions_log_count", 0),
            "avg_decision_quality": exec_data.get("average_quality_score", 0),
            "quality_scores_recorded": exec_data.get("quality_scores_count", 0),
            "latest_broadcast": exec_data.get("latest_broadcast_date", ""),
            "publishing_successful": publishing.get("successful_posts", 0),
            "publishing_total_attempts": publishing.get("total_posts_logged", 0),
            "publishing_platforms": publishing.get("platforms", []),
            "publishing_days_since_post": publishing.get("days_since_last_post", 0),
            "pending_directives": ceo_data.get("inboxes", {}).get("total_pending", 0),
            "acknowledgments": comms_data.get("total_acknowledgments", 0),
            "department_responses": comms_data.get("total_responses", 0),
            "day_directories": ceo_data.get("queue", {}).get("day_directories", 0),
            "estimated_content_items": ceo_data.get("queue", {}).get("estimated_content_items", 0),
            "script_outputs": ceo_data.get("production", {}).get("script_outputs", 0),
            "pipeline_runs": ceo_data.get("production", {}).get("pipeline_runs_logged", 0),
            "kpi_history_days": analytics_data.get("kpi_history_days", 0),
            "departments_with_code": dept_health.get("exists_with_code", 0),
            "departments_doc_only": dept_health.get("exists_doc_only", 0),
            "departments_missing": dept_health.get("missing", 0),
            "departments_total": dept_health.get("total", 0),
            "bi_inbox_pending": comms_data.get("bi_inbox_pending", 0),
            # New data sources
            "gumroad_total_products": gumroad_data.get("total_products", 0) if gumroad_data.get("status") == "collected" else 0,
            "gumroad_published": gumroad_data.get("published_count", 0) if gumroad_data.get("status") == "collected" else 0,
            "gumroad_catalog_value": gumroad_data.get("catalog_value", 0) if gumroad_data.get("status") == "collected" else 0,
            "gumroad_total_sales": gumroad_data.get("total_sales", 0) if gumroad_data.get("status") == "collected" else 0,
            "gumroad_total_revenue": gumroad_data.get("total_revenue", 0) if gumroad_data.get("status") == "collected" else 0,
            "woopsocial_accounts": woopsocial_data.get("accounts_count", 0) if woopsocial_data.get("status") == "collected" else 0,
            "woopsocial_recent_posts": woopsocial_data.get("recent_published_posts", 0) if woopsocial_data.get("status") == "collected" else 0,
            "buffer_channels": buffer_data.get("connected_channels", 0) if buffer_data.get("status") == "collected" else 0,
            "buffer_organization": buffer_data.get("organization", "") if buffer_data.get("status") == "collected" else "",
            "gsc_clicks": gsc_data.get("clicks", 0) if gsc_data.get("status") == "collected" else 0,
            "gsc_impressions": gsc_data.get("impressions", 0) if gsc_data.get("status") == "collected" else 0,
            "gsc_ctr": gsc_data.get("ctr", 0) if gsc_data.get("status") == "collected" else 0,
            "gsc_avg_position": gsc_data.get("avg_position", 0) if gsc_data.get("status") == "collected" else 0,
        },
    }

    return report


def save_report(report: dict, report_date: str = "") -> dict:
    """Save the intelligence report to Reports directory and Analytics."""
    date = report_date or _today_str()
    report_id = report.get("report_id", f"INTEL-{date}")

    # Save to BI reports directory
    bi_path = REPORTS_DIR / f"{report_id}.json"
    with open(bi_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)

    # Save to Analytics/reports/ for cross-department visibility
    analytics_reports = ANALYTICS_DIR / "reports"
    analytics_reports.mkdir(parents=True, exist_ok=True)
    analytics_path = analytics_reports / f"intelligence-report-{date}.json"
    with open(analytics_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)

    # Save latest copy
    latest_path = BI_DIR / "latest-intelligence.json"
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)

    # Also append to master-intel log
    intel_log = INTEL_DIR / f"intel-{date}.jsonl"
    intel_log.parent.mkdir(parents=True, exist_ok=True)
    log_entry = {
        "report_id": report_id,
        "date": date,
        "generated_at": report.get("generated_at", _now_iso()),
        "n_anomalies": len(report.get("anomalies", [])),
        "n_opportunities": len(report.get("opportunities", [])),
        "n_sources": len(report.get("data_sources", [])),
        "status": "complete",
    }
    try:
        with open(intel_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except OSError:
        pass

    return {
        "report_id": report_id,
        "bi_report_path": str(bi_path),
        "analytics_report_path": str(analytics_path),
        "latest_path": str(latest_path),
        "intel_log": str(intel_log),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# ROUTING TO EXECUTIVE DECISION
# ═══════════════════════════════════════════════════════════════════════════════


def route_to_executive(report: dict, dry_run: bool = False) -> dict:
    """Route the intelligence report to Executive Decision via Department Communication.

    Creates an inbox directive for the Executive Decision Department with
    the report's key findings and anomaly alerts.
    """
    date = report.get("date", _today_str())
    anomalies = report.get("anomalies", [])
    critical_anomalies = [a for a in anomalies if a["severity"] in ("critical", "high")]

    # Build directive
    directive = {
        "directive_id": f"BI-INTEL-{date}-{_short_id()}",
        "from_department": "Business-Intelligence",
        "to_department": "Decision-Executive",
        "type": "intelligence_report",
        "date": date,
        "generated_at": report.get("generated_at", _now_iso()),
        "report_id": report.get("report_id", ""),
        "summary": report.get("summary", "")[:500],
        "anomalies_count": len(anomalies),
        "critical_anomalies": len(critical_anomalies),
        "key_metrics": {
            "products_total": report.get("extended", {}).get("products_total", 0),
            "revenue": report.get("revenue", {}).get("today", 0),
            "avg_quality": report.get("extended", {}).get("avg_decision_quality", 0),
            "pending_directives": report.get("extended", {}).get("pending_directives", 0),
            "publishing_days_since_post": report.get("extended", {}).get("publishing_days_since_post", 0),
        },
        "action_required": len(critical_anomalies) > 0,
        "priority": "high" if critical_anomalies else "normal",
        "status": "pending",
    }

    if dry_run:
        return {
            "status": "dry_run",
            "directive": directive,
            "message": "Dry run — directive built but NOT sent to Executive inbox",
        }

    # Write directive to Executive Decision inbox
    exec_inbox = INBOX_DIR / "Decision-Executive"
    exec_inbox.mkdir(parents=True, exist_ok=True)
    directive_path = exec_inbox / f"{directive['directive_id']}.json"
    with open(directive_path, "w", encoding="utf-8") as f:
        json.dump(directive, f, indent=2, ensure_ascii=False)

    # Also write to BI outbox for cross-reference
    bi_outbox = OUTBOX_DIR / "Business-Intelligence"
    bi_outbox.mkdir(parents=True, exist_ok=True)
    outbox_path = bi_outbox / f"{directive['directive_id']}.json"
    with open(outbox_path, "w", encoding="utf-8") as f:
        json.dump(directive, f, indent=2, ensure_ascii=False)

    # Also save as evidence
    evidence_dir = BI_DIR / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    evidence_path = evidence_dir / f"{directive['directive_id']}.json"
    with open(evidence_path, "w", encoding="utf-8") as f:
        json.dump(directive, f, indent=2, ensure_ascii=False)

    return {
        "status": "routed",
        "directive_id": directive["directive_id"],
        "directive_path": str(directive_path),
        "outbox_path": str(outbox_path),
        "anomalies_routed": len(anomalies),
        "critical_anomalies": len(critical_anomalies),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════════════════════════════════════════════


def check_health() -> dict:
    """Quick health check of all BI data sources."""
    health = {
        "business_intelligence": {"status": "ok", "version": "1.0.0"},
        "timestamp": _now_iso(),
        "date": _today_str(),
        "sources": {},
    }

    # Check CEO Dashboard
    ceo_exists = CEO_BRIEFING.exists()
    health["sources"]["ceo_dashboard"] = {
        "available": ceo_exists,
        "path": str(CEO_BRIEFING),
        "status": "healthy" if ceo_exists else "missing",
    }

    # Check Decision Executive
    dec_log_exists = DECISIONS_LOG.exists()
    health["sources"]["decision_executive"] = {
        "available": dec_log_exists,
        "path": str(DECISIONS_LOG),
        "status": "healthy" if dec_log_exists else "missing",
    }

    # Check Analytics
    analytics_exists = ANALYTICS_DIR.exists()
    kpi_count = len(list(glob.glob(str(KPIS_DIR / "kpi-*.json"))))
    health["sources"]["analytics"] = {
        "available": analytics_exists,
        "kpi_files": kpi_count,
        "path": str(ANALYTICS_DIR),
        "status": "healthy" if analytics_exists else "missing",
    }

    # Check Department Communication
    comms_exists = COMMS_DIR.exists()
    health["sources"]["department_communication"] = {
        "available": comms_exists,
        "path": str(COMMS_DIR),
        "status": "healthy" if comms_exists else "missing",
    }

    # Check Gumroad API
    gumroad_key = bool(os.environ.get("GUMROAD_API_KEY"))
    health["sources"]["gumroad_api"] = {
        "available": gumroad_key,
        "status": "healthy" if gumroad_key else "not_configured",
    }

    # Check WoopSocial
    woopsocial_key = bool(os.environ.get("WOOP_API_KEY"))
    health["sources"]["woopsocial"] = {
        "available": woopsocial_key,
        "status": "healthy" if woopsocial_key else "not_configured",
    }

    # Check Buffer
    buffer_token = bool(os.environ.get("BUFFER_ACCESS_TOKEN"))
    health["sources"]["buffer"] = {
        "available": buffer_token,
        "status": "healthy" if buffer_token else "not_configured",
    }

    # Check GSC
    gsc_token_file = GSC_TOKEN_FILE.exists()
    health["sources"]["google_search_console"] = {
        "available": gsc_token_file,
        "oauth_file": str(GSC_TOKEN_FILE) if gsc_token_file else "",
        "status": "healthy" if gsc_token_file else "not_configured",
    }

    # Check reports directory
    reports_exist = REPORTS_DIR.exists()
    prev_reports = len(list(REPORTS_DIR.glob("*.json"))) if reports_exist else 0
    health["sources"]["reports"] = {
        "available": reports_exist,
        "existing_reports": prev_reports,
        "status": "healthy" if reports_exist else "missing",
    }

    all_healthy = all(
        s["status"] == "healthy" for s in health["sources"].values()
    )
    health["overall_health"] = "healthy" if all_healthy else "degraded"
    health["sources_healthy"] = sum(1 for s in health["sources"].values() if s["status"] == "healthy")
    health["sources_total"] = len(health["sources"])

    return health


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN / CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Business Intelligence Department — Daily Intelligence Agent"
    )
    parser.add_argument("--check-health", action="store_true",
                        help="Quick health check of all data sources")
    parser.add_argument("--anomalies-only", action="store_true",
                        help="Run anomaly detection only")
    parser.add_argument("--publish", action="store_true",
                        help="Generate report and route to Executive Decision")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview routing without creating inbox directives")
    parser.add_argument("--json", action="store_true",
                        help="Output report as JSON to stdout")
    parser.add_argument("--date", type=str, default="",
                        help="Report date override (YYYY-MM-DD)")
    args = parser.parse_args()

    report_date = args.date or _today_str()

    # ── Health check mode ───────────────────────────────────────────────────
    if args.check_health:
        health = check_health()
        if args.json:
            print(json.dumps(health, indent=2, default=str))
        else:
            print(f"\n{'='*60}")
            print("  BUSINESS INTELLIGENCE — HEALTH CHECK")
            print(f"{'='*60}")
            print(f"  Overall:        {health['overall_health'].upper()}")
            print(f"  Sources OK:     {health['sources_healthy']}/{health['sources_total']}")
            print(f"  Date:           {health['date']}")
            print(f"  Timestamp:      {health['timestamp']}")
            print()
            for name, info in health["sources"].items():
                icon = "✅" if info["status"] == "healthy" else "❌"
                print(f"  {icon} {name:30s} {info['status']}")
            print(f"{'='*60}")
        return 0

    # ── Collect data from all sources ───────────────────────────────────────
    if not args.json:
        print(f"\n{'='*60}")
        print(f"  BUSINESS INTELLIGENCE — DAILY REPORT")
        print(f"  Date: {report_date}")
        print(f"{'='*60}")
        print()

    if not args.json:
        print("  [1/9] Collecting CEO Dashboard data...", end=" ")
        sys.stdout.flush()
    ceo_data = collect_ceo_dashboard()
    if not args.json:
        print(f"{ceo_data.get('status', 'error').upper()}")
        print(f"        Products: {ceo_data.get('products', {}).get('total', 0)} | "
              f"Posts: {ceo_data.get('publishing', {}).get('successful_posts', 0)} | "
              f"Pending: {ceo_data.get('inboxes', {}).get('total_pending', 0)}")

    if not args.json:
        print("  [2/9] Collecting Decision Executive data...", end=" ")
        sys.stdout.flush()
    exec_data = collect_decision_executive()
    if not args.json:
        print(f"{exec_data.get('status', 'error').upper()}")
        print(f"        Decisions: {exec_data.get('decisions_log_count', 0)} | "
              f"Quality: {exec_data.get('average_quality_score', 0)}/100 | "
              f"Dispatches: {exec_data.get('dispatch_count', 0)}")

    if not args.json:
        print("  [3/9] Collecting Analytics data...", end=" ")
        sys.stdout.flush()
    analytics_data = collect_analytics_data()
    if not args.json:
        print(f"{analytics_data.get('status', 'error').upper()}")
        print(f"        KPI history: {analytics_data.get('kpi_history_days', 0)} days | "
              f"Intel entries: {analytics_data.get('intel_entries_count', 0)}")

    if not args.json:
        print("  [4/9] Collecting Department Communication data...", end=" ")
        sys.stdout.flush()
    comms_data = collect_department_comms()
    if not args.json:
        print(f"{comms_data.get('status', 'error').upper()}")
        print(f"        Responses: {comms_data.get('total_responses', 0)} | "
              f"Acks: {comms_data.get('total_acknowledgments', 0)} | "
              f"Archived: {comms_data.get('total_archived', 0)}")

    if not args.json:
        print("  [5/9] Collecting Gumroad data...", end=" ")
        sys.stdout.flush()
    gumroad_data = collect_gumroad()
    if not args.json:
        print(f"{'collected' if gumroad_data.get('status') == 'collected' else 'failed'}")
        print(f"        Products: {gumroad_data.get('total_products', 0)} | "
              f"Published: {gumroad_data.get('published_count', 0)} | "
              f"Revenue: ${gumroad_data.get('total_revenue', 0):.2f}")

    if not args.json:
        print("  [6/9] Collecting WoopSocial data...", end=" ")
        sys.stdout.flush()
    woopsocial_data = collect_woopsocial()
    if not args.json:
        print(f"{'collected' if woopsocial_data.get('status') == 'collected' else 'failed'}")
        print(f"        Accounts: {woopsocial_data.get('accounts_count', 0)} | "
              f"Recent posts: {woopsocial_data.get('recent_published_posts', 0)}")

    if not args.json:
        print("  [7/9] Collecting Buffer data...", end=" ")
        sys.stdout.flush()
    buffer_data = collect_buffer()
    if not args.json:
        print(f"{'collected' if buffer_data.get('status') == 'collected' else 'failed'}")
        print(f"        Channels: {buffer_data.get('connected_channels', 0)} | "
              f"Org: {buffer_data.get('organization', 'N/A')}")

    if not args.json:
        print("  [8/9] Collecting Google Search Console data...", end=" ")
        sys.stdout.flush()
    gsc_data = collect_gsc()
    if not args.json:
        print(f"{'collected' if gsc_data.get('status') == 'collected' else 'failed'}")
        print(f"        Clicks: {gsc_data.get('clicks', 0)} | "
              f"Impressions: {gsc_data.get('impressions', 0)} | "
              f"Position: {gsc_data.get('avg_position', 0):.1f}")

    # ── Detect anomalies ────────────────────────────────────────────────────
    if not args.json:
        print("  [9/9] Detecting anomalies...", end=" ")
        sys.stdout.flush()
    anomalies = detect_anomalies(ceo_data, analytics_data, exec_data)
    if not args.json:
        print(f"DONE")
        if anomalies:
            print(f"        {len(anomalies)} anomalies detected:")
            for a in anomalies:
                sev_icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}
                icon = sev_icon.get(a["severity"], "•")
                print(f"        {icon} [{a['severity'].upper()}] {a['metric']}: {a['description'][:80]}")
        else:
            print(f"        ✅ No anomalies detected — all metrics nominal")

    if args.anomalies_only:
        result = {
            "date": report_date,
            "anomalies": anomalies,
            "anomalies_count": len(anomalies),
            "critical_count": len([a for a in anomalies if a["severity"] in ("critical", "high")]),
        }
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        return 0

    # ── Generate report ─────────────────────────────────────────────────────
    if not args.json:
        print("\n  Generating intelligence report...", end=" ")
        sys.stdout.flush()

    report = generate_intelligence_report(
        ceo_data=ceo_data,
        exec_data=exec_data,
        analytics_data=analytics_data,
        comms_data=comms_data,
        gumroad_data=gumroad_data,
        woopsocial_data=woopsocial_data,
        buffer_data=buffer_data,
        gsc_data=gsc_data,
        anomalies=anomalies,
        report_date=report_date,
    )

    # ── Save report ─────────────────────────────────────────────────────────
    saved = save_report(report, report_date=report_date)
    if not args.json:
        print("SAVED")
        print(f"        Report ID: {report.get('report_id', 'N/A')}")
        print(f"        Path: {saved.get('bi_report_path', 'N/A')}")

    # ── Route to Executive Decision ─────────────────────────────────────────
    if args.publish:
        if not args.json:
            print("  Routing to Executive Decision...", end=" ")
            sys.stdout.flush()
        route_result = route_to_executive(report, dry_run=args.dry_run)
        if not args.json:
            print(f"{route_result.get('status', 'error').upper()}")
            print(f"        Directive: {route_result.get('directive_id', 'N/A')}")
            if route_result.get("critical_anomalies", 0) > 0:
                print(f"        ⚠️  {route_result.get('critical_anomalies', 0)} critical/high anomalies routed")

    # ── Output ──────────────────────────────────────────────────────────────
    if args.json:
        print(json.dumps(report, indent=2, default=str))
    else:
        print(f"\n{'='*60}")
        print("  REPORT COMPLETE")
        print(f"{'='*60}")
        print(f"  Report ID:    {report.get('report_id', 'N/A')}")
        print(f"  Date:         {report.get('date', 'N/A')}")
        print(f"  Data Sources: {sum(1 for s in report.get('data_sources', []) if s['status'] == 'collected')}/{len(report.get('data_sources', []))}")
        print(f"  Anomalies:    {len(anomalies)}")
        print(f"  Summary:")
        for line in report.get("summary", "").split("\n"):
            print(f"    {line}")
        print(f"{'='*60}")

    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
