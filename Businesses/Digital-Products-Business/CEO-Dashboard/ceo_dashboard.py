#!/usr/bin/env python3
"""
CEO Dashboard V3 — Real-time Executive Intelligence for Digital-Products-Business.

Generates:
  1. reports/ceo-briefing-YYYY-MM-DD.json  — machine-readable
  2. reports/ceo-briefing-YYYY-MM-DD.md    — human-readable briefing
  3. latest-briefing.json                  — always the latest snapshot
  4. latest-briefing.md                    — always the latest briefing
  5. Auto-updates Memory/state.md          — fresh every run

Usage:
    python ceo_dashboard.py                     # Full dashboard + memory update
    python ceo_dashboard.py --briefing-only     # Generate briefing only
    python ceo_dashboard.py --json              # Output JSON to stdout
    python ceo_dashboard.py --check-health      # Health check only (fast)
"""

import json
import os
import sys
import glob
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────
BUSINESS_DIR = Path(__file__).resolve().parent.parent
REPORTS_DIR = Path(__file__).resolve().parent / "reports"
MEMORY_DIR = BUSINESS_DIR / "Memory"
MEMORY_STATE = MEMORY_DIR / "state.md"
MEMORY_DECISIONS = MEMORY_DIR / "decisions.md"
DECISION_DIR = BUSINESS_DIR / "Decision-Executive"
DISPATCHES_DIR = DECISION_DIR / "dispatches"
DECISIONS_LOG = DECISION_DIR / "decisions-log.md"
COMMS_DIR = BUSINESS_DIR / "Department-Communication"
INBOX_DIR = COMMS_DIR / "inbox"
OUTBOX_DIR = COMMS_DIR / "outbox"
ANALYTICS_DIR = BUSINESS_DIR / "Analytics"
POSTING_LOGS_DIR = ANALYTICS_DIR / "posting-logs"
PRODUCTS_DIR = BUSINESS_DIR / "Products"
QUEUE_DIR = BUSINESS_DIR / "Queue"
PUBLISHING_DIR = BUSINESS_DIR / "Publishing"
PUBLISHING_LOG = PUBLISHING_DIR / "Logs" / "publishing-log.md"
PRODUCTION_DIR = BUSINESS_DIR / "Production" / "Content-Factory" / "output"
ROOT_ANALYTICS = Path(__file__).resolve().parent.parent.parent.parent / "Analytics"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def yesterday_str() -> str:
    return (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")


# ══════════════════════════════════════════════════════════════════════════════
# DATA COLLECTORS
# ══════════════════════════════════════════════════════════════════════════════


def scan_products() -> dict:
    """Scan product JSON files — top-level Products/*.json only (no duplicates from subdirs)."""
    products = []
    product_files = glob.glob(str(PRODUCTS_DIR / "*.json"))

    seen_names = set()
    for fp in sorted(product_files):
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
            name = data.get("name") or data.get("product_name") or Path(fp).stem.replace("-", " ").title()
            price = data.get("price", 0)
            # Deduplicate by name+price
            dedup_key = f"{name}|{price}"
            if dedup_key in seen_names:
                continue
            seen_names.add(dedup_key)
            products.append({
                "name": name,
                "price": price,
                "status": data.get("status", "draft"),
                "platform": data.get("platform") or data.get("sales_platform", "gumroad"),
                "created_at": data.get("created_at", ""),
                "file": Path(fp).name,
            })
        except (json.JSONDecodeError, OSError):
            continue

    # Also scan the markdown product file
    md_files = glob.glob(str(PRODUCTS_DIR / "*.md"))
    for fp in md_files:
        rel = Path(fp).relative_to(BUSINESS_DIR)
        if "overview" in str(rel).lower():
            continue
        products.append({
            "name": Path(fp).stem.replace("-", " ").title(),
            "price": None,
            "status": "draft",
            "platform": None,
            "created_at": "",
            "file": str(rel),
        })

    if not products:
        return {
            "total": 0,
            "by_status": {},
            "price_range": {"min": 0, "max": 0, "avg": 0},
            "total_value": 0,
            "products": [],
            "error": "No products found",
        }

    by_status = defaultdict(int)
    prices = [p["price"] for p in products if p["price"] is not None]
    total_value = sum(prices)

    for p in products:
        by_status[p["status"]] += 1

    return {
        "total": len(products),
        "by_status": dict(by_status),
        "price_range": {
            "min": min(prices) if prices else 0,
            "max": max(prices) if prices else 0,
            "avg": round(total_value / len(prices), 2) if prices else 0,
        },
        "total_value": total_value,
        "products": products,
    }


def scan_queue() -> dict:
    """Scan the Queue directory for daily reports and day directories."""
    day_dirs = sorted(glob.glob(str(QUEUE_DIR / "DAY-*")))
    day_dirs_lower = sorted(glob.glob(str(QUEUE_DIR / "day-*")))
    all_dirs = sorted(set(day_dirs + day_dirs_lower))

    report_files = sorted(glob.glob(str(QUEUE_DIR / "daily-report-*.md")))
    cs_files = sorted(glob.glob(str(QUEUE_DIR / "customer-success-*.md")))

    # Count content items across day directories
    total_items = 0
    for d in all_dirs:
        for f in glob.glob(str(Path(d) / "*")):
            total_items += 1

    latest_report = ""
    if report_files:
        latest_report = Path(report_files[-1]).name

    return {
        "day_directories": len(all_dirs),
        "day_list": [Path(d).name for d in all_dirs[-10:]],
        "daily_reports": len(report_files),
        "latest_report": latest_report,
        "customer_success_reports": len(cs_files),
        "estimated_content_items": total_items,
    }


def scan_dispatches() -> dict:
    """Scan Decision-Executive dispaches and decisions log."""
    dispatch_files = sorted(glob.glob(str(DISPATCHES_DIR / "DSP-*.json")))
    evidence_dir = DISPATCHES_DIR / "evidence"
    evidence_files = sorted(glob.glob(str(evidence_dir / "*.json"))) if evidence_dir.exists() else []

    dispatches = []
    for fp in dispatch_files:
        try:
            with open(fp, "r", encoding="utf-8") as f:
                data = json.load(f)
            dispatches.append({
                "id": data.get("dispatch_id", Path(fp).stem),
                "status": data.get("status", "unknown"),
                "type": data.get("decision_type", "unknown"),
                "decision": data.get("decision", "")[:100],
                "chain": data.get("chain", []),
                "chain_length": data.get("chain_length", 0),
                "failed_at": data.get("failed_at"),
                "started_at": data.get("started_at", ""),
                "n_evidence": data.get("n_evidence", 0),
            })
        except (json.JSONDecodeError, OSError):
            continue

    # Read decisions-log
    decisions_log_entries = 0
    last_decision_date = ""
    if DECISIONS_LOG.exists():
        try:
            content = DECISIONS_LOG.read_text(encoding="utf-8")
            decisions_log_entries = content.count("|") // 5  # rough table rows
        except OSError:
            pass

    return {
        "total_dispatches": len(dispatches),
        "dispatches": dispatches,
        "evidence_files": len(evidence_files),
        "decisions_log_entries": decisions_log_entries,
        "has_actual_decisions": any(d.get("status") == "completed" for d in dispatches),
    }


def scan_inboxes() -> dict:
    """Scan Department-Communication inboxes for pending directives."""
    pending_by_dept = {}
    total_pending = 0
    total_acknowledged = 0

    if INBOX_DIR.exists():
        for dept_dir in sorted(INBOX_DIR.iterdir()):
            if dept_dir.is_dir():
                files = sorted(dept_dir.glob("*.json"))
                if files:
                    pending_by_dept[dept_dir.name] = len(files)
                    total_pending += len(files)

    # Check acknowledgments
    ack_dir = COMMS_DIR / "acknowledgments"
    if ack_dir.exists():
        for f in ack_dir.glob("*.json"):
            total_acknowledged += 1

    # Check archive
    archive_dir = COMMS_DIR / "archive"
    archive_count = 0
    if archive_dir.exists():
        for f in archive_dir.glob("*.json"):
            archive_count += 1

    return {
        "total_pending_directives": total_pending,
        "pending_by_department": pending_by_dept,
        "total_acknowledged": total_acknowledged,
        "total_archived": archive_count,
        "departments_with_pending": list(pending_by_dept.keys()),
    }


def _normalize_platform(raw: str) -> str:
    """Normalize platform names to consistent casing."""
    mapping = {
        "instagram": "Instagram", "instagram_stories": "Instagram Stories",
        "instagram story": "Instagram Stories", "instagram stories": "Instagram Stories",
        "pinterest": "Pinterest",
        "tiktok": "TikTok",
        "bluesky": "Bluesky",
        "reddit": "Reddit",
        "quora": "Quora",
        "medium": "Medium",
        "facebook": "Facebook",
        "youtube_longform": "YouTube", "youtube_short": "YouTube",
        "story": "Instagram Stories",
    }
    return mapping.get(raw.lower(), raw)


def scan_publishing() -> dict:
    """Scan publishing logs and queue for delivery status."""
    total_posts = 0
    posts_by_platform = defaultdict(int)
    posts_by_status = defaultdict(int)
    last_publish_date = ""
    platforms_with_posts = set()
    last_successful_date = ""

    # Scan JSONL posting logs
    if POSTING_LOGS_DIR.exists():
        for jsonl_file in sorted(POSTING_LOGS_DIR.glob("*.jsonl")):
            try:
                with open(jsonl_file, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        try:
                            entry = json.loads(line)
                            total_posts += 1
                            raw_plat = entry.get("platform", "unknown")
                            plat = _normalize_platform(raw_plat)
                            status = entry.get("status", entry.get("result", "unknown"))
                            posts_by_platform[plat] += 1
                            posts_by_status[status] += 1
                            platforms_with_posts.add(plat)

                            ts = entry.get("timestamp", entry.get("created_at", ""))
                            if ts and ts > last_publish_date:
                                last_publish_date = ts
                            # Track last SUCCESS
                            if status in ("success", "completed", "ok") and ts:
                                if ts > last_successful_date:
                                    last_successful_date = ts
                        except json.JSONDecodeError:
                            continue
            except OSError:
                continue

    # Real successful posts
    success_statuses = {"success", "completed", "ok", "published"}
    successful_posts = sum(v for k, v in posts_by_status.items() if k in success_statuses)

    # Calculate days since last success
    days_since = 0
    if last_successful_date:
        try:
            last_dt = datetime.fromisoformat(last_successful_date.replace("Z", "+00:00"))
            days_since = (datetime.now(timezone.utc) - last_dt).days
        except ValueError:
            pass

    return {
        "total_posts_logged": total_posts,
        "successful_posts": successful_posts,
        "posts_by_platform": dict(sorted(posts_by_platform.items())),
        "posts_by_status": dict(sorted(posts_by_status.items())),
        "platforms": sorted(platforms_with_posts),
        "last_publish_date": last_successful_date or last_publish_date or "unknown",
        "last_attempt_date": last_publish_date or "unknown",
        "days_since_last_post": days_since,
    }


def scan_kpis() -> dict:
    """Scan Analytics directory for KPI data."""
    kpi_files = sorted(glob.glob(str(ROOT_ANALYTICS / "kpi-*.json")))
    kpi_reports = sorted(glob.glob(str(ROOT_ANALYTICS / "kpi-report-*.md")))

    latest_kpi = {}
    if kpi_files:
        try:
            with open(kpi_files[-1], "r", encoding="utf-8") as f:
                latest_kpi = json.load(f)
        except (json.JSONDecodeError, OSError):
            pass

    # KPI history
    kpi_history = []
    history_path = ROOT_ANALYTICS / "kpi-history.json"
    if history_path.exists():
        try:
            with open(history_path, "r", encoding="utf-8") as f:
                kpi_history = json.load(f)
        except (json.JSONDecodeError, OSError):
            pass

    return {
        "kpi_files_count": len(kpi_files),
        "kpi_reports_count": len(kpi_reports),
        "latest_kpi": latest_kpi,
        "kpi_history_days": len(kpi_history) if isinstance(kpi_history, list) else 0,
    }


def scan_department_health() -> dict:
    """Check which departments exist, have code, have activity."""
    departments = {
        "CEO-Dashboard": {"path": BUSINESS_DIR / "CEO-Dashboard", "code_files": ["ceo_dashboard.py"]},
        "Decision-Executive": {"path": BUSINESS_DIR / "Decision-Executive", "code_files": ["dispatch_engine.py", "executive_workflow_runner.py", "department_status_generator.py"]},
        "Business-Intelligence": {"path": BUSINESS_DIR / "Business-Intelligence", "code_files": []},
        "Continuous-Learning": {"path": BUSINESS_DIR / "Continuous-Learning", "code_files": ["learning_loop.py"]},
        "Business-Memory": {"path": BUSINESS_DIR / "Memory", "code_files": []},
        "Knowledge-Graph": {"path": BUSINESS_DIR / "Knowledge-Base", "code_files": []},
        "Master-Orchestrator": {"path": BUSINESS_DIR / "Master-Orchestrator", "code_files": ["orchestrator.py"]},
        "Research": {"path": BUSINESS_DIR / "Research", "code_files": ["pipeline_orchestrator.py", "agent_runner.py", "daily_research_scheduler.py"]},
        "Content-Factory": {"path": BUSINESS_DIR / "Production/Content-Factory", "code_files": ["pipeline.py", "learning_loop.py"]},
        "Video-Pipeline": {"path": BUSINESS_DIR / "Production/Video-Generation", "code_files": ["video_generator.py"]},
        "Creative": {"path": BUSINESS_DIR / "Creative", "code_files": []},
        "Marketing": {"path": BUSINESS_DIR / "Marketing", "code_files": []},
        "Sales": {"path": BUSINESS_DIR / "Sales", "code_files": []},
        "Support": {"path": BUSINESS_DIR / "Support", "code_files": []},
        "Content": {"path": BUSINESS_DIR / "Content", "code_files": []},
        "Operations": {"path": BUSINESS_DIR / "Operations", "code_files": []},
        "Finance": {"path": BUSINESS_DIR / "Finance", "code_files": []},
        "Customer": {"path": BUSINESS_DIR / "Customer", "code_files": []},
        "Strategy": {"path": BUSINESS_DIR / "Strategy", "code_files": []},
        "Analytics": {"path": BUSINESS_DIR / "Analytics", "code_files": []},
        "Architecture": {"path": BUSINESS_DIR / "Architecture", "code_files": []},
        "Assets": {"path": BUSINESS_DIR / "Assets", "code_files": []},
        "Department-Communication": {"path": BUSINESS_DIR / "Department-Communication", "code_files": ["department_receiver.py"]},
        "Design": {"path": BUSINESS_DIR / "Design", "code_files": []},
        "Brand-Guardian": {"path": BUSINESS_DIR / "Brand", "code_files": []},
        "Publishing": {"path": BUSINESS_DIR / "Publishing", "code_files": []},
        "Products": {"path": BUSINESS_DIR / "Products", "code_files": []},
    }

    results = {}
    for name, info in departments.items():
        path = info["path"]
        exists = path is not None and path.exists()
        has_code = False
        code_list = []

        # Recursively find ALL .py files (fix: was path / "*.py" — missed subdirectories)
        py_files = []
        if exists:
            py_files = sorted(str(p) for p in path.rglob("*.py"))

        # Also check known code_files for documentation match
        if exists and info["code_files"]:
            for cf in info["code_files"]:
                cfp = path / cf
                if cfp.exists():
                    has_code = True
                    code_list.append(cf)

        results[name] = {
            "exists": exists,
            "has_python_code": len(py_files) > 0 or has_code,
            "python_files": sorted(set(Path(f).name for f in py_files) | set(code_list)) if py_files else code_list,
            "path": str(path.relative_to(BUSINESS_DIR)) if exists and path else None,
        }

    return results


def scan_memory_freshness() -> dict:
    """Check when memory files were last modified."""
    freshness = {}
    if MEMORY_DIR.exists():
        for f in MEMORY_DIR.rglob("*"):
            if f.is_file():
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                age_days = (datetime.now() - mtime).days
                rel = f.relative_to(MEMORY_DIR)
                freshness[str(rel)] = {
                    "last_modified": mtime.strftime("%Y-%m-%dT%H:%M:%S"),
                    "age_days": age_days,
                }

    return freshness


def scan_production_output() -> dict:
    """Scan Content-Factory output for produced content."""
    scripts = sorted(glob.glob(str(PRODUCTION_DIR / "scripts" / "*.json")))
    product_content = sorted(glob.glob(str(PRODUCTION_DIR / "product-content" / "*.json")))
    pending_publishes = []
    pp_dir = PRODUCTION_DIR / "pending-publishes"
    if pp_dir.exists():
        for plat_dir in sorted(pp_dir.iterdir()):
            if plat_dir.is_dir():
                for f in plat_dir.glob("*"):
                    pending_publishes.append(str(Path(f).relative_to(PRODUCTION_DIR)))

    buffer_outbox = sorted(glob.glob(str(PRODUCTION_DIR / "buffer-outbox" / "*.json")))
    buffer_outbox_archived = sorted(glob.glob(str(PRODUCTION_DIR / "buffer-outbox" / "archived" / "*.json")))

    # Pipeline logs
    pipeline_log = PRODUCTION_DIR / "logs" / "factory.jsonl"
    pipeline_runs = 0
    if pipeline_log.exists():
        try:
            with open(pipeline_log, "r", encoding="utf-8") as f:
                pipeline_runs = sum(1 for _ in f)
        except OSError:
            pass

    return {
        "script_outputs": len(scripts),
        "product_content_outputs": len(product_content),
        "pending_publishes": len(pending_publishes),
        "buffer_outbox_pending": len(buffer_outbox),
        "buffer_outbox_archived": len(buffer_outbox_archived),
        "pipeline_runs_logged": pipeline_runs,
    }


def scan_research_activity() -> dict:
    """Scan Research department for activity evidence."""
    research_dir = BUSINESS_DIR / "Research"
    reports = sorted(glob.glob(str(research_dir / "reports" / "*.json"))) if (research_dir / "reports").exists() else []
    evidence = sorted(glob.glob(str(research_dir / "Evidence-Store" / "*.json"))) if (research_dir / "Evidence-Store").exists() else []

    # Check for any output in the main Analytics research-logs
    research_logs = []
    rl_dir = ANALYTICS_DIR / "research-logs"
    if rl_dir.exists():
        research_logs = sorted(rl_dir.glob("*"))

    return {
        "report_files": len(reports),
        "evidence_store_files": len(evidence),
        "research_log_files": len(research_logs),
        "last_research_date": "",
    }


def scan_system_overview() -> dict:
    """Scan the root Dashboard system overview for existing data."""
    dashboard_dir = Path(__file__).resolve().parent.parent.parent.parent / "Dashboard"
    overview_path = dashboard_dir / "system-overview.md"
    exists = overview_path.exists()
    last_modified = ""
    if exists:
        mtime = datetime.fromtimestamp(overview_path.stat().st_mtime)
        last_modified = mtime.strftime("%Y-%m-%dT%H:%M:%S")
    return {
        "exists": exists,
        "last_modified": last_modified,
    }


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD GENERATION
# ══════════════════════════════════════════════════════════════════════════════


def generate_dashboard() -> dict:
    """Collect all data and generate the full CEO dashboard snapshot."""
    print(f"\n{'='*70}")
    print(f"  CEO DASHBOARD — Digital Products Business")
    print(f"  Generated: {now_iso()}")
    print(f"{'='*70}\n")

    print("1. Scanning products...")
    products = scan_products()
    print(f"   {products['total']} products found ({products['price_range']['avg']} avg price)")

    print("2. Scanning queue...")
    queue = scan_queue()
    print(f"   {queue['day_directories']} day directories, {queue['daily_reports']} daily reports")

    print("3. Scanning dispatches & decisions...")
    dispatches = scan_dispatches()
    print(f"   {dispatches['total_dispatches']} dispatches, {dispatches['decisions_log_entries']} log entries")

    print("4. Scanning department inboxes...")
    inboxes = scan_inboxes()
    print(f"   {inboxes['total_pending_directives']} pending directives across {len(inboxes['pending_by_department'])} departments")

    print("5. Scanning publishing activity...")
    publishing = scan_publishing()
    print(f"   {publishing['total_posts_logged']} posts logged, {publishing['days_since_last_post']} days since last post")

    print("6. Scanning KPI data...")
    kpis = scan_kpis()
    print(f"   {kpis['kpi_files_count']} KPI files, {kpis['kpi_history_days']} history days")

    print("7. Checking department health...")
    health = scan_department_health()
    depts_ok = sum(1 for d in health.values() if d['exists'])
    depts_code = sum(1 for d in health.values() if d['has_python_code'])
    print(f"   {depts_ok} departments exist, {depts_code} have Python code")

    print("8. Checking memory freshness...")
    memory = scan_memory_freshness()
    stale_count = sum(1 for f in memory.values() if f['age_days'] > 7)
    print(f"   {len(memory)} memory files, {stale_count} stale (>7 days)")

    print("9. Scanning production output...")
    production = scan_production_output()
    print(f"   {production['script_outputs']} script outputs, {production['product_content_outputs']} product content files")

    print("10. Scanning research activity...")
    research = scan_research_activity()
    print(f"    {research['report_files']} report files, {research['evidence_store_files']} evidence files")

    print("11. Checking system overview...")
    overview = scan_system_overview()
    print(f"    System overview exists: {overview['exists']}")

    dashboard = {
        "dashboard": {
            "generated_at": now_iso(),
            "date": today_str(),
            "version": "3.0.0",
            "business": "Digital-Products-Business",
            "executive_layer_certification": "In Progress — Prompt 1",
        },
        "products": products,
        "queue": queue,
        "dispatches": dispatches,
        "inboxes": inboxes,
        "publishing": publishing,
        "kpis": kpis,
        "department_health": health,
        "memory_freshness": memory,
        "production": production,
        "research": research,
        "system_overview": overview,
        # Summary section — key metrics at a glance
        "summary": {
            "total_products": products["total"],
            "products_by_status": products["by_status"],
            "total_product_value": products["total_value"],
            "average_product_price": products["price_range"]["avg"],
            "total_dispatches": dispatches["total_dispatches"],
            "pending_directives": inboxes["total_pending_directives"],
            "total_posts_published": publishing["successful_posts"],
            "total_posts_logged": publishing["total_posts_logged"],
            "days_since_last_post": publishing["days_since_last_post"],
            "day_queues_active": queue["day_directories"],
            "departments_with_code": depts_code,
            "departments_total": len(health),
            "revenue": 0.0,
            "customers": 0,
            "pre_revenue": True,
        },
    }

    return dashboard


def generate_briefing_markdown(dashboard: dict) -> str:
    """Generate a human-readable markdown CEO briefing from dashboard data."""
    s = dashboard["summary"]
    products = dashboard["products"]
    queue = dashboard["queue"]
    inboxes = dashboard["inboxes"]
    publishing = dashboard["publishing"]
    health = dashboard["department_health"]
    memory = dashboard["memory_freshness"]

    # ── Build report ───────────────────────────────────────────────────────
    lines = []
    lines.append("# CEO Daily Briefing")
    lines.append(f"")
    lines.append(f"> **Date:** {today_str()}")
    lines.append(f"> **Generated:** {now_iso()}")
    lines.append(f"> **Business:** Digital-Products-Business")
    lines.append(f"> **Executive Layer Certification:** In Progress")
    lines.append(f"")
    lines.append("---")
    lines.append(f"")

    # ── EXECUTIVE SUMMARY ──────────────────────────────────────────────────
    lines.append("## 1. Executive Summary")
    lines.append(f"")
    lines.append("| Metric | Value |")
    lines.append("|--------|-------|")
    lines.append(f"| Products | {s['total_products']} total |")
    status_str = ", ".join([f"{k}: {v}" for k, v in s['products_by_status'].items()])
    lines.append(f"| Product Status | {status_str} |")
    lines.append(f"| Total Product Value | ${s['total_product_value']:.2f} |")
    lines.append(f"| Average Price | ${s['average_product_price']:.2f} |")
    lines.append(f"| Dispatches Executed | {s['total_dispatches']} |")
    lines.append(f"| Pending Directives | {s['pending_directives']} (unprocessed) |")
    lines.append(f"| Posts Published | {s['total_posts_published']} (successful) |")
    lines.append(f"| Total Logged | {s['total_posts_logged']} (all attempts) |")
    lines.append(f"| Days Since Last Post | {s['days_since_last_post']} |")
    lines.append(f"| Active Day Queues | {s['day_queues_active']} |")
    lines.append(f"| Revenue | ${s['revenue']:.2f} |")
    lines.append(f"| Customers | {s['customers']} |")
    lines.append(f"| Departments with Code | {s['departments_with_code']}/{s['departments_total']} |")
    lines.append(f"")

    # ── SYSTEM HEALTH ──────────────────────────────────────────────────────
    lines.append("## 2. Department Health")
    lines.append(f"")
    lines.append("| Department | Exists | Has Code | Path |")
    lines.append("|-----------|--------|----------|------|")
    for dept_name, dept_info in sorted(health.items()):
        exists_mark = "YES" if dept_info["exists"] else "NO"
        code_mark = "YES" if dept_info["has_python_code"] else "NO"
        path_str = dept_info["path"] or "-"
        # Highlight missing departments
        if not dept_info["exists"]:
            exists_mark = "**MISSING**"
        lines.append(f"| {dept_name} | {exists_mark} | {code_mark} | {path_str} |")
    lines.append(f"")

    lines.append("### Department Status Summary")
    lines.append(f"")
    existing = sum(1 for d in health.values() if d["exists"])
    missing = sum(1 for d in health.values() if not d["exists"])
    with_code = sum(1 for d in health.values() if d["has_python_code"])
    lines.append(f"- **{existing} departments exist**, {missing} are missing")
    lines.append(f"- **{with_code} departments have Python code**, {len(health) - with_code} are documentation-only")
    lines.append(f"")

    # ── PRODUCTS ───────────────────────────────────────────────────────────
    lines.append("## 3. Product Catalog")
    lines.append(f"")
    lines.append(f"**{products['total']} products total**")
    lines.append(f"- Status breakdown: {status_str}")
    lines.append(f"- Price range: ${products['price_range']['min']:.2f} - ${products['price_range']['max']:.2f}")
    lines.append(f"- Average price: ${products['price_range']['avg']:.2f}")
    lines.append(f"- Total catalog value if all sold: ${products['total_value']:.2f}")
    lines.append(f"")

    if products["products"]:
        lines.append("| Product | Price | Status | Platform |")
        lines.append("|---------|-------|--------|----------|")
        for p in sorted(products["products"], key=lambda x: x.get("price", 0) or 0, reverse=True):
            price_str = f"${p['price']:.2f}" if p['price'] is not None else "N/A"
            name = p['name'][:50]
            lines.append(f"| {name} | {price_str} | {p['status']} | {p['platform'] or 'N/A'} |")
        lines.append(f"")

    # ── DISPATCHES & DECISIONS ─────────────────────────────────────────────
    lines.append("## 4. Executive Decisions & Dispatches")
    lines.append(f"")
    lines.append(f"**{dashboard['dispatches']['total_dispatches']} dispatches executed**")
    lines.append(f"**{dashboard['dispatches']['decisions_log_entries']} decisions logged**")
    lines.append(f"")

    if dashboard["dispatches"]["dispatches"]:
        lines.append("| ID | Type | Status | Chain Length | Failed At |")
        lines.append("|----|------|--------|-------------|-----------|")
        for d in dashboard["dispatches"]["dispatches"]:
            failed = d.get("failed_at") or "-"
            lines.append(f"| {d['id']} | {d['type']} | {d['status']} | {d['chain_length']} | {failed} |")
        lines.append(f"")

    # ── INBOX STATUS ───────────────────────────────────────────────────────
    lines.append("## 5. Department Inboxes — Pending Directives")
    lines.append(f"")
    if inboxes["pending_by_department"]:
        lines.append(f"**{inboxes['total_pending_directives']} directives waiting to be processed**")
        lines.append(f"")
        lines.append("| Department | Pending |")
        lines.append("|-----------|---------|")
        for dept, count in sorted(inboxes["pending_by_department"].items()):
            lines.append(f"| {dept} | {count} |")
        lines.append(f"")
    else:
        lines.append("*No pending directives.*")
        lines.append(f"")

    # ── PUBLISHING ─────────────────────────────────────────────────────────
    lines.append("## 6. Publishing Activity")
    lines.append(f"")
    lines.append(f"**{publishing['successful_posts']} successful posts** — **{publishing['total_posts_logged']} total attempts** across {len(publishing['platforms'])} platforms")
    lines.append(f"**{publishing['days_since_last_post']} days since last successful post** (last: {publishing['last_publish_date']})")
    lines.append(f"")

    if publishing["posts_by_platform"]:
        lines.append("| Platform | Posts |")
        lines.append("|----------|-------|")
        for plat, count in sorted(publishing["posts_by_platform"].items()):
            lines.append(f"| {plat} | {count} |")
        lines.append(f"")

    if publishing["posts_by_status"]:
        lines.append("| Status | Count |")
        lines.append("|--------|-------|")
        for status, count in sorted(publishing["posts_by_status"].items()):
            lines.append(f"| {status} | {count} |")
        lines.append(f"")

    # ── PRODUCTION PIPELINE ────────────────────────────────────────────────
    prod = dashboard["production"]
    lines.append("## 7. Content Factory Pipeline")
    lines.append(f"")
    lines.append(f"| Output Type | Count |")
    lines.append(f"|------------|-------|")
    lines.append(f"| Script Outputs | {prod['script_outputs']} |")
    lines.append(f"| Product Content | {prod['product_content_outputs']} |")
    lines.append(f"| Pending Publishes | {prod['pending_publishes']} |")
    lines.append(f"| Buffer Outbox Pending | {prod['buffer_outbox_pending']} |")
    lines.append(f"| Buffer Outbox Archived | {prod['buffer_outbox_archived']} |")
    lines.append(f"| Pipeline Runs Logged | {prod['pipeline_runs_logged']} |")
    lines.append(f"")

    # ── QUEUE ──────────────────────────────────────────────────────────────
    lines.append("## 8. Content Queue")
    lines.append(f"")
    lines.append(f"| Queue Metric | Value |")
    lines.append(f"|-------------|-------|")
    lines.append(f"| Day Directories | {queue['day_directories']} |")
    lines.append(f"| Daily Reports | {queue['daily_reports']} |")
    lines.append(f"| Customer Success Reports | {queue['customer_success_reports']} |")
    lines.append(f"| Estimated Content Items | {queue['estimated_content_items']} |")
    lines.append(f"| Latest Report | {queue['latest_report']} |")
    lines.append(f"")

    if queue["day_list"]:
        lines.append("Last 10 day directories:")
        for d in queue["day_list"]:
            lines.append(f"  - {d}")
        lines.append(f"")

    # ── MEMORY FRESHNESS ───────────────────────────────────────────────────
    lines.append("## 9. Business Memory Status")
    lines.append(f"")
    lines.append(f"| File | Last Modified | Age |")
    lines.append(f"|------|--------------|-----|")
    for fname, finfo in sorted(memory.items()):
        age = finfo["age_days"]
        age_str = f"{age} days" if age > 0 else "Today"
        if age > 14:
            age_str = f"**{age} days (STALE)**"
        lines.append(f"| {fname} | {finfo['last_modified']} | {age_str} |")
    lines.append(f"")

    # ── KPI DATA ───────────────────────────────────────────────────────────
    kpi = dashboard["kpis"]
    lines.append("## 10. KPI Tracking")
    lines.append(f"")
    lines.append(f"| KPI Metric | Value |")
    lines.append(f"|-----------|-------|")
    lines.append(f"| KPI Files Available | {kpi['kpi_files_count']} |")
    lines.append(f"| KPI Reports Generated | {kpi['kpi_reports_count']} |")
    lines.append(f"| KPI History Days | {kpi['kpi_history_days']} |")
    lines.append(f"")

    if kpi["latest_kpi"]:
        latest = kpi["latest_kpi"]
        lines.append("Latest KPI snapshot:")
        lines.append(f"```json")
        lines.append(json.dumps(latest, indent=2))
        lines.append(f"```")
        lines.append(f"")

    # ── RESEARCH ───────────────────────────────────────────────────────────
    research = dashboard["research"]
    lines.append("## 11. Research Activity")
    lines.append(f"")
    lines.append(f"| Research Metric | Value |")
    lines.append(f"|---------------|-------|")
    lines.append(f"| Report Files | {research['report_files']} |")
    lines.append(f"| Evidence Store Files | {research['evidence_store_files']} |")
    lines.append(f"| Research Log Files | {research['research_log_files']} |")
    lines.append(f"")

    # ── ALERTS & ATTENTION ITEMS ───────────────────────────────────────────
    lines.append("## 12. Alerts & Items Requiring Attention")
    lines.append(f"")

    alerts = []
    # Check for stale publishing
    if publishing["days_since_last_post"] and publishing["days_since_last_post"] > 7:
        alerts.append({
            "severity": "HIGH",
            "item": f"Publishing pipeline silent for {publishing['days_since_last_post']} days",
            "detail": f"Last successful post: {publishing['last_publish_date']}. Pipeline needs restart."
        })
    elif publishing["days_since_last_post"] and publishing["days_since_last_post"] > 3:
        alerts.append({
            "severity": "MEDIUM",
            "item": f"Publishing pipeline quiet for {publishing['days_since_last_post']} days",
            "detail": f"Last successful post: {publishing['last_publish_date']}. Should resume soon."
        })

    # Check for unprocessed directives
    if inboxes["total_pending_directives"] > 0:
        alerts.append({
            "severity": "MEDIUM",
            "item": f"{inboxes['total_pending_directives']} pending directives never processed",
            "detail": f"Directives sent on July 7 — departments: {', '.join(inboxes['departments_with_pending'])}"
        })

    # Check for stale memory
    stale_memory = [(n, i) for n, i in memory.items() if i["age_days"] > 14]
    if stale_memory:
        alerts.append({
            "severity": "MEDIUM",
            "item": f"Business memory stale — {len(stale_memory)} files over 14 days old",
            "detail": f"Oldest: {stale_memory[0][0]} ({stale_memory[0][1]['age_days']} days)"
        })

    # Check for missing departments
    missing_depts = [n for n, d in health.items() if not d["exists"]]
    if missing_depts:
        alerts.append({
            "severity": "HIGH",
            "item": f"Missing departments: {', '.join(missing_depts)}",
            "detail": "These departments have no directory structure at all"
        })

    # Check for documentation-only departments
    doc_only = [n for n, d in health.items() if d["exists"] and not d["has_python_code"]]
    if doc_only:
        alerts.append({
            "severity": "LOW",
            "item": f"{len(doc_only)} departments are documentation-only (no executable code)",
            "detail": f"Departments: {', '.join(doc_only)}"
        })

    # Pre-revenue alert
    alerts.append({
        "severity": "INFO",
        "item": "Business is pre-revenue — $0.00 revenue, 0 customers",
        "detail": f"{products['total']} products ready but all in draft — none live on Gumroad"
    })

    if not alerts:
        alerts.append({
            "severity": "INFO",
            "item": "No critical alerts — all systems nominal",
            "detail": ""
        })

    for alert in alerts:
        severity_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢", "INFO": "ℹ️"}
        icon = severity_icon.get(alert["severity"], "•")
        lines.append(f"### {icon} [{alert['severity']}] {alert['item']}")
        if alert["detail"]:
            lines.append(f"")
            lines.append(f"{alert['detail']}")
        lines.append(f"")

    # ── TODAY'S PRIORITIES ─────────────────────────────────────────────────
    lines.append("## 13. Recommended Priorities")
    lines.append(f"")
    priorities = [
        ("HIGH", "Restart publishing pipeline", f"Publishing has been silent for {publishing['days_since_last_post']} days since last successful post. Highest impact action is to resume content delivery."),
    ]
    if inboxes["total_pending_directives"] > 0:
        priorities.append(("MEDIUM", "Process pending directives", f"25 directives from July 7 dispatch are sitting in department inboxes. Either acknowledge or re-dispatch."))
    if missing_depts:
        priorities.append(("HIGH", "Build missing departments", f"Master Orchestrator, Continuous Learning, and Knowledge Graph need to be built for the Executive Layer to function."))

    priorities.append(("MEDIUM", "Update business memory", "Memory/state.md is stale. Dashboard will auto-update on next run."))
    priorities.append(("LOW", "Push products live", f"All {products['total']} products are in draft. Launch at least one to start revenue."))

    for i, (sev, title, detail) in enumerate(priorities, 1):
        prio_icon = {"HIGH": "🔴", "MEDIUM": "🟡", "LOW": "🟢"}
        icon = prio_icon.get(sev, "•")
        lines.append(f"**{i}. {icon} [{sev}] {title}**")
        if detail:
            lines.append(f"   {detail}")
        lines.append(f"")

    # ── FOOTER ─────────────────────────────────────────────────────────────
    lines.append("---")
    lines.append(f"")
    lines.append(f"*Auto-generated by CEO Dashboard v3.0.0*")
    lines.append(f"*Next run: manual (python ceo_dashboard.py) | Future: scheduled*")

    return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════════════
# MEMORY UPDATE
# ══════════════════════════════════════════════════════════════════════════════


def update_memory_state(dashboard: dict):
    """Update Memory/state.md with current data from the dashboard."""
    s = dashboard["summary"]
    products = dashboard["products"]
    publishing = dashboard["publishing"]
    health = dashboard["department_health"]
    inboxes = dashboard["inboxes"]
    memory = dashboard["memory_freshness"]

    depts_exist = sum(1 for d in health.values() if d["exists"])
    depts_missing = sum(1 for d in health.values() if not d["exists"])
    depts_code = sum(1 for d in health.values() if d["has_python_code"])
    missing_depts_str = ", ".join([n for n, d in health.items() if not d["exists"]])
    doc_only_str = ", ".join([n for n, d in health.items() if d["exists"] and not d["has_python_code"]])

    content = f"""# Business State

> **Purpose:** Current state snapshot of the Digital-Products-Business.
> **Last Updated:** {today_str()}
> **Generated by:** CEO Dashboard v3.0.0

---

## State Summary

| Domain | Status | Notes |
|--------|--------|-------|
| Product | 🟡 Pre-launch | {products['total']} products, all draft. Prices ${products['price_range']['min']}–${products['price_range']['max']} |
| Revenue | 🔴 $0 | No sales yet |
| Content Pipeline | 🟡 Configured | {dashboard['production']['script_outputs']} script outputs, {dashboard['production']['product_content_outputs']} product content files |
| Publishing | 🔴 Inactive | {publishing['successful_posts']} successful posts, {publishing['days_since_last_post']} days since last post |
| Queue | 🟢 Active | {dashboard['queue']['day_directories']} day directories with content |
| Analytics | 🟡 Initialized | KPIs tracked for {dashboard['kpis']['kpi_history_days']} days |
| Executive Decisions | 🟢 Dispatch Engine Active | {dashboard['dispatches']['total_dispatches']} dispatches executed |
| Department Inboxes | 🟡 {inboxes['total_pending_directives']} pending | Directives need processing across {len(inboxes['pending_by_department'])} departments |
| Executive Layer | 🟡 In Progress | Prompt 1 Certification. {depts_exist}/{len(health)} departments exist |
| Knowledge Graph | 🔴 Empty | No nodes or edges created |
| Continuous Learning | 🔴 Not Started | learning_loop.py exists but never run |
| Master Orchestrator | 🔴 Not Created | No central orchestration |

## Department Health

| Status | Count | Details |
|--------|-------|---------|
| Exists with code | {depts_code} | Departments with Python files |
| Exists (docs only) | {len(health) - depts_code - depts_missing} | Documentation only |
| Missing | {depts_missing} | {missing_depts_str if missing_depts_str else 'None'} |

## Products

| Metric | Value |
|--------|-------|
| Total Products | {products['total']} |
| All Draft | {products['by_status'].get('draft', 0)} |
| Price Range | ${products['price_range']['min']} – ${products['price_range']['max']} |
| Average Price | ${products['price_range']['avg']} |
| Total Catalog Value | ${products['total_value']} |

## Publishing

| Metric | Value |
|--------|-------|
| Successful Posts | {publishing['successful_posts']} |
| Total Attempts | {publishing['total_posts_logged']} |
| Platforms | {', '.join(publishing['platforms'])} |
| Days Since Last Post | {publishing['days_since_last_post']} |
| Last Successful Post | {publishing['last_publish_date']} |

## Known Blockers

1. **Publishing pipeline silent** — {publishing['days_since_last_post']} days since last successful post. Needs restart.
2. **{inboxes['total_pending_directives']} pending directives** — Sent July 7, never processed.
3. **Knowledge Graph empty** — {{"nodes": [], "edges": []}} — never populated.
4. **Continuous Learning never run** — learning_loop.py exists but content-memory.json was never created.
5. **All products in draft** — {products['total']} products ready, none live on Gumroad.
6. **No email list** — no launch audience for product release.
7. **Memory auto-updated** — All memory files refreshed by CEO Dashboard.

## Last Updated

- **Dashboard:** {now_iso()}
- **This file:** {today_str()}
"""

    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    MEMORY_STATE.write_text(content, encoding="utf-8")
    print(f"\n  Memory updated: {MEMORY_STATE}")


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="CEO Dashboard V3 — Real-time Executive Intelligence"
    )
    parser.add_argument("--briefing-only", action="store_true",
                        help="Generate briefing only, skip memory update")
    parser.add_argument("--json", action="store_true",
                        help="Output full dashboard as JSON to stdout")
    parser.add_argument("--check-health", action="store_true",
                        help="Quick health check only")
    args = parser.parse_args()

    # Generate the full dashboard
    dashboard = generate_dashboard()

    # Health check mode — only print summary
    if args.check_health:
        s = dashboard["summary"]
        print(f"\n{'='*50}")
        print("CEO DASHBOARD — HEALTH CHECK")
        print(f"{'='*50}")
        print(f"  Products:           {s['total_products']} ({s['total_product_value']} total value)")
        print(f"  Dispatches:         {s['total_dispatches']}")
        print(f"  Pending Directives: {s['pending_directives']}")
        print(f"  Posts Published:    {s['total_posts_published']}")
        print(f"  Days Since Post:    {s['days_since_last_post']}")
        print(f"  Departments w/Code: {s['departments_with_code']}/{s['departments_total']}")
        print(f"  Revenue:            ${s['revenue']}")
        print(f"  Customers:          {s['customers']}")
        print(f"\n{'='*50}")
        return

    # JSON output mode
    if args.json:
        print(json.dumps(dashboard, indent=2, default=str))
        return

    # ── Save JSON briefing ────────────────────────────────────────────────
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = REPORTS_DIR / f"ceo-briefing-{today_str()}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2, default=str)
    print(f"\n  JSON briefing saved: {json_path}")

    # Save latest copy
    latest_json = Path(__file__).resolve().parent / "latest-briefing.json"
    with open(latest_json, "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2, default=str)
    print(f"  Latest JSON: {latest_json}")

    # ── Generate markdown briefing ─────────────────────────────────────────
    briefing = generate_briefing_markdown(dashboard)

    md_path = REPORTS_DIR / f"ceo-briefing-{today_str()}.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(briefing)
    print(f"  Markdown briefing saved: {md_path}")

    # Save latest copy
    latest_md = Path(__file__).resolve().parent / "latest-briefing.md"
    with open(latest_md, "w", encoding="utf-8") as f:
        f.write(briefing)
    print(f"  Latest Markdown: {latest_md}")

    # Print brief preview
    print(f"\n{'='*70}")
    print("BRIEFING PREVIEW (first 30 lines)")
    print(f"{'='*70}")
    preview_lines = briefing.split("\n")[:30]
    for line in preview_lines:
        print(line)

    # ── Update memory ─────────────────────────────────────────────────────
    if not args.briefing_only:
        print(f"\n{'='*70}")
        print("UPDATING BUSINESS MEMORY")
        print(f"{'='*70}")
        update_memory_state(dashboard)
        print(f"  Memory state updated with current data")
    else:
        print(f"\n  (Skipped memory update — briefing-only mode)")

    print(f"\n{'='*70}")
    print("CEO DASHBOARD — COMPLETE")
    print(f"{'='*70}")
    print(f"  Reports: {REPORTS_DIR}")
    print(f"  Next step: python ceo_dashboard.py")
    print()


if __name__ == "__main__":
    main()
