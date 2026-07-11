"""Knowledge Stores Manager — 8 persistent knowledge stores for the Research Department.

Stores:
  1. business-memory.json    — Business facts, decisions, learnings
  2. knowledge-graph.json    — Entity-relationship graph of concepts
  3. trend-database.json     — Trending topics and patterns over time
  4. competitor-database.json — Competitor profiles and moves
  5. customer-database.json  — Customer personas, segments, behaviors
  6. keyword-database.json   — Keywords with search volumes and intent
  7. question-database.json  — Customer questions from all sources
  8. opportunity-database.json — Product and content opportunities
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

BUSINESS_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BUSINESS_DIR / "Knowledge-Base"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _store_path(name: str) -> Path:
    return KNOWLEDGE_DIR / name


def _ensure_dir():
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)


def load(name: str, default: Any = None) -> Any:
    path = _store_path(name)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return default if default is not None else {}


def save(name: str, data: Any) -> bool:
    _ensure_dir()
    path = _store_path(name)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except OSError:
        return False


# ── Business Memory ────────────────────────────────────────────────────────

def get_business_memory() -> dict:
    return load("business-memory.json", {
        "business_name": "The Calm Mind Blueprint",
        "domain": "Nervous System Regulation & Anxiety Relief",
        "products": [],
        "decisions": [],
        "learnings": [],
        "key_metrics": {},
        "last_updated": now_iso(),
    })


def save_business_memory(data: dict) -> bool:
    data["last_updated"] = now_iso()
    return save("business-memory.json", data)


def record_learning(memory: dict, category: str, insight: str, source: str = ""):
    memory.setdefault("learnings", []).append({
        "category": category, "insight": insight, "source": source,
        "timestamp": now_iso(),
    })


# ── Knowledge Graph ────────────────────────────────────────────────────────

def get_knowledge_graph() -> dict:
    return load("knowledge-graph.json", {"nodes": [], "edges": [], "last_updated": now_iso()})


def add_node(graph: dict, entity: str, entity_type: str, properties: dict = None):
    nodes = graph.setdefault("nodes", [])
    for n in nodes:
        if n.get("entity", "").lower() == entity.lower():
            if properties:
                n.setdefault("properties", {}).update(properties)
            return
    nodes.append({"entity": entity, "type": entity_type, "properties": properties or {}, "added": now_iso()})


def add_edge(graph: dict, source: str, target: str, relationship: str, weight: float = 1.0):
    edges = graph.setdefault("edges", [])
    edges.append({"source": source, "target": target, "relationship": relationship,
                  "weight": weight, "added": now_iso()})


# ── Trend Database ─────────────────────────────────────────────────────────

def get_trend_db() -> list:
    return load("trend-database.json", [])


def add_trend(trends: list, topic: str, platform: str, description: str,
              velocity: str = "MEDIUM", evidence_url: str = ""):
    for t in trends:
        if t.get("topic", "").lower() == topic.lower() and t.get("platform", "") == platform:
            t["last_seen"] = now_iso()
            t["velocity"] = velocity
            return
    trends.append({
        "topic": topic, "platform": platform, "description": description,
        "velocity": velocity, "evidence_url": evidence_url,
        "first_seen": now_iso(), "last_seen": now_iso(),
    })


# ── Competitor Database ────────────────────────────────────────────────────

def get_competitor_db() -> dict:
    return load("competitor-database.json", {"competitors": [], "last_updated": now_iso()})


def upsert_competitor(db: dict, name: str, **fields):
    for c in db.setdefault("competitors", []):
        if c.get("name", "").lower() == name.lower():
            c.update(fields)
            c["last_updated"] = now_iso()
            return
    entry = {"name": name, "last_updated": now_iso()}
    entry.update(fields)
    db["competitors"].append(entry)


# ── Customer Database ─────────────────────────────────────────────────────

def get_customer_db() -> dict:
    return load("customer-database.json", {"personas": [], "segments": [], "last_updated": now_iso()})


def upsert_persona(db: dict, name: str, **fields):
    for p in db.setdefault("personas", []):
        if p.get("name", "").lower() == name.lower():
            p.update(fields)
            p["last_updated"] = now_iso()
            return
    entry = {"name": name, "last_updated": now_iso()}
    entry.update(fields)
    db["personas"].append(entry)


# ── Keyword Database ──────────────────────────────────────────────────────

def get_keyword_db() -> dict:
    return load("keyword-database.json", {"keywords": [], "last_updated": now_iso()})


def upsert_keyword(db: dict, keyword: str, **fields):
    for k in db.setdefault("keywords", []):
        if k.get("keyword", "").lower() == keyword.lower():
            k.update(fields)
            k["last_updated"] = now_iso()
            return
    entry = {"keyword": keyword, "last_updated": now_iso()}
    entry.update(fields)
    db["keywords"].append(entry)


# ── Question Database ─────────────────────────────────────────────────────

def get_question_db() -> list:
    return load("question-database.json", [])


def add_question(questions: list, question: str, source: str = "",
                 topic: str = "", frequency: str = "MEDIUM"):
    for q in questions:
        if q.get("question", "").lower() == question.lower():
            q["frequency"] = frequency
            q["last_seen"] = now_iso()
            return
    questions.append({
        "question": question, "source": source, "topic": topic,
        "frequency": frequency, "first_seen": now_iso(), "last_seen": now_iso(),
    })


# ── Opportunity Database ──────────────────────────────────────────────────

def get_opportunity_db() -> list:
    return load("opportunity-database.json", [])


def add_opportunity(opps: list, title: str, opportunity_type: str,
                    description: str, confidence: str = "MEDIUM", evidence: str = ""):
    for o in opps:
        if o.get("title", "").lower() == title.lower():
            o["confidence"] = confidence
            o["last_seen"] = now_iso()
            return
    opps.append({
        "title": title, "type": opportunity_type, "description": description,
        "confidence": confidence, "evidence": evidence,
        "first_seen": now_iso(), "last_seen": now_iso(),
    })


# ── Backup / Sync ─────────────────────────────────────────────────────────

def backup_all():
    """Backup all stores to a timestamped snapshot."""
    import shutil
    backup_dir = KNOWLEDGE_DIR / "backups"
    backup_dir.mkdir(exist_ok=True)
    ts = now_iso().replace(":", "-")
    for f in KNOWLEDGE_DIR.glob("*.json"):
        if f.name.startswith("backup"):
            continue
        shutil.copy2(f, backup_dir / f"{f.stem}-{ts}{f.suffix}")


def init_all():
    """Ensure all 8 stores exist with defaults."""
    _ensure_dir()
    for name, default in [
        ("business-memory.json", {"business_name": "", "decisions": [], "learnings": [], "key_metrics": {}}),
        ("knowledge-graph.json", {"nodes": [], "edges": []}),
        ("trend-database.json", []),
        ("competitor-database.json", {"competitors": []}),
        ("customer-database.json", {"personas": [], "segments": []}),
        ("keyword-database.json", {"keywords": []}),
        ("question-database.json", []),
        ("opportunity-database.json", []),
    ]:
        save(name, default)
    return KNOWLEDGE_DIR


if __name__ == "__main__":
    init_all()
    print(f"Knowledge stores initialized at: {KNOWLEDGE_DIR}")
    for f in sorted(KNOWLEDGE_DIR.glob("*.json")):
        print(f"  ✅ {f.name}")
