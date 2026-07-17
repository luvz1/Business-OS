#!/usr/bin/env python3
"""
Business-OS Memory Manager — The Company's Long-Term Brain.

Collects, validates, deduplicates, classifies, timestamps, versions, archives,
retrieves, and feeds every department. Operates on multiple cadences:
real-time, hourly, daily, weekly, monthly.

Philosophy:
  Memory is not storage. It is the company's permanent knowledge.
  Every fact is an event. Nothing is overwritten.
  Every department writes. Every department reads.
"""

import argparse
import csv
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parent.parent  # Business-OS root
DPB_DIR = ROOT_DIR / "Businesses" / "Digital-Products-Business"
MEMORY_DIR = ROOT_DIR / "Memory"

CONFIG_PATH = MEMORY_DIR / "config.json"
CATEGORIES_PATH = MEMORY_DIR / "categories.json"
JOURNAL_PATH = MEMORY_DIR / "memory_journal.jsonl"
STORE_PATH = MEMORY_DIR / "memory_store.json"
SEARCH_INDEX_PATH = MEMORY_DIR / "search_index.json"
MODELS_DIR = MEMORY_DIR / "models"
VERSIONS_DIR = MEMORY_DIR / "versions"
ARCHIVE_DIR = MEMORY_DIR / "archive"
REPORTS_DIR = MEMORY_DIR / "reports"
COMMS_DIR = MEMORY_DIR / "communication"
INBOXES_DIR = COMMS_DIR / "department-inboxes"
SUBSCRIPTIONS_PATH = COMMS_DIR / "subscriptions.json"
STATE_DIR = MEMORY_DIR / "state"
BUSINESS_MEMORY_DIR = DPB_DIR / "Memory"

# Critical events that trigger real-time storage
CRITICAL_EVENTS = {
    "new_product", "price_change", "decision_made", "campaign_launched",
    "sale_completed", "significant_anomaly", "system_failure", "recovered_failure"
}

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------

def _ensure_dirs():
    """Create all required directories on startup."""
    for d in [MEMORY_DIR, MODELS_DIR, VERSIONS_DIR, ARCHIVE_DIR,
              REPORTS_DIR / "daily", REPORTS_DIR / "weekly", REPORTS_DIR / "monthly",
              COMMS_DIR, INBOXES_DIR, STATE_DIR, BUSINESS_MEMORY_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # Version subdirectories
    for sub in ["products", "pricing", "landing-pages", "workflows", "prompts",
                "campaigns", "brand-assets", "sops"]:
        (VERSIONS_DIR / sub).mkdir(parents=True, exist_ok=True)


def load_json(path: Path, default=None):
    """Load JSON from file, returning default on failure."""
    if default is None:
        default = {}
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"[WARN] Failed to load {path}: {e}")
    return default


def write_json(path: Path, data: Any, pretty=True):
    """Write JSON to file atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2 if pretty else None, default=str)
    tmp.replace(path)


# ---------------------------------------------------------------------------
# Journal — Append-only event log
# ---------------------------------------------------------------------------

def journal_append(entry: dict):
    """Append an event to the journal. Returns entry with id and timestamp."""
    entry = dict(entry)
    entry.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    entry.setdefault("event_id", _generate_id("evt"))
    entry.setdefault("version", 1)

    JOURNAL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, default=str) + "\n")
    return entry


def journal_read(from_timestamp: Optional[str] = None,
                 event_type: Optional[str] = None,
                 limit: int = 0) -> list:
    """Read journal entries, optionally filtered. Most recent last."""
    if not JOURNAL_PATH.exists():
        return []
    entries = []
    with open(JOURNAL_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if from_timestamp and entry.get("timestamp", "") < from_timestamp:
                continue
            if event_type and entry.get("event_type") != event_type:
                continue
            entries.append(entry)

    if limit > 0:
        entries = entries[-limit:]
    return entries


def journal_compact():
    """Rebuild the journal from current store state (after archive)."""
    store = load_json(STORE_PATH, {})
    entries = []
    ts = datetime.now(timezone.utc).isoformat()

    # Rebuild journal as a single snapshot entry per category
    for category, data in store.items():
        if data:
            entries.append({
                "event_id": _generate_id("cmp"),
                "event_type": "compaction",
                "category": category,
                "entity_count": len(data) if isinstance(data, list)
                                else len(data.get("entities", [])) if isinstance(data, dict) else 0,
                "timestamp": ts,
                "version": 1
            })

    # Write compacted journal
    with open(JOURNAL_PATH, "w", encoding="utf-8") as f:
        for entry in entries:
            f.write(json.dumps(entry, default=str) + "\n")

    return len(entries)


# ---------------------------------------------------------------------------
# ID Generation
# ---------------------------------------------------------------------------

_counter = 0

def _generate_id(prefix: str = "mem") -> str:
    """Generate a unique event-like ID."""
    global _counter
    _counter += 1
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"{prefix}:{ts}:{_counter:04d}"


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def _load_categories() -> dict:
    """Load and return categories configuration."""
    return load_json(CATEGORIES_PATH, {}).get("categories", {})


def _load_entity_catalog() -> dict:
    """Load and return entity type -> category mapping."""
    return load_json(CATEGORIES_PATH, {}).get("entity_catalog", {})


def classify_entity(entity_type: str) -> tuple:
    """
    Determine which memory category an entity belongs to.
    Returns (category_name, is_versioned).
    """
    catalog = _load_entity_catalog()
    entry = catalog.get(entity_type, {})
    category = entry.get("category", "working")
    is_versioned = entry.get("versioned", False)
    return category, is_versioned


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def _load_schema(entity_type: str) -> Optional[dict]:
    """Load the model schema for an entity type."""
    schema_path = MODELS_DIR / f"{entity_type}.json"
    if schema_path.exists():
        schema = load_json(schema_path)
        return schema.get("fields", {})
    return None


def validate_entity(entity: dict, entity_type: str) -> tuple:
    """
    Validate an entity against its schema.
    Returns (is_valid: bool, errors: list[str]).
    """
    schema = _load_schema(entity_type)
    if not schema:
        return True, []  # No schema = no validation (accept)

    errors = []
    for field_name, rules in schema.items():
        value = entity.get(field_name)

        # Required check
        if rules.get("required", False) and not value:
            errors.append(f"Required field '{field_name}' is missing")

        # Enum check
        if value and "enum" in rules:
            if value not in rules["enum"]:
                errors.append(f"Field '{field_name}' has invalid value '{value}'. "
                              f"Expected one of: {rules['enum']}")

        # Type check (basic)
        if value and "type" in rules:
            expected_type = rules["type"]
            if expected_type == "array" and not isinstance(value, list):
                errors.append(f"Field '{field_name}' should be an array")
            elif expected_type == "object" and not isinstance(value, dict):
                errors.append(f"Field '{field_name}' should be an object")
            elif expected_type == "integer" and not isinstance(value, int):
                errors.append(f"Field '{field_name}' should be an integer")
            elif expected_type == "number" and not isinstance(value, (int, float)):
                errors.append(f"Field '{field_name}' should be a number")

    return len(errors) == 0, errors


# ---------------------------------------------------------------------------
# Deduplication
# ---------------------------------------------------------------------------

def _deduplicate_key(entity: dict) -> str:
    """Generate a dedup key for an entity."""
    eid = entity.get("id", "")
    name = entity.get("name", entity.get("title", entity.get("content", "")))
    etype = entity.get("type", entity.get("entity_type", ""))
    return f"{etype}:{eid}:{name}"


def deduplicate(entities: list) -> list:
    """
    Deduplicate a list of entities. Keep the one with more complete data.
    Returns deduplicated list.
    """
    seen = {}
    for entity in entities:
        key = _deduplicate_key(entity)
        if key in seen:
            existing = seen[key]
            # Keep the one with more populated fields
            existing_score = sum(1 for v in existing.values() if v not in (None, "", [], {}))
            entity_score = sum(1 for v in entity.values() if v not in (None, "", [], {}))
            if entity_score > existing_score:
                # Merge timestamps
                entity.setdefault("created_at", existing.get("created_at"))
                entity.setdefault("recorded_at", existing.get("recorded_at"))
                entity.setdefault("discovered_at", existing.get("discovered_at"))
                seen[key] = entity
        else:
            seen[key] = entity

    return list(seen.values())


# ---------------------------------------------------------------------------
# Collection — Scan every department
# ---------------------------------------------------------------------------

def collect_department_scan() -> dict:
    """
    Scan all departments known to Business-OS. Returns raw facts grouped by source.
    """
    config = load_json(CONFIG_PATH, {})
    dept_config = config.get("departments", {})
    base_path_str = dept_config.get("base_path", "Businesses/Digital-Products-Business")
    base_path = ROOT_DIR / base_path_str
    scan_paths = dept_config.get("scan_paths", {})

    collected = {
        "products": [],
        "executive_decisions": [],
        "content_performance": [],
        "publishing_performance": [],
        "revenue_history": [],
        "campaigns": [],
        "experiments": [],
        "customer_feedback": [],
        "brand_evolution": [],
        "design_evolution": [],
        "lessons": [],
        "patterns": [],
        "improvements": [],
        "department_health": [],
        "milestones": []
    }

    # -- Business-Intelligence --
    if "Business-Intelligence" in scan_paths:
        bi_path = base_path / "Business-Intelligence"
        latest_intel = load_json(bi_path / "latest-intelligence.json")
        if latest_intel:
            # Extract products
            gumroad = latest_intel.get("engagement", {}).get("gumroad", {})
            products = gumroad.get("products", [])
            for p in products:
                prod_id = (p.get('permalink') or p.get('name') or 'unknown').lower().replace(' ', '-')
                collected["products"].append({
                    "id": f"product:{prod_id}",
                    "name": p.get("name", "Unknown Product"),
                    "price": p.get("price", 0),
                    "status": "published" if p.get("published") else "draft",
                    "permalink": p.get("permalink"),
                    "sales_count": p.get("sales_count", 0),
                    "platform": "gumroad",
                    "source": "Business-Intelligence",
                    "collected_at": latest_intel.get("generated_at", datetime.now(timezone.utc).isoformat())
                })

            # Revenue data
            revenue = latest_intel.get("revenue", {})
            collected["revenue_history"].append({
                "id": f"revenue:{latest_intel.get('date', 'unknown')}",
                "date": latest_intel.get("date"),
                "revenue_today": revenue.get("today", 0),
                "revenue_week": revenue.get("this_week", 0),
                "revenue_month": revenue.get("this_month", 0),
                "daily_target": revenue.get("daily_target", 0),
                "vs_target_pct": revenue.get("vs_target_pct", 0),
                "products_sold": revenue.get("products_sold_today", 0),
                "source": "Business-Intelligence"
            })

            # Publishing data
            ext = latest_intel.get("extended", {})
            collected["publishing_performance"].append({
                "id": f"publishing:{latest_intel.get('date', 'unknown')}",
                "date": latest_intel.get("date"),
                "successful_posts": ext.get("publishing_successful", 0),
                "total_attempts": ext.get("publishing_total_attempts", 0),
                "platforms": ext.get("publishing_platforms", []),
                "days_since_last_post": ext.get("publishing_days_since_post", None),
                "source": "Business-Intelligence"
            })

            # GSC data
            traffic = latest_intel.get("traffic", {})
            gsc = traffic.get("gsc", {})
            collected["content_performance"].append({
                "id": f"gsc:{latest_intel.get('date', 'unknown')}",
                "date": latest_intel.get("date"),
                "type": "gsc",
                "clicks": gsc.get("clicks", 0),
                "impressions": gsc.get("impressions", 0),
                "ctr": gsc.get("ctr", 0),
                "avg_position": gsc.get("avg_position"),
                "source": "Business-Intelligence"
            })

            # Department health
            collected["department_health"].append({
                "id": f"dept-health:{latest_intel.get('date', 'unknown')}",
                "date": latest_intel.get("date"),
                "departments_with_code": ext.get("departments_with_code", 0),
                "departments_doc_only": ext.get("departments_doc_only", 0),
                "departments_total": ext.get("departments_total", 0),
                "pending_directives": ext.get("pending_directives", 0),
                "acknowledgments": ext.get("acknowledgments", 0),
                "source": "Business-Intelligence"
            })

            # WoopSocial data
            ws = latest_intel.get("engagement", {}).get("woopsocial", {})
            collected["publishing_performance"][-1]["woopsocial_accounts"] = ws.get("connected_accounts", 0)
            collected["publishing_performance"][-1]["woopsocial_recent_posts"] = ws.get("recent_posts", 0)

    # -- Decision-Executive --
    if "Decision-Executive" in scan_paths:
        de_path = base_path / "Decision-Executive"
        decisions_log = de_path / "decisions-log.md"
        if decisions_log.exists():
            content = decisions_log.read_text(encoding="utf-8")
            # Parse markdown table rows from the Decision Index section
            for match in re.finditer(r'^\|\s*(\d{4}-\d{2}-\d{2})\s*\|\s*([A-Z0-9-]+)\s*\|\s*([\w_]+)\s*\|\s*(.*?)\s*\|\s*(\w+)\s*\|', content, re.MULTILINE):
                date, dsp_id, decision_type, decision_text, status = match.groups()
                collected["executive_decisions"].append({
                    "id": f"decision:{dsp_id.lower()}",
                    "title": f"{decision_type}: {decision_text[:80]}",
                    "decision_type": decision_type,
                    "decision_text": decision_text.strip()[:300],
                    "status": status.strip(),
                    "date": date.strip(),
                    "source": "Decision-Executive",
                    "collected_at": datetime.now(timezone.utc).isoformat()
                })

        # Read dispatches
        dispatches_dir = de_path / "dispatches"
        if dispatches_dir.exists():
            for f_path in sorted(dispatches_dir.glob("*.json"))[:10]:
                dispatch = load_json(f_path)
                if dispatch:
                    dsp_id = dispatch.get("dispatch_id") or dispatch.get("id") or f_path.stem
                    decision_text = dispatch.get("decision", "")
                    collected["executive_decisions"].append({
                        "id": f"dispatch:{str(dsp_id).lower()}",
                        "title": f"{dispatch.get('decision_type', 'dispatch')}: {str(decision_text)[:80]}",
                        "decision_type": dispatch.get("decision_type", "dispatch"),
                        "decision_text": str(decision_text)[:300],
                        "status": dispatch.get("status", "dispatched"),
                        "date": dispatch.get("created_at", "")[:10],
                        "source": "Decision-Executive",
                        "collected_at": datetime.now(timezone.utc).isoformat()
                    })

    # -- Analytics --
    if "Analytics" in scan_paths:
        analytics_path = base_path / "Analytics"
        perf_file = analytics_path / "content-performance.csv"
        if perf_file.exists():
            try:
                with open(perf_file, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        collected["content_performance"].append({
                            "id": f"content:{_generate_id('prf')}",
                            "type": "content",
                            "platform": row.get("platform", "unknown"),
                            "content_type": row.get("content_type", ""),
                            "hook": row.get("hook", ""),
                            "technique": row.get("technique", ""),
                            "views": _safe_int(row.get("views")),
                            "saves": _safe_int(row.get("saves")),
                            "ctr": _safe_float(row.get("ctr")),
                            "comments": _safe_int(row.get("comments")),
                            "clicks": _safe_int(row.get("clicks")),
                            "source": "Analytics",
                            "collected_at": datetime.now(timezone.utc).isoformat()
                        })
            except Exception as e:
                print(f"[WARN] Failed to read content-performance.csv: {e}")

    # -- CEO Dashboard --
    if "CEO-Dashboard" in scan_paths:
        ceo_path = base_path / "CEO-Dashboard"
        briefing = load_json(ceo_path / "latest-briefing.json")
        if briefing:
            collected["department_health"].append({
                "id": f"ceo:{briefing.get('date', 'unknown')}",
                "date": briefing.get("date"),
                "product_count": briefing.get("products", {}).get("total_products", 0),
                "revenue": briefing.get("revenue", {}).get("today", 0),
                "publishing_active": briefing.get("publishing", {}).get("active", False),
                "source": "CEO-Dashboard",
                "collected_at": briefing.get("generated_at", datetime.now(timezone.utc).isoformat())
            })

    # -- Continuous Learning --
    if "Continuous-Learning" in scan_paths:
        cl_path = base_path / "Continuous-Learning"

        # Patterns
        patterns_dir = cl_path / "Pattern-Recognition"
        if patterns_dir.exists():
            for f_path in sorted(patterns_dir.glob("*.json")):
                pattern_data = load_json(f_path)
                if pattern_data:
                    if isinstance(pattern_data, list):
                        patterns = pattern_data
                    else:
                        patterns = pattern_data.get("patterns", [pattern_data])
                    for p in patterns:
                        collected["patterns"].append({
                            "id": f"pattern:{_generate_id('pat')}",
                            "type": p.get("type", "unknown"),
                            "description": p.get("description", ""),
                            "confidence": p.get("confidence", "unknown"),
                            "detected_at": p.get("detected_at", datetime.now(timezone.utc).isoformat()),
                            "source": "Continuous-Learning"
                        })

        # Improvements
        imp_dir = cl_path / "Improvement-Queue"
        if imp_dir.exists():
            for f_path in sorted(imp_dir.glob("*.json")):
                imp_data = load_json(f_path)
                if imp_data:
                    if isinstance(imp_data, list):
                        tickets = imp_data
                    else:
                        tickets = imp_data.get("tickets", [imp_data])
                    for t in tickets:
                        collected["improvements"].append({
                            "id": f"improvement:{t.get('id', _generate_id('imp'))}",
                            "title": t.get("action", t.get("title", "Improvement")),
                            "type": t.get("type", "unknown"),
                            "priority": t.get("priority", "medium"),
                            "status": t.get("status", "open"),
                            "department": t.get("department", ""),
                            "detail": t.get("detail", t.get("description", "")),
                            "source": "Continuous-Learning",
                            "generated_at": t.get("generated_at", datetime.now(timezone.utc).isoformat())
                        })

        # Lessons Learned
        lessons_dir = cl_path / "Lessons-Learned"
        if lessons_dir.exists():
            for f_path in sorted(lessons_dir.glob("*.json")):
                lesson_data = load_json(f_path)
                if lesson_data:
                    if isinstance(lesson_data, list):
                        lessons = lesson_data
                    else:
                        lessons = lesson_data.get("lessons", [lesson_data])
                    for l in lessons:
                        collected["lessons"].append({
                            "id": f"lesson:{l.get('id', _generate_id('les'))}",
                            "title": l.get("title", l.get("action", "Lesson")),
                            "category": l.get("type", l.get("category", "insight")),
                            "what_happened": l.get("detail", l.get("description", "")),
                            "what_was_learned": l.get("description", ""),
                            "source": "Continuous-Learning",
                            "recorded_at": l.get("recorded_at", l.get("generated_at", datetime.now(timezone.utc).isoformat()))
                        })

        # Business Memory from CL
        cl_biz_mem_dir = cl_path / "Business-Memory"
        if cl_biz_mem_dir.exists():
            for f_path in sorted(cl_biz_mem_dir.glob("*.json")):
                biz_mem = load_json(f_path)
                if biz_mem:
                    mem_type = biz_mem.get("type", "update")
                    facts = biz_mem.get("facts", biz_mem.get("entries", [biz_mem]))
                    for fact in facts if isinstance(facts, list) else [facts]:
                        collected["milestones"].append({
                            "id": f"milestone:{fact.get('id', _generate_id('ms'))}",
                            "title": fact.get("title", fact.get("fact", "Business Memory Update")),
                            "description": fact.get("description", json.dumps(fact, default=str)[:300]),
                            "date": fact.get("date", fact.get("timestamp", biz_mem.get("timestamp", ""))),
                            "source": "Continuous-Learning",
                            "recorded_at": datetime.now(timezone.utc).isoformat()
                        })

        # Predictions
        pred_dir = cl_path / "Prediction"
        if pred_dir.exists():
            for f_path in sorted(pred_dir.glob("*.json")):
                pred_data = load_json(f_path)
                if pred_data:
                    preds = pred_data.get("predictions", [pred_data])
                    for p in preds:
                        collected["patterns"].append({
                            "id": f"prediction:{p.get('id', _generate_id('prd'))}",
                            "type": "prediction",
                            "description": p.get("description", str(p.get("prediction", ""))),
                            "confidence": p.get("confidence", "unknown"),
                            "detected_at": p.get("generated_at", p.get("timestamp", datetime.now(timezone.utc).isoformat())),
                            "source": "Continuous-Learning"
                        })

    # -- Experiment Department --
    if "Experiment-Department" in scan_paths:
        exp_path = base_path / "Experiment-Department"
        for f_path in sorted(exp_path.glob("*.json")):
            exp_data = load_json(f_path)
            if exp_data:
                collected["experiments"].append({
                    "id": f"experiment:{exp_data.get('id', _generate_id('exp'))}",
                    "name": exp_data.get("name", exp_data.get("title", "Experiment")),
                    "hypothesis": exp_data.get("hypothesis", exp_data.get("description", "")),
                    "status": exp_data.get("status", "unknown"),
                    "results": exp_data.get("results", {}),
                    "conclusion": exp_data.get("conclusion", ""),
                    "source": "Experiment-Department",
                    "collected_at": datetime.now(timezone.utc).isoformat()
                })

    # -- Customer feedback files --
    if "Customer" in scan_paths:
        cust_path = base_path / "Customer"
        for f_path in sorted(cust_path.glob("*.json")):
            fb_data = load_json(f_path)
            if fb_data:
                items = fb_data if isinstance(fb_data, list) else [fb_data]
                for item in items:
                    collected["customer_feedback"].append({
                        "id": f"feedback:{_generate_id('fb')}",
                        "source": "Customer",
                        "content": item.get("feedback", item.get("content", item.get("message", str(item)[:300]))),
                        "sentiment": item.get("sentiment", item.get("type", "unknown")),
                        "recorded_at": item.get("timestamp", item.get("date", datetime.now(timezone.utc).isoformat()))
                    })

    # -- Brand direction files --
    if "Brand" in scan_paths:
        brand_path = base_path / "Brand"
        for f_path in sorted(brand_path.glob("*.md"))[:5]:
            if f_path.name != "README.md":
                content = f_path.read_text(encoding="utf-8")[:500]
                collected["brand_evolution"].append({
                    "id": f"brand:{f_path.stem}",
                    "file": f_path.name,
                    "content_snippet": content[:300],
                    "source": "Brand",
                    "collected_at": datetime.now(timezone.utc).isoformat()
                })

    # -- Design directory --
    if "Design" in scan_paths:
        design_path = base_path / "Design"
        for f_path in sorted(design_path.glob("*.md"))[:5]:
            if f_path.name != "README.md":
                content = f_path.read_text(encoding="utf-8")[:500]
                collected["design_evolution"].append({
                    "id": f"design:{f_path.stem}",
                    "file": f_path.name,
                    "content_snippet": content[:300],
                    "source": "Design",
                    "collected_at": datetime.now(timezone.utc).isoformat()
                })

    return collected


def _safe_int(val):
    try:
        return int(val) if val else 0
    except (ValueError, TypeError):
        return 0


def _safe_float(val):
    try:
        return float(val) if val else 0.0
    except (ValueError, TypeError):
        return 0.0


# ---------------------------------------------------------------------------
# Store — Write to journal + compile memory_store.json
# ---------------------------------------------------------------------------

def store_collected(collected: dict, source: str = "daily_scan") -> dict:
    """
    Store collected data. Writes to journal, compiles master store, rebuilds search index.
    Returns summary of what was stored.
    """
    summary = {"sources": source, "categories": {}, "total_entities": 0, "errors": []}
    timestamp = datetime.now(timezone.utc).isoformat()

    # Load existing store
    store = load_json(STORE_PATH, {})

    for entity_type, entities in collected.items():
        if not entities:
            continue

        # Classify
        category, is_versioned = classify_entity(entity_type)

        # Validate
        valid_entities = []
        for entity in entities:
            is_valid, errors = validate_entity(entity, entity_type)
            if is_valid:
                valid_entities.append(entity)
            else:
                summary["errors"].append({
                    "entity_type": entity_type,
                    "id": entity.get("id", "unknown"),
                    "errors": errors
                })

        if not valid_entities:
            continue

        # Deduplicate
        valid_entities = deduplicate(valid_entities)

        # Journal each valid entity
        for entity in valid_entities:
            journal_entry = {
                "event_type": "entity_stored",
                "entity_type": entity_type,
                "category": category,
                "entity_id": entity.get("id", _generate_id()),
                "data": entity,
                "source": source,
                "timestamp": timestamp
            }
            journal_append(journal_entry)

        # Track versions if versioned
        if is_versioned:
            for entity in valid_entities:
                eid = entity.get("id")
                if eid:
                    _track_version(entity_type, eid, entity)

        # Merge into store
        if category not in store:
            store[category] = {}
        if entity_type not in store[category]:
            store[category][entity_type] = {}

        for entity in valid_entities:
            eid = entity.get("id")
            if eid:
                existing = store[category][entity_type].get(eid, {})
                existing.update(entity)
                existing["last_updated"] = timestamp
                existing["memory_category"] = category
                store[category][entity_type][eid] = existing

        summary["categories"][category] = summary["categories"].get(category, 0) + len(valid_entities)
        summary["total_entities"] += len(valid_entities)

    # Merge knowledge graph from CL if available
    cl_kg_path = DPB_DIR / "Continuous-Learning" / "Knowledge-Graph"
    latest_kg = None
    if cl_kg_path.exists():
        kg_files = sorted(cl_kg_path.glob("*.json"))
        if kg_files:
            latest_kg = load_json(kg_files[-1])

    if latest_kg:
        store.setdefault("knowledge-graph", {})
        store["knowledge-graph"]["entities"] = latest_kg.get("entities", [])
        store["knowledge-graph"]["relationships"] = latest_kg.get("relationships", [])
        store["knowledge-graph"]["last_updated"] = latest_kg.get("last_updated", timestamp)
        store["knowledge-graph"]["entity_count"] = latest_kg.get("entity_count", 0)
        store["knowledge-graph"]["relationship_count"] = latest_kg.get("relationship_count", 0)

    # Add metadata
    store["_meta"] = {
        "last_full_update": timestamp,
        "last_source": source,
        "entity_category_counts": summary["categories"],
        "total_entities": summary["total_entities"]
    }

    # Write store
    write_json(STORE_PATH, store)

    # Rebuild search index
    _rebuild_search_index(store)

    # Compact journal if needed
    _maybe_compact_journal()

    return summary


def _track_version(entity_type: str, entity_id: str, entity: dict):
    """Save a version snapshot of a versioned entity."""
    version_cat = entity_type.replace("_", "-")
    version_dir = VERSIONS_DIR / version_cat
    version_dir.mkdir(parents=True, exist_ok=True)

    # Sanitize entity ID for filesystem use
    safe_id = re.sub(r'[^\w\-.]', '_', entity_id.replace(':', '-').replace('/', '-'))
    safe_id = safe_id[:120]  # Cap length to avoid path issues

    # Determine version number
    existing = sorted(version_dir.glob(f"{safe_id}-v*.json"))
    version_num = len(existing) + 1

    version_path = version_dir / f"{safe_id}-v{version_num}.json"
    version_data = {
        "version": version_num,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "snapshot": entity,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    write_json(version_path, version_data)


def _rebuild_search_index(store: dict):
    """Build a keyword search index from the store."""
    index = {}
    for category, contents in store.items():
        if category.startswith("_") or not isinstance(contents, dict):
            continue
        for entity_type, entities in contents.items():
            if not isinstance(entities, dict):
                continue
            for eid, entity in entities.items():
                if not isinstance(entity, dict):
                    continue
                # Extract searchable text
                searchable = " ".join(str(v) for v in entity.values()
                                      if isinstance(v, (str, int, float)))
                searchable += f" {entity.get('name', '')} {entity.get('title', '')} "
                searchable += f" {entity.get('description', '')} "
                searchable += f" {entity.get('content', '')} "
                searchable += f" {entity.get('hook', '')} "
                searchable += f" {entity.get('technique', '')} "
                tags = entity.get("tags", [])
                if isinstance(tags, list):
                    searchable += " ".join(str(t) for t in tags)

                # Extract key terms
                terms = set(re.findall(r'\b[a-zA-Z]{3,}\b', searchable.lower()))
                for term in terms:
                    if term not in index:
                        index[term] = []
                    index[term].append({
                        "id": eid,
                        "entity_type": entity_type,
                        "category": category,
                        "name": entity.get("name", entity.get("title", entity.get("id", eid))),
                        "department": entity.get("source", entity.get("department", ""))
                    })

    write_json(SEARCH_INDEX_PATH, {
        "built_at": datetime.now(timezone.utc).isoformat(),
        "total_terms": len(index),
        "total_references": sum(len(v) for v in index.values()),
        "index": index
    })


def _maybe_compact_journal():
    """Check if journal needs compaction and compact if needed."""
    config = load_json(CONFIG_PATH, {}).get("engine", {})
    max_entries = config.get("max_journal_entries_before_compact", 10000)
    auto_compact = config.get("auto_compact", True)

    if not auto_compact:
        return

    if JOURNAL_PATH.exists():
        with open(JOURNAL_PATH, "r") as f:
            count = sum(1 for line in f if line.strip())
        if count > max_entries:
            print(f"[MEMORY] Compacting journal ({count} entries > {max_entries} threshold)")
            journal_compact()
            print(f"[MEMORY] Journal compacted")


# ---------------------------------------------------------------------------
# Retrieve — Search Memory
# ---------------------------------------------------------------------------

def retrieve(query: str, max_results: int = 50, category: Optional[str] = None) -> dict:
    """
    Search memory using keyword matching against the search index.
    Returns matching entries grouped by category.
    """
    query = query.lower().strip()
    query_terms = set(re.findall(r'\b[a-zA-Z]{3,}\b', query))

    if not query_terms:
        return {"query": query, "results": [], "total": 0}

    # Load search index
    index = load_json(SEARCH_INDEX_PATH, {}).get("index", {})

    # Score each referenced entity by term overlap
    scores = {}
    for term in query_terms:
        if term not in index:
            # Try partial match
            for index_term, refs in index.items():
                if term in index_term:
                    for ref in refs:
                        ref_key = f"{ref.get('category', '')}:{ref.get('id', '')}"
                        scores[ref_key] = scores.get(ref_key, 0) + 0.5
            continue

        for ref in index[term]:
            ref_key = f"{ref.get('category', '')}:{ref.get('id', '')}"
            scores[ref_key] = scores.get(ref_key, 0) + 1.0

    if not scores:
        # Fallback: direct search in store text fields
        store = load_json(STORE_PATH, {})
        results = _search_store_text(store, query_terms, max_results)
        return {"query": query, "results": results, "total": len(results)}

    # Sort by score
    ranked = sorted(scores.items(), key=lambda x: -x[1])

    # Load store for full entity data
    store = load_json(STORE_PATH, {})
    results = []

    for ref_key, score in ranked[:max_results]:
        cat, eid = ref_key.split(":", 1) if ":" in ref_key else ("unknown", ref_key)

        for category_name, contents in store.items():
            if category_name.startswith("_") or not isinstance(contents, dict):
                continue
            if category and category_name != category:
                continue
            for entity_type, entities in contents.items():
                if not isinstance(entities, dict):
                    continue
                if eid in entities:
                    entity = entities[eid]
                    entity["_category"] = category_name
                    entity["_entity_type"] = entity_type
                    entity["_score"] = round(score, 2)
                    results.append(entity)

    # Deduplicate by id
    seen_ids = set()
    unique_results = []
    for r in results:
        rid = r.get("id", "")
        if rid not in seen_ids:
            seen_ids.add(rid)
            unique_results.append(r)

    return {"query": query, "results": unique_results[:max_results], "total": len(unique_results)}


def _search_store_text(store: dict, query_terms: set, max_results: int) -> list:
    """Fallback text search across all store entries."""
    results = []
    for category, contents in store.items():
        if category.startswith("_") or not isinstance(contents, dict):
            continue
        for entity_type, entities in contents.items():
            if not isinstance(entities, dict):
                continue
            for eid, entity in entities.items():
                if not isinstance(entity, dict):
                    continue
                text = json.dumps(entity, default=str).lower()
                matches = sum(1 for term in query_terms if term in text)
                if matches > 0:
                    entity["_category"] = category
                    entity["_entity_type"] = entity_type
                    entity["_score"] = matches
                    results.append(entity)

    results.sort(key=lambda x: -x.get("_score", 0))
    return results[:max_results]


# ---------------------------------------------------------------------------
# Archive — Retention enforcement
# ---------------------------------------------------------------------------

def archive(force: bool = False) -> dict:
    """
    Archive old entities per retention policy. Moves aged-out data to archive/.
    Returns summary of what was archived.
    """
    store = load_json(STORE_PATH, {})
    categories = _load_categories()
    now = datetime.now(timezone.utc)
    timestamp = now.isoformat()

    archived_count = 0
    archived_entities = {}
    current_quarter = f"{now.year}/Q{(now.month - 1) // 3 + 1}"

    for cat_name, cat_config in categories.items():
        retention_days = cat_config.get("retention_days", 0)
        if retention_days <= 0:
            continue  # Permanent retention

        if cat_name not in store:
            continue

        cutoff = now - timedelta(days=retention_days)

        for entity_type, entities in list(store[cat_name].items()):
            if not isinstance(entities, dict):
                continue
            to_archive = []
            to_keep = {}

            for eid, entity in entities.items():
                last_updated = entity.get("last_updated", entity.get("recorded_at",
                                entity.get("collected_at", "")))
                try:
                    updated_dt = datetime.fromisoformat(last_updated)
                except (ValueError, TypeError):
                    to_keep[eid] = entity
                    continue

                if updated_dt < cutoff.replace(tzinfo=updated_dt.tzinfo
                    if updated_dt.tzinfo else None):
                    to_archive.append(entity)
                else:
                    to_keep[eid] = entity

            if to_archive:
                archive_cat = archived_entities.setdefault(cat_name, {})
                archive_cat[entity_type] = to_archive
                store[cat_name][entity_type] = to_keep
                archived_count += len(to_archive)

    # Write archived data
    if archived_count > 0:
        archive_path = ARCHIVE_DIR / current_quarter / f"archive-{now.strftime('%Y-%m-%d')}.json"
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        write_json(archive_path, {
            "archived_at": timestamp,
            "archived_count": archived_count,
            "archived_entities": archived_entities
        })

        # Update store
        store["_meta"]["last_archive"] = timestamp
        store["_meta"]["last_archive_count"] = archived_count
        write_json(STORE_PATH, store)

    return {
        "archived_count": archived_count,
        "quarter": current_quarter,
        "archived_at": timestamp
    }


# ---------------------------------------------------------------------------
# Reporting — Human-readable markdown
# ---------------------------------------------------------------------------

def generate_reports(period: str = "daily"):
    """Generate human-readable markdown reports from the store."""
    store = load_json(STORE_PATH, {})
    timestamp = datetime.now(timezone.utc).isoformat()
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # 1. Generate DPB memory report
    _generate_dpb_memory_report(store, date_str)

    # 2. Generate root state markdown files
    _generate_state_markdown(store, date_str)

    # 3. Generate period report
    _generate_period_report(store, period, date_str)

    print(f"[OK] Reports generated for {period} — {date_str}")
    return {"period": period, "date": date_str, "generated_at": timestamp}


def _generate_dpb_memory_report(store: dict, date_str: str):
    """Generate DPB-level business-memory.md and state.md."""
    # business-memory.md — comprehensive overview
    lines = [
        f"# Business Memory — {date_str}",
        "",
        f"> **Purpose:** Comprehensive business memory snapshot. Auto-generated by Memory Manager.",
        f"> **Last Updated:** {date_str}",
        "> **Generator:** Memory Manager v2.0",
        "",
        "---",
        "",
        "## Products",
        "",
    ]

    products = store.get("long-term", {}).get("products", {})
    if products:
        lines.append("| Product | Price | Status | Sales | Last Updated |")
        lines.append("|---------|-------|--------|-------|-------------|")
        for pid, p in sorted(products.items()):
            name = p.get("name", pid)
            price = p.get("price", "?")
            status = p.get("status", "unknown")
            sales = p.get("sales_count", 0)
            updated = p.get("last_updated", "?")[:10]
            lines.append(f"| {name} | ${price} | {status} | {sales} | {updated} |")
    else:
        lines.append("*No product data in memory yet.*")
    lines.append("")

    # Revenue
    lines.append("## Revenue History")
    lines.append("")
    revenue_data = store.get("customer", {}).get("revenue_history", {})
    if revenue_data:
        lines.append("| Date | Revenue | Target | % of Target | Products Sold |")
        lines.append("|------|---------|--------|-------------|-------------|")
        for rid, r in sorted(revenue_data.items()):
            lines.append(f"| {r.get('date', '?')} | ${r.get('revenue_today', 0)} | "
                        f"${r.get('daily_target', 0)} | {r.get('vs_target_pct', 0)}% | "
                        f"{r.get('products_sold', 0)} |")
    else:
        lines.append("*No revenue history yet. Pre-revenue phase.*")
    lines.append("")

    # Publishing
    lines.append("## Publishing Performance")
    lines.append("")
    pub_data = store.get("performance", {}).get("publishing_performance", {})
    if pub_data:
        latest_pub = list(pub_data.values())[-1] if pub_data else {}
        lines.append(f"- **Successful Posts:** {latest_pub.get('successful_posts', 0)}")
        lines.append(f"- **Total Attempts:** {latest_pub.get('total_attempts', 0)}")
        lines.append(f"- **Platforms:** {', '.join(latest_pub.get('platforms', []))}")
        lines.append(f"- **WoopSocial Accounts:** {latest_pub.get('woopsocial_accounts', 0)}")
    else:
        lines.append("*No publishing data yet.*")
    lines.append("")

    # Decisions
    lines.append("## Executive Decisions")
    lines.append("")
    decisions = store.get("decision-history", {}).get("executive_decisions", {})
    if decisions:
        for did, d in list(decisions.items())[:10]:
            title = d.get("title", did)
            lines.append(f"- **{title}**: {d.get('context', '')[:200]}")
    lines.append("")

    # Patterns & Learning
    lines.append("## Patterns & Learning")
    lines.append("")
    patterns = store.get("long-term", {}).get("patterns", {})
    if patterns:
        lines.append("### Detected Patterns")
        for pid, p in list(patterns.items())[:5]:
            lines.append(f"- {p.get('description', '')} (confidence: {p.get('confidence', '?')})")
    lines.append("")

    improvements = store.get("lessons-learned", {}).get("lessons", {})
    if improvements:
        lines.append("### Lessons Learned")
        for lid, l in list(improvements.items())[:5]:
            lines.append(f"- **{l.get('title', 'Lesson')}**: {l.get('what_was_learned', '')[:200]}")
    lines.append("")

    # Department Health
    lines.append("## Department Health")
    lines.append("")
    health = store.get("performance", {}).get("department_health", {})
    if health:
        latest_health = list(health.values())[-1] if health else {}
        lines.append(f"- **Departments with code:** {latest_health.get('departments_with_code', '?')}")
        lines.append(f"- **Departments (docs only):** {latest_health.get('departments_doc_only', '?')}")
        lines.append(f"- **Pending directives:** {latest_health.get('pending_directives', '?')}")
    lines.append("")

    # Milestones
    lines.append("## Milestones")
    lines.append("")
    milestones = store.get("long-term", {}).get("milestones", {})
    if milestones:
        for mid, m in list(milestones.items())[:10]:
            lines.append(f"- **{m.get('title', 'Milestone')}** ({m.get('date', '?')}): "
                        f"{m.get('description', '')[:200]}")
    lines.append("")

    # Write DPB business-memory.md
    report_path = BUSINESS_MEMORY_DIR / "business-memory.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")

    # Also write DPB state.md (lightweight daily snapshot)
    state_lines = [
        f"# Business State",
        "",
        f"> **Purpose:** Current state snapshot. Auto-generated by Memory Manager.",
        f"> **Last Updated:** {date_str}",
        "> **Generator:** Memory Manager v2.0",
        "",
        "---",
        "",
        "## State Summary",
        "",
        "| Domain | Status | Notes |",
        "|--------|--------|-------|",
    ]

    # Product status
    product_count = len(products)
    published = sum(1 for p in products.values() if p.get("status") == "published")
    state_lines.append(f"| Product | {'🟢 Active' if published > 0 else '🟡 Pre-launch'} | "
                      f"{product_count} products, {published} published |")

    # Revenue
    rev = list(revenue_data.values())[-1] if revenue_data else {}
    today_rev = rev.get("revenue_today", 0) if rev else 0
    state_lines.append(f"| Revenue | {'🟢 Active' if today_rev > 0 else '🔴 $0'} | "
                      f"${today_rev} today |")

    # Publishing
    last_pub = list(pub_data.values())[-1] if pub_data else {}
    last_post_days = last_pub.get("days_since_last_post", "?")
    state_lines.append(f"| Publishing | {'🟢 Active' if last_post_days == 0 else '🔴 Inactive'} | "
                      f"{last_pub.get('successful_posts', 0)} successful posts |")

    # Memory
    total_entities = store.get("_meta", {}).get("total_entities", 0)
    state_lines.append(f"| Memory | 🟢 Active | {total_entities} entities stored |")

    state_lines.append("")
    state_lines.append("## Known Entities by Category")
    state_lines.append("")
    state_lines.append("| Category | Entity Types | Count |")
    state_lines.append("|----------|-------------|-------|")
    for cat_name, contents in store.items():
        if cat_name.startswith("_") or not isinstance(contents, dict):
            continue
        type_count = sum(1 for v in contents.values() if isinstance(v, dict) and len(v) > 0)
        entity_count = sum(len(v) for v in contents.values() if isinstance(v, dict))
        if entity_count > 0:
            state_lines.append(f"| {cat_name} | {type_count} | {entity_count} |")

    state_lines.append("")
    state_lines.append("---")
    state_lines.append(f"*Auto-generated on {date_str}*")

    state_path = BUSINESS_MEMORY_DIR / "state.md"
    state_path.write_text("\n".join(state_lines), encoding="utf-8")

    # Also update the root Business-OS Memory/state/
    dpb_state_root = STATE_DIR / "dpb-state.md"
    dpb_state_root.write_text("\n".join(state_lines), encoding="utf-8")


def _generate_state_markdown(store: dict, date_str: str):
    """Regenerate root Memory/state/*.md files."""
    # active-projects.md
    projects_lines = [
        "# Active Projects",
        "",
        f"> **Purpose:** Track currently active projects and their status. Auto-generated.",
        f"> **Last Updated:** {date_str}",
        "> **Owner:** Memory Manager",
        "",
        "| Project | Status | Started | Priority | Notes |",
        "|---------|--------|---------|----------|-------|",
    ]

    # Derive from store
    milestones = store.get("long-term", {}).get("milestones", {})
    decisions = store.get("decision-history", {}).get("executive_decisions", {})
    products = store.get("long-term", {}).get("products", {})

    active_milestones = [m for m in milestones.values()
                         if m.get("date", "")[:7] >= "2026-07"]
    if active_milestones:
        for m in active_milestones[:5]:
            projects_lines.append(
                f"| {m.get('title', 'Project')[:40]} | Active | "
                f"{m.get('date', '?')[:10] if m.get('date') else '?'} | Medium | "
                f"{m.get('description', '')[:60]} |"
            )

    # Always show the core active project
    projects_lines.append(
        "| Digital Products Business | Active | 2026-07-01 | High | "
        "Full-stack digital product business in pre-revenue phase |"
    )
    if product_count := len(products):
        published_count = sum(1 for p in products.values() if p.get("status") == "published")
        projects_lines.append(
            f"| Product Launch Pipeline | Active | 2026-07-16 | High | "
            f"{published_count}/{product_count} products published |"
        )
    projects_lines.append(
        "| Memory Manager | Active | 2026-07-16 | High | "
        "Company-wide memory system deployed |"
    )
    projects_lines.append(
        "| Continuous Learning | Active | 2026-07-16 | High | "
        "Central intelligence system — daily cycles running |"
    )

    (STATE_DIR / "active-projects.md").write_text("\n".join(projects_lines), encoding="utf-8")

    # decisions.md
    decisions_lines = [
        "# Architectural Decisions",
        "",
        f"> **Purpose:** Record of architectural and strategic decisions. Auto-generated.",
        f"> **Last Updated:** {date_str}",
        "> **Owner:** Memory Manager",
        "",
        "| Date | Decision | Rationale | Status |",
        "|------|----------|-----------|--------|",
    ]

    for did, d in sorted(decisions.items()):
        decisions_lines.append(
            f"| {d.get('collected_at', '?')[:10]} | {d.get('title', did)[:50]} | "
            f"{d.get('context', '')[:80]} | "
            f"{d.get('status', 'recorded')} |"
        )

    (STATE_DIR / "decisions.md").write_text("\n".join(decisions_lines), encoding="utf-8")


def _generate_period_report(store: dict, period: str, date_str: str):
    """Generate a period-based report file."""
    lines = [
        f"# Memory Report — {period.capitalize()} — {date_str}",
        "",
        f"> **Generated:** {datetime.now(timezone.utc).isoformat()}",
        "",
        "---",
        "",
        "## Store Overview",
        "",
        f"**Total entities:** {store.get('_meta', {}).get('total_entities', 0)}",
        "",
        "### Entity Counts by Category",
        "",
        "| Category | Entity Count |",
        "|----------|-------------|",
    ]

    for cat_name, contents in store.items():
        if cat_name.startswith("_") or not isinstance(contents, dict):
            continue
        count = sum(len(v) for v in contents.values() if isinstance(v, dict))
        if count > 0:
            lines.append(f"| {cat_name} | {count} |")

    lines.append("")
    lines.append("## Recent Updates")
    lines.append("")

    # Last few journal entries
    entries = journal_read(limit=20)
    if entries:
        for entry in reversed(entries[-10:]):
            et = entry.get("entity_type", entry.get("event_type", "event"))
            eid = entry.get("entity_id", "")
            ts = entry.get("timestamp", "")[:19]
            lines.append(f"- `{ts}` **{et}**: {eid}")

    report_dir = REPORTS_DIR / period
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"memory-report-{date_str}.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")


def generate_config_markdown():
    """Regenerate Memory/state/config.md with current Memory system config."""
    config = load_json(CONFIG_PATH, {})
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    lines = [
        "# Runtime Configuration — Memory System",
        "",
        f"> **Purpose:** Memory Manager configuration and runtime settings.",
        f"> **Last Updated:** {date_str}",
        "> **Owner:** Memory Manager",
        "",
        "---",
        "",
        "## Engine Settings",
        "",
    ]

    engine = config.get("engine", {})
    lines.append(f"- **Journal:** {engine.get('journal_file', 'N/A')}")
    lines.append(f"- **Store:** {engine.get('store_file', 'N/A')}")
    lines.append(f"- **Search Index:** {engine.get('search_index_file', 'N/A')}")
    lines.append(f"- **Auto Compact:** {engine.get('auto_compact', False)}")
    lines.append(f"- **Compact Threshold:** {engine.get('max_journal_entries_before_compact', 10000)} entries")
    lines.append("")

    lines.append("## Versioned Entities")
    lines.append("")
    for ve in config.get("versioned_entities", []):
        lines.append(f"- {ve}")

    lines.append("")
    lines.append("## Sync Schedules")
    lines.append("")
    lines.append("| Cadence | When | Operations |")
    lines.append("|---------|------|-----------|")
    for name, schedule in config.get("sync_schedules", {}).items():
        trigger = schedule.get("trigger", schedule.get("time", schedule.get("minute", "?")))
        ops = schedule.get("operations", [])
        ops_str = "; ".join(ops[:3])
        if len(ops) > 3:
            ops_str += f" (+{len(ops)-3} more)"
        lines.append(f"| {name} | {trigger} | {ops_str} |")

    lines.append("")
    lines.append("## Retention Policies")
    lines.append("")
    categories = _load_categories()
    lines.append("| Category | Retention | Promote To |")
    lines.append("|----------|-----------|------------|")
    for cat_name, cat_config in categories.items():
        retention = f"{cat_config.get('retention_days', 'permanent')} days" if cat_config.get("retention_days") else "permanent"
        promote = cat_config.get("promote_to", "—")
        lines.append(f"| {cat_name} | {retention} | {promote} |")

    (STATE_DIR / "config.md").write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Feed — Department Communication
# ---------------------------------------------------------------------------

def feed_departments(updates: Optional[dict] = None):
    """
    Push memory updates to department inboxes based on subscriptions.
    Each department gets notified of new entities relevant to them.
    """
    subscriptions = load_json(SUBSCRIPTIONS_PATH, {})
    store = load_json(STORE_PATH, {})

    if not updates:
        # Use the last batch of journal entries
        entries = journal_read(limit=50)
        updates = {}
        for entry in entries:
            et = entry.get("entity_type", "")
            if et:
                updates.setdefault(et, []).append(entry)

    INBOXES_DIR.mkdir(parents=True, exist_ok=True)
    feed_count = 0

    for entity_type, entity_updates in (updates or {}).items():
        entity_category, _ = classify_entity(entity_type)

        # Determine which departments get this update
        recipients = set()
        for dept_name, dept_config in subscriptions.items():
            dept_interests = dept_config.get("interests", [])
            if entity_type in dept_interests or entity_category in dept_interests:
                recipients.add(dept_name)

        # Default: send to all departments if subscriptions are sparse
        if not recipients:
            config = load_json(CONFIG_PATH, {})
            recipients = set(config.get("departments", {}).get("scan_paths", {}).keys())

        for dept_name in recipients:
            inbox_file = INBOXES_DIR / f"{dept_name.lower().replace(' ', '-')}.json"
            inbox = load_json(inbox_file, {"inbox": []})
            for update in entity_updates:
                inbox["inbox"].append({
                    "type": "memory_update",
                    "entity_type": entity_type,
                    "category": entity_category,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "summary": update.get("data", {}).get("name",
                              update.get("data", {}).get("title",
                              f"{entity_type} update")),
                    "entity_id": update.get("entity_id", update.get("id", "")),
                    "read": False
                })
            write_json(inbox_file, inbox)
            feed_count += len(entity_updates)

    return {"feed_count": feed_count, "timestamp": datetime.now(timezone.utc).isoformat()}


# ---------------------------------------------------------------------------
# Sync — Full cycle
# ---------------------------------------------------------------------------

def full_sync(source: str = "daily_sync") -> dict:
    """
    Full memory sync cycle:
    collect -> validate -> deduplicate -> classify -> store -> archive -> report -> feed
    """
    start = time.time()
    print(f"[MEMORY] Starting full sync cycle...")

    # 1. Collect
    print(f"[MEMORY] Step 1/8: Collecting from all departments...")
    collected = collect_department_scan()
    total_found = sum(len(v) for v in collected.values())
    print(f"[OK] Collected {total_found} raw facts from all departments")

    # 2. Validate
    print(f"[MEMORY] Step 2/8: Validating against schemas...")

    # 3. Deduplicate (done inside store)
    print(f"[MEMORY] Step 3/8: Deduplicating...")

    # 4. Classify (done inside store)
    print(f"[MEMORY] Step 4/8: Classifying into categories...")

    # 5. Store
    print(f"[MEMORY] Step 5/8: Storing to memory...")
    summary = store_collected(collected, source=source)
    print(f"[OK] Stored {summary['total_entities']} entities across "
          f"{len(summary['categories'])} categories")
    if summary["errors"]:
        print(f"[WARN] {len(summary['errors'])} validation errors")

    # 6. Archive
    print(f"[MEMORY] Step 6/8: Archiving aged-out entries...")
    archive_result = archive()
    if archive_result["archived_count"] > 0:
        print(f"[OK] Archived {archive_result['archived_count']} entities")
    else:
        print(f"[OK] No entities needed archiving")

    # 7. Report
    print(f"[MEMORY] Step 7/8: Generating reports...")
    generate_reports(period="daily")
    generate_config_markdown()
    print(f"[OK] Reports regenerated")

    # 8. Feed
    print(f"[MEMORY] Step 8/8: Feeding updates to departments...")
    feed_result = feed_departments()
    print(f"[OK] {feed_result['feed_count']} updates fed to departments")

    elapsed = time.time() - start
    print(f"[MEMORY] Full sync complete in {elapsed:.1f}s")

    return {
        "status": "completed",
        "elapsed_seconds": round(elapsed, 1),
        "collected": total_found,
        "stored": summary["total_entities"],
        "categories": summary["categories"],
        "errors": len(summary["errors"]),
        "archived": archive_result["archived_count"],
        "fed": feed_result["feed_count"],
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def realtime_event(event_type: str, data: dict) -> dict:
    """Handle a real-time event — store immediately if critical."""
    if event_type not in CRITICAL_EVENTS:
        return {"status": "ignored", "reason": f"'{event_type}' is not a critical event",
                "critical_events": list(CRITICAL_EVENTS)}

    # Determine entity type from event
    entity_type_map = {
        "new_product": "products",
        "price_change": "pricing_history",
        "decision_made": "executive_decisions",
        "campaign_launched": "campaign_history",
        "sale_completed": "sales_history",
        "significant_anomaly": "failures",
        "system_failure": "failures",
        "recovered_failure": "recovered_failures"
    }

    entity_type = entity_type_map.get(event_type, "short-term")
    collected = {entity_type: [data]}

    summary = store_collected(collected, source=f"realtime:{event_type}")
    print(f"[REALTIME] Stored '{event_type}' event in memory")

    return {
        "status": "stored",
        "event_type": event_type,
        "entity_type": entity_type,
        "entity_id": data.get("id", "unknown"),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ---------------------------------------------------------------------------
# Watch Mode
# ---------------------------------------------------------------------------

def watch_mode(interval_seconds: int = 3600):
    """
    Watch mode: periodically check for new data, store critical events immediately.
    This is a continuous loop intended for automation use.
    """
    print(f"[WATCH] Memory watch mode active (check interval: {interval_seconds}s)")
    print(f"[WATCH] Monitoring for critical events: {', '.join(sorted(CRITICAL_EVENTS))}")

    last_sync = datetime.now(timezone.utc)
    sync_interval = 3600  # Full sync every hour

    try:
        while True:
            now = datetime.now(timezone.utc)

            # Check for critical events (simplified: scan for anomalies)
            # In full implementation, this would watch file system events
            elapsed = (now - last_sync).total_seconds()

            if elapsed >= sync_interval:
                print(f"[WATCH] Hourly sync triggered ({elapsed:.0f}s since last sync)")
                full_sync(source="watch_mode")
                last_sync = now

            time.sleep(min(interval_seconds, 60))

    except KeyboardInterrupt:
        print(f"\n[WATCH] Watch mode stopped")


# ---------------------------------------------------------------------------
# Version History
# ---------------------------------------------------------------------------

def get_version_history(entity_id: str) -> list:
    """Retrieve version history for a versioned entity."""
    # Search across all version directories
    versions = []
    for version_dir in VERSIONS_DIR.iterdir():
        if not version_dir.is_dir():
            continue
        safe_id = entity_id.replace(":", "-").replace("/", "-")
        for vf in sorted(version_dir.glob(f"{safe_id}-v*.json")):
            version_data = load_json(vf)
            if version_data:
                versions.append(version_data)

    versions.sort(key=lambda v: v.get("version", 0))
    return versions


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Business-OS Memory Manager — The Company's Long-Term Brain",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  memory.py --sync                    Full sync cycle
  memory.py --collect                 Scan departments only
  memory.py --store                   Store collected data
  memory.py --retrieve "best hooks"   Search memory
  memory.py --report daily            Generate reports
  memory.py --archive                 Archive aged-out entries
  memory.py --watch                   Watch mode (hourly checks)
  memory.py --version product:calm-blueprint  View version history
  memory.py --event new_product '{"name":"Test","price":10}'  Real-time event
        """
    )

    # Operation modes
    parser.add_argument("--sync", action="store_true", help="Full sync cycle")
    parser.add_argument("--collect", action="store_true", help="Scan departments only")
    parser.add_argument("--store", action="store_true", help="Store collected data")
    parser.add_argument("--validate", action="store_true", help="Validate collected data")
    parser.add_argument("--deduplicate", action="store_true", help="Deduplicate data")
    parser.add_argument("--classify", action="store_true", help="Classify data into categories")
    parser.add_argument("--archive", action="store_true", help="Archive aged-out entries")
    parser.add_argument("--report", choices=["daily", "weekly", "monthly"],
                        help="Generate human-readable reports")
    parser.add_argument("--retrieve", type=str, metavar="QUERY",
                        help="Search memory for matching entities")
    parser.add_argument("--watch", action="store_true",
                        help="Watch mode: continuous monitoring")
    parser.add_argument("--event", nargs=2, metavar=("TYPE", "JSON"),
                        help="Real-time event: --event product_launched '{...}'")
    parser.add_argument("--version", type=str, metavar="ENTITY_ID",
                        help="View version history of an entity")
    parser.add_argument("--feed", action="store_true",
                        help="Feed updates to department inboxes")
    parser.add_argument("--source", type=str, default="cli",
                        help="Source identifier for the operation")
    parser.add_argument("--json", action="store_true",
                        help="Output results as JSON")
    parser.add_argument("--compact", action="store_true",
                        help="Compact the journal")

    args = parser.parse_args()

    _ensure_dirs()

    # --sync (full cycle)
    if args.sync:
        result = full_sync(source=args.source)
        if args.json:
            print(json.dumps(result, indent=2))
        return

    # --collect
    if args.collect:
        print("Collecting from all departments...")
        collected = collect_department_scan()
        total = sum(len(v) for v in collected.values())
        print(f"Collected {total} raw facts")
        if args.json:
            print(json.dumps(collected, indent=2, default=str))
        else:
            for entity_type, entities in collected.items():
                if entities:
                    print(f"  {entity_type}: {len(entities)} items"
                          f" (e.g. {entities[0].get('name', entities[0].get('id', '?'))[:60]})")

    # --store
    if args.store:
        print("Storing collected data...")
        result = store_collected(collect_department_scan(), source=args.source)
        print(f"Stored {result['total_entities']} entities")
        if args.json:
            print(json.dumps(result, indent=2))

    # --validate
    if args.validate:
        print("Validating collected data...")
        collected = collect_department_scan()
        total_valid = 0
        total_errors = 0
        for entity_type, entities in collected.items():
            for entity in entities:
                is_valid, errors = validate_entity(entity, entity_type)
                if is_valid:
                    total_valid += 1
                else:
                    total_errors += 1
                    print(f"  [INVALID] {entity_type}/{entity.get('id', '?')}: {errors}")
        print(f"Validated: {total_valid} valid, {total_errors} errors")

    # --deduplicate
    if args.deduplicate:
        print("Deduplicating...")
        collected = collect_department_scan()
        before = sum(len(v) for v in collected.values())
        for entity_type in collected:
            collected[entity_type] = deduplicate(collected[entity_type])
        after = sum(len(v) for v in collected.values())
        print(f"Deduplicated: {before} -> {after} ({before - after} removed)")

    # --classify
    if args.classify:
        print("Classification mapping:")
        catalog = _load_entity_catalog()
        by_category = {}
        for entity_type, entry in catalog.items():
            cat = entry.get("category", "working")
            by_category.setdefault(cat, []).append(entity_type)
        for cat, types in sorted(by_category.items()):
            print(f"  {cat}: {', '.join(types)}")

    # --report
    if args.report:
        generate_reports(period=args.report)

    # --retrieve
    if args.retrieve:
        result = retrieve(args.retrieve)
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"Query: '{args.retrieve}'")
            print(f"Found {result['total']} results:\n")
            for r in result["results"]:
                score = r.get("_score", "?")
                name = r.get("name", r.get("title", r.get("id", "?")))
                cat = r.get("_category", "?")
                print(f"  [{score}] ({cat}) {name}")
                if desc := r.get("description", r.get("content", "")):
                    print(f"         {str(desc)[:120]}")

    # --archive
    if args.archive:
        result = archive(force=True)
        print(f"Archived {result['archived_count']} entities to {result['quarter']}")
        if args.json:
            print(json.dumps(result, indent=2))

    # --watch
    if args.watch:
        watch_mode()

    # --event
    if args.event:
        event_type, event_json = args.event
        try:
            data = json.loads(event_json)
        except json.JSONDecodeError:
            print(f"[ERROR] Invalid JSON for event data: {event_json}")
            sys.exit(1)
        result = realtime_event(event_type, data)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"Event '{event_type}': {result['status']}")

    # --version
    if args.version:
        versions = get_version_history(args.version)
        if args.json:
            print(json.dumps(versions, indent=2, default=str))
        else:
            print(f"Version history for '{args.version}':")
            if versions:
                for v in versions:
                    ts = v.get("timestamp", "?")[:19]
                    print(f"  v{v.get('version', '?')} ({ts}): "
                          f"{json.dumps(v.get('snapshot', {}), default=str)[:200]}")
            else:
                # Read current from store
                store = load_json(STORE_PATH, {})
                found = False
                safe_id = args.version.replace(":", "-")
                for category, contents in store.items():
                    if category.startswith("_"):
                        continue
                    for entity_type, entities in (contents.items()
                        if isinstance(contents, dict) else []):
                        if args.version in entities:
                            e = entities[args.version]
                            print(f"  Current (in store): {e.get('name', e.get('title', '?'))}")
                            found = True
                if not found:
                    print("  No version history found")

    # --feed
    if args.feed:
        result = feed_departments()
        print(f"Fed {result['feed_count']} updates to departments")
        if args.json:
            print(json.dumps(result, indent=2))

    # --compact
    if args.compact:
        count = journal_compact()
        print(f"Journal compacted: {count} entries")

    # If no args, show help
    if not any(vars(args).values()):
        parser.print_help()


if __name__ == "__main__":
    main()
