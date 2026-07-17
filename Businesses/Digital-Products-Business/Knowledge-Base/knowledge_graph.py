#!/usr/bin/env python3
"""
knowledge_graph.py — Business Knowledge Graph for Digital-Products-Business

Builds, queries, and maintains a directed knowledge graph of entities and
their relationships. Reads from the Memory Manager store, CL knowledge graph,
product files, and campaign data to produce a rich, queryable graph.

Usage:
    python knowledge_graph.py --build          # Rebuild graph from all sources
    python knowledge_graph.py --stats          # Graph statistics
    python knowledge_graph.py --query <name>   # Find everything connected to entity
    python knowledge_graph.py --path <from> <to>  # Shortest path between entities
    python knowledge_graph.py --visualize      # Text visualization
    python knowledge_graph.py --export <fmt>   # Export (json, dot, csv)

CL Integration (called from learning_loop.py):
    python knowledge_graph.py --sync           # Quick daily sync (incremental)
"""

import argparse
import json
import os
import sys
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ────────────────────────────────────────────────────────────────────

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parents[2]  # Business-OS/
DPB_DIR = SCRIPT_DIR.parent.resolve()  # Businesses/Digital-Products-Business/

KNOWLEDGE_GRAPH_FILE = SCRIPT_DIR / "knowledge-graph.json"
MEMORY_STORE = PROJECT_ROOT / "Memory" / "memory_store.json"
CL_KG_DIR = DPB_DIR / "Continuous-Learning" / "Knowledge-Graph"
PRODUCTS_DIR = DPB_DIR / "Products"
MARKETING_DIR = DPB_DIR / "Marketing"
CAMPAIGN_DIR = MARKETING_DIR / "Campaign-Engine"

# ── Helpers ──────────────────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _read_json(path: Path) -> Any:
    """Read JSON file, return empty dict on any failure."""
    try:
        if path.exists() and path.stat().st_size > 2:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"  [WARN] Could not read {path.name}: {e}")
    return {}


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Wrote {path.name} ({len(json.dumps(data))} bytes)")



def _kg_id(name: str, entity_type: str) -> str:
    """Generate entity ID matching CL KG convention: entity:{type}:{name}"""
    safe = re.sub(r"[^\w\-.]", "_", name.lower().strip())
    safe = re.sub(r"_+", "_", safe).strip("_")
    return f"entity:{entity_type}:{safe}"


def _pluralize(n: int) -> str:
    return "s" if n != 1 else ""


# ── Entity Extraction ────────────────────────────────────────────────────────

def extract_memory_entities(store: dict) -> tuple[list[dict], list[dict]]:
    """Extract entities and relationships from Memory Manager store."""
    entities: list[dict] = []
    relationships: list[dict] = []

    # ── Products (long-term) ──────────────────────────────────────────────
    products = store.get("long-term", {}).get("products", {})
    for pid, pdata in products.items():
        if not isinstance(pdata, dict):
            continue
        entities.append({
            "id": _kg_id(pid, "product"),
            "type": "product",
            "name": pdata.get("name", pid),
            "price": pdata.get("price", 0),
            "status": pdata.get("status", "unknown"),
            "platform": pdata.get("platform", "unknown"),
            "sales_count": pdata.get("sales_count", 0),
            "permalink": pdata.get("permalink", ""),
            "discovered_at": pdata.get("collected_at", now_iso()),
        })

    # ── Decisions (decision-history) ──────────────────────────────────────
    decisions = store.get("decision-history", {}).get("executive_decisions", {})
    for did, ddata in decisions.items():
        if not isinstance(ddata, dict):
            continue
        decision_id = _kg_id(did, "decision")
        entities.append({
            "id": decision_id,
            "type": "decision",
            "name": ddata.get("title", did),
            "decision_type": ddata.get("decision_type", "unknown"),
            "status": ddata.get("status", "unknown"),
            "date": ddata.get("date", ""),
            "discovered_at": ddata.get("collected_at", now_iso()),
        })
        # Link decision to its source department
        source_dept = ddata.get("source", "")
        if source_dept:
            dept_id = _kg_id(source_dept, "department")
            relationships.append({
                "source": decision_id,
                "target": dept_id,
                "type": "originates_from",
                "weight": 0.9,
                "discovered_at": now_iso(),
            })

    # ── Milestones (working) ──────────────────────────────────────────────
    milestones = store.get("working", {}).get("milestones", {})
    for mid, mdata in milestones.items():
        if not isinstance(mdata, dict):
            continue
        milestone_id = _kg_id(mid, "milestone")
        entities.append({
            "id": milestone_id,
            "type": "milestone",
            "name": mdata.get("title", mid),
            "description": (mdata.get("description", "") or "")[:200],
            "date": mdata.get("date", ""),
            "discovered_at": mdata.get("recorded_at", now_iso()),
        })
        src = mdata.get("source", "")
        if src:
            relationships.append({
                "source": milestone_id,
                "target": _kg_id(src, "department"),
                "type": "recorded_by",
                "weight": 0.7,
                "discovered_at": now_iso(),
            })

    # ── Patterns (long-term) ──────────────────────────────────────────────
    patterns = store.get("long-term", {}).get("patterns", {})
    for pid, pdata in patterns.items():
        if not isinstance(pdata, dict):
            continue
        pattern_id = _kg_id(pid, "pattern")
        entities.append({
            "id": pattern_id,
            "type": "pattern",
            "name": pdata.get("description", pid)[:100],
            "pattern_type": pdata.get("type", "unknown"),
            "confidence": pdata.get("confidence", "medium"),
            "discovered_at": pdata.get("detected_at", now_iso()),
        })
        psrc = pdata.get("source", "")
        if psrc:
            relationships.append({
                "source": pattern_id,
                "target": _kg_id(psrc, "department"),
                "type": "detected_by",
                "weight": 0.8,
                "discovered_at": now_iso(),
            })

    # ── Improvements (improvement-history) ────────────────────────────────
    improvements = store.get("improvement-history", {}).get("improvements", {})
    for iid, idata in improvements.items():
        if not isinstance(idata, dict):
            continue
        imp_id = _kg_id(iid, "improvement")
        entities.append({
            "id": imp_id,
            "type": "improvement",
            "name": idata.get("title", iid)[:100],
            "priority": idata.get("priority", "medium"),
            "status": idata.get("status", "open"),
            "department": idata.get("department", ""),
            "discovered_at": idata.get("generated_at", now_iso()),
        })
        idept = idata.get("department", "")
        if idept:
            relationships.append({
                "source": imp_id,
                "target": _kg_id(idept, "department"),
                "type": "targets",
                "weight": 0.7,
                "discovered_at": now_iso(),
            })

    # ── Brand/Design entities (evolution) ─────────────────────────────────
    for section_key in ("brand_evolution", "design_evolution"):
        section = store.get("evolution", {}).get(section_key, {})
        for bid, bdata in section.items():
            if not isinstance(bdata, dict):
                continue
            entity_id = _kg_id(f"brand:{bid}", "artifact")
            entities.append({
                "id": entity_id,
                "type": "artifact",
                "name": bdata.get("file", bid)[:80],
                "source": bdata.get("source", ""),
                "discovered_at": bdata.get("collected_at", now_iso()),
            })
            bsrc = bdata.get("source", "")
            if bsrc:
                relationships.append({
                    "source": entity_id,
                    "target": _kg_id(bsrc, "department"),
                    "type": "belongs_to",
                    "weight": 0.6,
                    "discovered_at": now_iso(),
                })

    # ── Performance metrics ───────────────────────────────────────────────
    for section_key in ("content_performance", "publishing_performance", "department_health"):
        section = store.get("performance", {}).get(section_key, {})
        for pid, pdata in section.items():
            if not isinstance(pdata, dict):
                continue
            entity_id = _kg_id(f"metric:{pid}", "metric")
            entities.append({
                "id": entity_id,
                "type": "metric",
                "name": f"{section_key.replace('_', ' ').title()}: {pid}",
                "source": pdata.get("source", ""),
                "date": pdata.get("date", ""),
                "discovered_at": now_iso(),
            })
            psrc = pdata.get("source", "")
            if psrc:
                relationships.append({
                    "source": entity_id,
                    "target": _kg_id(psrc, "department"),
                    "type": "reported_by",
                    "weight": 0.5,
                    "discovered_at": now_iso(),
                })

    return entities, relationships


def extract_cl_kg_entities() -> tuple[list[dict], list[dict]]:
    """Extract entities and relationships from CL Knowledge Graph files."""
    entities: list[dict] = []
    relationships: list[dict] = []

    if not CL_KG_DIR.exists():
        return entities, relationships

    kg_files = sorted(CL_KG_DIR.glob("graph-*.json"))
    if not kg_files:
        return entities, relationships

    # Use the most recent graph file
    latest = kg_files[-1]
    kg_data = _read_json(latest)
    if not kg_data:
        return entities, relationships

    seen_ids = set()
    for ent in kg_data.get("entities", []):
        eid = ent.get("id", "")
        if eid in seen_ids:
            continue
        seen_ids.add(eid)
        entities.append({
            "id": eid,
            "type": ent.get("type", "unknown"),
            "name": ent.get("name", eid),
            "discovered_at": ent.get("discovered_at", now_iso()),
        })

    for rel in kg_data.get("relationships", []):
        relationships.append({
            "source": rel.get("source", ""),
            "target": rel.get("target", ""),
            "type": rel.get("type", "related_to"),
            "weight": 1.0,
            "discovered_at": rel.get("discovered_at", now_iso()),
        })

    return entities, relationships


def extract_product_files() -> list[dict]:
    """Extract product entities from individual product JSON files."""
    entities: list[dict] = []

    if not PRODUCTS_DIR.exists():
        return entities

    for fpath in sorted(PRODUCTS_DIR.glob("*.json")):
        if fpath.name.startswith("."):
            continue
        pdata = _read_json(fpath)
        if not pdata:
            continue

        name = pdata.get("name", pdata.get("title", fpath.stem))
        raw_id = _kg_id(name, "product")

        # Skip if looks like a directory listing or non-product file
        if not name or "overview" in fpath.stem.lower():
            continue

        entity = {
            "id": raw_id,
            "type": "product",
            "name": name,
            "price": pdata.get("price", pdata.get("pricing", 0)),
            "status": pdata.get("status", "published"),
            "platform": pdata.get("platform", "gumroad"),
            "product_type": pdata.get("type", ""),
            "category": pdata.get("category", ""),
            "tags": pdata.get("tags", []),
            "description": (pdata.get("description", "") or "")[:200],
            "discovered_at": now_iso(),
        }
        entities.append(entity)

    return entities


def extract_campaign_entities() -> list[dict]:
    """Extract campaign entities from Marketing directory."""
    entities: list[dict] = []
    relationships: list[dict] = []

    if not CAMPAIGN_DIR.exists():
        return entities, relationships

    # Platform directories under Marketing
    platform_dirs = [d for d in MARKETING_DIR.iterdir() if d.is_dir() and d.name not in (
        "Campaign-Engine", "platform_configs", "schemas", "References", "Audit", "PDE", "Production"
    )]

    for pdir in platform_dirs:
        platform_name = pdir.name
        campaign_files = list(pdir.glob("*.json")) + list(pdir.glob("*/*.json"))
        for cf in campaign_files[:3]:  # Limit per platform to avoid bloat
            cdata = _read_json(cf)
            if not cdata or not isinstance(cdata, dict):
                continue
            cname = cdata.get("name", cdata.get("title", cdata.get("campaign", cf.stem)))
            campaign_id = _kg_id(f"campaign:{platform_name}:{cname}", "campaign")
            entities.append({
                "id": campaign_id,
                "type": "campaign",
                "name": cname[:80],
                "platform": platform_name,
                "status": cdata.get("status", "unknown"),
                "discovered_at": now_iso(),
            })
            # Link campaign to platform department
            relationships.append({
                "source": campaign_id,
                "target": _kg_id(platform_name, "department"),
                "type": "runs_on",
                "weight": 0.8,
                "discovered_at": now_iso(),
            })

    return entities, relationships


def extract_content_entities() -> list[dict]:
    """Extract content entities from Content directory."""
    entities: list[dict] = []
    content_dir = DPB_DIR / "Content"
    if not content_dir.exists():
        return entities

    # Scan content markdown and JSON files
    content_files = list(content_dir.glob("*.md")) + list(content_dir.glob("*.json"))
    for cf in content_files[:50]:  # Cap at 50 content pieces
        if cf.name in ("overview.md", "content-rules.md"):
            continue
        entity = {
            "id": _kg_id(f"content:{cf.stem}", "content"),
            "type": "content",
            "name": cf.stem.replace("-", " ").replace("_", " ").title()[:80],
            "file": cf.name,
            "discovered_at": now_iso(),
        }
        entities.append(entity)

    return entities


# ── Graph Operations ─────────────────────────────────────────────────────────

def build_graph(verbose: bool = True) -> dict:
    """
    Build the complete knowledge graph from all available sources.
    Returns the graph dict ready for serialization.
    """
    all_entities: dict[str, dict] = {}  # Dedup by ID
    all_relationships: list[dict] = []
    seen_rels: set[tuple[str, str, str]] = set()  # Dedup by (source, target, type)

    def add_entities(entities: list[dict]):
        for e in entities:
            eid = e.get("id", "")
            if not eid:
                continue
            if eid not in all_entities:
                all_entities[eid] = e
            else:
                # Prefer richer data — merge non-empty fields
                existing = all_entities[eid]
                for k, v in e.items():
                    if v and not existing.get(k):
                        existing[k] = v

    def add_relationships(relationships: list[dict]):
        for r in relationships:
            key = (r.get("source", ""), r.get("target", ""), r.get("type", ""))
            if key in seen_rels:
                continue
            if not key[0] or not key[1]:
                continue
            seen_rels.add(key)
            all_relationships.append(r)

    sources_used: list[str] = []

    # Source 1: Memory Manager store
    store = _read_json(MEMORY_STORE)
    if store:
        mem_entities, mem_rels = extract_memory_entities(store)
        add_entities(mem_entities)
        add_relationships(mem_rels)
        sources_used.append("memory_store.json")
        if verbose:
            print(f"  [OK] Memory store: {len(mem_entities)} entities, {len(mem_rels)} relationships")

    # Source 2: CL Knowledge Graph
    cl_entities, cl_rels = extract_cl_kg_entities()
    if cl_entities:
        add_entities(cl_entities)
        add_relationships(cl_rels)
        sources_used.append("CL Knowledge Graph")
        if verbose:
            print(f"  [OK] CL Knowledge Graph: {len(cl_entities)} entities, {len(cl_rels)} relationships")

    # Source 3: Product files
    product_entities = extract_product_files()
    add_entities(product_entities)
    sources_used.append("Products/")
    if verbose:
        print(f"  [OK] Product files: {len(product_entities)} product entities")

    # Source 4: Campaign data
    campaign_entities, campaign_rels = extract_campaign_entities()
    add_entities(campaign_entities)
    add_relationships(campaign_rels)
    sources_used.append("Campaign-Engine")
    if verbose:
        print(f"  [OK] Campaign data: {len(campaign_entities)} campaigns, {len(campaign_rels)} relationships")

    # Source 5: Content directory
    content_entities = extract_content_entities()
    add_entities(content_entities)
    sources_used.append("Content/")
    if verbose:
        print(f"  [OK] Content directory: {len(content_entities)} content entities")

    # ── Cross-Entity Relationship Inference ───────────────────────────────
    # Product → Department (product files in Products/ → Product-Factory)
    product_dept_id = _kg_id("Product-Factory", "department")
    for eid, ent in all_entities.items():
        if ent.get("type") == "product":
            add_relationships([{
                "source": eid,
                "target": product_dept_id,
                "type": "belongs_to",
                "weight": 0.9,
                "discovered_at": now_iso(),
            }])

    # Decision → Product (decisions that mention product names)
    STOPWORDS = {"the", "a", "an", "to", "for", "of", "in", "on", "and", "or",
                 "with", "your", "&", "-", ":", "how", "is", "it", "its", "at",
                 "by", "from", "this", "that", "be", "are", "was", "were", "has",
                 "have", "had", "not", "no", "but", "so", "if", "as", "all", "create"}
    for eid, ent in all_entities.items():
        if ent.get("type") != "decision":
            continue
        dname = ent.get("name", "").lower()
        dname_stripped = dname.split(": ", 1)[-1]  # Remove prefix like "product_create: "
        d_words = set(w for w in re.findall(r"[a-z']+", dname_stripped)
                      if w not in STOPWORDS and len(w) > 2)
        # Check if decision mentions any product by name
        for pid, pent in all_entities.items():
            if pent.get("type") != "product":
                continue
            pname = pent.get("name", "").lower()
            # Exact substring match (existing logic)
            if pname and len(pname) > 5 and pname in dname:
                add_relationships([{
                    "source": eid,
                    "target": pid,
                    "type": "references",
                    "weight": 0.6,
                    "discovered_at": now_iso(),
                }])
                continue
            # Fuzzy word-overlap match (two directions)
            p_words = set(w for w in re.findall(r"[a-z']+", pname)
                          if w not in STOPWORDS and len(w) > 2)
            if d_words and p_words and len(d_words & p_words) >= 2:
                # Check BOTH directions: decision words in product AND product words in decision
                ratio_d = len(d_words & p_words) / len(d_words)
                ratio_p = len(p_words & d_words) / len(p_words)
                best_ratio = max(ratio_d, ratio_p)
                if best_ratio >= 0.4:
                    weight = 0.3 + (best_ratio * 0.3)  # 0.42-0.6 based on overlap strength
                    add_relationships([{
                        "source": eid,
                        "target": pid,
                        "type": "references",
                        "weight": round(weight, 2),
                        "discovered_at": now_iso(),
                    }])

    # Milestone → Product (milestones that mention "product" or "launch")
    for eid, ent in all_entities.items():
        if ent.get("type") != "milestone":
            continue
        mdesc = (ent.get("name", "") + " " + ent.get("description", "")).lower()
        m_words = set(w for w in re.findall(r"[a-z']+", mdesc)
                      if w not in STOPWORDS and len(w) > 2)
        for pid, pent in all_entities.items():
            if pent.get("type") != "product":
                continue
            pname = pent.get("name", "").lower()
            # Exact substring match
            if pname and len(pname) > 5 and pname in mdesc:
                add_relationships([{
                    "source": eid,
                    "target": pid,
                    "type": "mentions",
                    "weight": 0.5,
                    "discovered_at": now_iso(),
                }])
                continue
            # Fuzzy word-overlap for milestones too
            p_words = set(w for w in re.findall(r"[a-z']+", pname)
                          if w not in STOPWORDS and len(w) > 2)
            if m_words and p_words and len(m_words & p_words) >= 2:
                ratio_m = len(m_words & p_words) / len(m_words)
                ratio_p = len(p_words & m_words) / len(p_words)
                if max(ratio_m, ratio_p) >= 0.4:
                    add_relationships([{
                        "source": eid,
                        "target": pid,
                        "type": "mentions",
                        "weight": 0.4,
                        "discovered_at": now_iso(),
                    }])

    # Department → System (all departments belong to DPB system)
    dpb_system_id = _kg_id("Digital-Products-Business", "system")
    all_entities[dpb_system_id] = {
        "id": dpb_system_id,
        "type": "system",
        "name": "Digital-Products-Business",
        "discovered_at": now_iso(),
    }
    all_entities[_kg_id("Business-OS", "system")] = {
        "id": _kg_id("Business-OS", "system"),
        "type": "system",
        "name": "Business-OS",
        "discovered_at": now_iso(),
    }
    for eid, ent in all_entities.items():
        if ent.get("type") == "department":
            add_relationships([{
                "source": eid,
                "target": dpb_system_id,
                "type": "part_of",
                "weight": 1.0,
                "discovered_at": now_iso(),
            }])

    # Assemble final graph
    entity_list = sorted(all_entities.values(), key=lambda x: x.get("id", ""))
    relationship_list = sorted(all_relationships, key=lambda x: x.get("source", "") + x.get("type", ""))

    # Type breakdown
    type_counts: dict[str, int] = {}
    for e in entity_list:
        t = e.get("type", "unknown")
        type_counts[t] = type_counts.get(t, 0) + 1

    graph = {
        "meta": {
            "graph_name": "Digital-Products-Business Knowledge Graph",
            "version": 3,
            "built_at": now_iso(),
            "sources": sources_used,
            "entity_count": len(entity_list),
            "relationship_count": len(relationship_list),
            "type_breakdown": type_counts,
        },
        "entities": entity_list,
        "relationships": relationship_list,
    }

    return graph


def load_graph() -> dict:
    """Load existing graph from disk."""
    data = _read_json(KNOWLEDGE_GRAPH_FILE)
    if not data or "entities" not in data or "meta" not in data:
        return {"meta": {}, "entities": [], "relationships": []}
    return data


# ── Query Operations ─────────────────────────────────────────────────────────

def query_entity(graph: dict, query: str) -> dict:
    """Find an entity and everything connected to it."""
    query_lower = query.lower().strip()
    results: dict[str, Any] = {
        "query": query,
        "matched_entities": [],
        "relationships": [],
        "connected_entities": [],
        "entity_count": 0,
        "relationship_count": 0,
    }

    # Find matching entities by ID, name, or type
    matched = set()
    for ent in graph.get("entities", []):
        eid = ent.get("id", "").lower()
        ename = ent.get("name", "").lower()
        etype = ent.get("type", "").lower()
        if query_lower in eid or query_lower in ename or query_lower in etype:
            matched.add(ent.get("id", ""))
            results["matched_entities"].append(ent)

    if not matched:
        return results

    # Find all relationships involving matched entities
    connected_ids = set()
    for rel in graph.get("relationships", []):
        src = rel.get("source", "")
        tgt = rel.get("target", "")
        if src in matched or tgt in matched:
            results["relationships"].append(rel)
            if src in matched and tgt not in matched:
                connected_ids.add(tgt)
            if tgt in matched and src not in matched:
                connected_ids.add(src)

    # Get details of connected entities
    for ent in graph.get("entities", []):
        if ent.get("id", "") in connected_ids:
            results["connected_entities"].append(ent)

    results["entity_count"] = len(results["matched_entities"])
    results["relationship_count"] = len(results["relationships"])
    return results


def shortest_path(graph: dict, from_name: str, to_name: str) -> list[dict]:
    """
    BFS shortest path between two entities.
    Returns list of path segments.
    """
    from difflib import SequenceMatcher

    entity_ids: dict[str, dict] = {}
    for ent in graph.get("entities", []):
        eid = ent.get("id", "")
        ename = ent.get("name", "")
        entity_ids[eid] = ent
        entity_ids[ename.lower().strip()] = ent

    def _score_match(search: str, candidate: dict) -> float:
        """Score how well search term matches a candidate entity."""
        s = search.lower()
        cname = candidate.get("name", "").lower()
        cid = candidate.get("id", "").lower()
        # Exact name/substring match gets highest score
        if cname == s:
            return 10.0
        if cid == s:
            return 9.0
        if s in cname:
            return 8.0 - (len(cname) - len(s)) / len(cname)  # Penalize long names
        if s in cid:
            return 7.0 - (len(cid) - len(s)) / len(cid)
        # Fuzzy word overlap
        search_words = set(w for w in re.findall(r"[a-z']+", s) if len(w) > 2)
        name_words = set(w for w in re.findall(r"[a-z']+", cname) if len(w) > 2)
        if search_words and name_words:
            overlap = len(search_words & name_words)
            return overlap * 1.5  # 1.5 per matching word
        return 0.0

    # Resolve start/end nodes using best-score matching
    candidates_start = []
    candidates_end = []
    for ent in graph.get("entities", []):
        eid = ent.get("id", "")
        ename = ent.get("name", "")
        score = _score_match(from_name, ent)
        if score > 0:
            candidates_start.append((score, eid, ent))
        score = _score_match(to_name, ent)
        if score > 0:
            candidates_end.append((score, eid, ent))

    candidates_start.sort(key=lambda x: -x[0])
    candidates_end.sort(key=lambda x: -x[0])
    start_id = candidates_start[0][1] if candidates_start else None
    end_id = candidates_end[0][1] if candidates_end else None

    if not start_id or not end_id:
        missing = []
        if not start_id:
            missing.append(f"'{from_name}'")
        if not end_id:
            missing.append(f"'{to_name}'")
        return [{"error": f"Could not find {', '.join(missing)} in graph"}]

    if start_id == end_id:
        return [{"message": "Start and end are the same entity", "entity": entity_ids.get(start_id)}]

    # BFS
    adj: dict[str, list[tuple[str, str, str]]] = {}  # node -> [(neighbor, rel_type, rel_source)]
    for rel in graph.get("relationships", []):
        src = rel.get("source", "")
        tgt = rel.get("target", "")
        rtype = rel.get("type", "")
        for (a, b) in [(src, tgt), (tgt, src)]:  # Undirected traversal
            if a not in adj:
                adj[a] = []
            adj[a].append((b, rtype, src))

    from collections import deque
    queue: deque = deque()
    queue.append((start_id, []))
    visited = {start_id}

    while queue:
        current, path = queue.popleft()
        for neighbor, rel_type, rel_src in adj.get(current, []):
            if neighbor in visited:
                continue
            visited.add(neighbor)
            step = {
                "from": current,
                "to": neighbor,
                "relationship": rel_type,
                "from_name": entity_ids.get(current, {}).get("name", current),
                "to_name": entity_ids.get(neighbor, {}).get("name", neighbor),
            }
            new_path = path + [step]
            if neighbor == end_id:
                return new_path
            queue.append((neighbor, new_path))

    return [{"error": f"No path found between '{from_name}' and '{to_name}'"}]


# ── Output ────────────────────────────────────────────────────────────────────

def show_stats(graph: dict) -> None:
    """Print graph statistics."""
    meta = graph.get("meta", {})
    entities = graph.get("entities", [])
    relationships = graph.get("relationships", [])

    border = "=" * 55
    print(f"\n{border}")
    # Use em-dash replacement for Windows cp1252 compat
    print(f"  Knowledge Graph - {meta.get('graph_name', 'DPB')}")
    print(f"{border}")
    print(f"  Built at:    {meta.get('built_at', 'unknown')}")
    print(f"  Version:     {meta.get('version', '?')}")
    print(f"  Sources:     {', '.join(meta.get('sources', ['none']))}")
    print(f"\n  {'Entity Type':<25} {'Count':>6}")
    print(f"  {'-'*31}")
    type_breakdown = meta.get("type_breakdown", {})
    for t in sorted(type_breakdown.keys()):
        print(f"  {t:<25} {type_breakdown[t]:>6}")
    print(f"  {'-'*31}")
    print(f"  {'TOTAL':<25} {len(entities):>6}")

    # Relationship type breakdown
    rel_types: dict[str, int] = {}
    for r in relationships:
        rt = r.get("type", "unknown")
        rel_types[rt] = rel_types.get(rt, 0) + 1

    print(f"\n  {'Relationship Type':<25} {'Count':>6}")
    print(f"  {'-'*31}")
    for rt in sorted(rel_types.keys()):
        print(f"  {rt:<25} {rel_types[rt]:>6}")
    print(f"  {'-'*31}")
    print(f"  {'TOTAL':<25} {len(relationships):>6}")

    # Orphan check
    connected_ids = set()
    for r in relationships:
        connected_ids.add(r.get("source", ""))
        connected_ids.add(r.get("target", ""))
    orphans = [e.get("id", "") for e in entities if e.get("id", "") not in connected_ids]
    if orphans:
        print(f"\n  [!] Orphan entities ({len(orphans)}): {', '.join(orphans[:5])}")
        if len(orphans) > 5:
            print(f"    ... and {len(orphans) - 5} more")
    else:
        print(f"\n  [OK] All entities are connected")

    # Category breakdown (for product entities)
    categories: dict[str, int] = {}
    for e in entities:
        cat = e.get("category", "")
        if cat:
            categories[cat] = categories.get(cat, 0) + 1
    if categories:
        print(f"\n  {'Product Category':<30} {'Count':>6}")
        print(f"  {'-'*36}")
        for cat in sorted(categories.keys()):
            label = cat.replace("-", " ").title()
            print(f"  {label:<30} {categories[cat]:>6}")

    # Connectivity
    total_possible = len(entities) * (len(entities) - 1) // 2
    density = (len(relationships) / total_possible * 100) if total_possible > 0 else 0
    print(f"  Graph density: {density:.2f}%")

    print(f"{border}\n")


def show_entity_detail(ent: dict) -> None:
    """Print a single entity's details."""
    eid = ent.get("id", "")
    etype = ent.get("type", "unknown")
    ename = ent.get("name", eid)

    print(f"  [{etype.upper()}] {ename}")
    print(f"    ID: {eid}")
    for k, v in ent.items():
        if k in ("id", "type", "name", "discovered_at"):
            continue
        if isinstance(v, str) and v:
            print(f"    {k}: {v[:120]}")
        elif isinstance(v, (int, float)) and v:
            print(f"    {k}: {v}")


def show_query_result(result: dict) -> None:
    """Display query results."""
    query = result.get("query", "")
    matches = result.get("matched_entities", [])
    rels = result.get("relationships", [])
    connected = result.get("connected_entities", [])

    if not matches:
        print(f"  No entities found matching '{query}'")
        return

    print(f"\n  Query: '{query}'")
    print(f"  {'-'*50}")

    for ent in matches:
        show_entity_detail(ent)
        print()

    if rels:
        print(f"  Relationships ({len(rels)}):")
        for r in rels[:15]:
            src_name = r.get("source", "")
            tgt_name = r.get("target", "")
            rtype = r.get("type", "")
            print(f"    {src_name} --[{rtype}]-> {tgt_name}")
        if len(rels) > 15:
            print(f"    ... and {len(rels) - 15} more")
        print()

    if connected:
        print(f"  Connected entities ({len(connected)}):")
        for c in connected[:10]:
            print(f"    [{c.get('type', '?').upper()}] {c.get('name', c.get('id', ''))}")
        if len(connected) > 10:
            print(f"    ... and {len(connected) - 10} more")


def show_visualization(graph: dict) -> None:
    """Print a simple text-based visualization of the graph."""
    entities = graph.get("entities", [])
    relationships = graph.get("relationships", [])

    # Group entities by type
    by_type: dict[str, list[dict]] = {}
    for e in entities:
        t = e.get("type", "other")
        if t not in by_type:
            by_type[t] = []
        by_type[t].append(e)

    border = "=" * 60
    print(f"\n{border}")
    print(f"  Knowledge Graph - Text Visualization")
    print(f"{border}")

    # Print entity clusters
    for etype in sorted(by_type.keys()):
        items = by_type[etype]
        print(f"\n  > {etype.upper()} ({len(items)}):")
        for e in items[:8]:
            name = e.get("name", e.get("id", ""))
            print(f"      - {name[:70]}")
        if len(items) > 8:
            print(f"      ... and {len(items) - 8} more")

    # Print relationship clusters
    print(f"\n  > RELATIONSHIPS ({len(relationships)}):")
    rel_by_type: dict[str, list[dict]] = {}
    for r in relationships:
        rt = r.get("type", "related_to")
        if rt not in rel_by_type:
            rel_by_type[rt] = []
        rel_by_type[rt].append(r)

    for rt in sorted(rel_by_type.keys()):
        items = rel_by_type[rt]
        print(f"      [{rt}] - {len(items)} connection{_pluralize(len(items))}")
    print()


def export_graph(graph: dict, fmt: str) -> str:
    """Export graph to specified format."""
    fmt = fmt.lower()
    entities = graph.get("entities", [])
    relationships = graph.get("relationships", [])

    if fmt == "json":
        # Already JSON, just return formatted
        return json.dumps(graph, indent=2, ensure_ascii=False)

    elif fmt == "dot":
        # Graphviz DOT format
        lines = ['digraph DPBKnowledgeGraph {', '  rankdir=LR;', '  node [shape=box, style=filled, fillcolor="#E8F0FE"];']
        # Color by type
        type_colors = {
            "product": "#D5E8D4",
            "department": "#E8D5E8",
            "decision": "#FFF2CC",
            "campaign": "#DAE8FC",
            "content": "#E1D5E7",
            "milestone": "#FCE4D6",
            "pattern": "#D5E8D4",
            "improvement": "#F8CBDD",
            "system": "#CCCCCC",
            "metric": "#E2F0D9",
            "artifact": "#D5E8D4",
            "signal_source": "#E8D5E8",
        }
        for ent in entities:
            eid = ent.get("id", "")
            ename = ent.get("name", eid).replace('"', '\\"')
            etype = ent.get("type", "unknown")
            color = type_colors.get(etype, "#E8F0FE")
            lines.append(f'  "{eid}" [label="{ename}", fillcolor="{color}"];')

        lines.append("")
        for rel in relationships:
            src = rel.get("source", "")
            tgt = rel.get("target", "")
            rtype = rel.get("type", "related_to")
            if src and tgt:
                label = rtype.replace("_", " ").title()
                lines.append(f'  "{src}" -> "{tgt}" [label="{label}"];')

        lines.append("}")
        return "\n".join(lines)

    elif fmt == "csv":
        # CSV format: entity_id,entity_name,entity_type,rel_source,rel_target,rel_type
        lines = ["entity_id,entity_name,entity_type,rel_source,rel_target,rel_type"]
        ent_map = {e.get("id", ""): e for e in entities}
        for rel in relationships:
            src = rel.get("source", "")
            tgt = rel.get("target", "")
            rtype = rel.get("type", "")
            src_ent = ent_map.get(src, {})
            tgt_ent = ent_map.get(tgt, {})
            lines.append(f'"{src}","{src_ent.get("name", "")}","{src_ent.get("type", "")}","{tgt}","{tgt_ent.get("name", "")}","{rtype}"')
        return "\n".join(lines)

    else:
        return f"Unsupported export format: {fmt}. Supported: json, dot, csv"


def cleanup_orphans(graph: dict) -> dict:
    """Remove orphan entities (entities with no relationships and not a core type)."""
    entities = graph.get("entities", [])
    relationships = graph.get("relationships", [])

    connected_ids = set()
    for r in relationships:
        connected_ids.add(r.get("source", ""))
        connected_ids.add(r.get("target", ""))

    core_types = {"system", "department"}
    cleaned = [e for e in entities if e.get("id", "") in connected_ids or e.get("type", "") in core_types]
    orphans_removed = len(entities) - len(cleaned)

    if orphans_removed > 0:
        graph["entities"] = cleaned
        graph["meta"]["entity_count"] = len(cleaned)
        graph["meta"]["orphans_removed"] = orphans_removed
        print(f"  [OK] Removed {orphans_removed} orphan{_pluralize(orphans_removed)}")

    return graph


# ── Main CLI ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Business Knowledge Graph for Digital-Products-Business"
    )
    parser.add_argument("--build", action="store_true", help="Rebuild graph from all sources")
    parser.add_argument("--sync", action="store_true", help="Quick daily sync (alias for --build)")
    parser.add_argument("--stats", action="store_true", help="Show graph statistics")
    parser.add_argument("--query", type=str, metavar="TERM", help="Query entities by name/type")
    parser.add_argument("--path", nargs=2, metavar=("FROM", "TO"), help="Shortest path between entities")
    parser.add_argument("--visualize", action="store_true", help="Text visualization of graph")
    parser.add_argument("--export", type=str, metavar="FORMAT", choices=["json", "dot", "csv"],
                        help="Export graph format")
    parser.add_argument("--category", type=str, metavar="CAT",
                        help="Filter by product category (e.g., notion-templates, design-assets)")
    parser.add_argument("--clean", action="store_true", help="Remove orphan entities")
    parser.add_argument("--quiet", action="store_true", help="Minimal output")

    args = parser.parse_args()

    # No args = show stats
    if len(sys.argv) == 1:
        args.stats = True

    # ── Build/Sync ────────────────────────────────────────────────────────
    if args.build or args.sync:
        if not args.quiet:
            print(f"\n{'='*55}")
            print(f"  Building Knowledge Graph...")
            print(f"{'='*55}")
        graph = build_graph(verbose=not args.quiet)
        if args.clean:
            graph = cleanup_orphans(graph)
        _write_json(KNOWLEDGE_GRAPH_FILE, graph)
        if not args.quiet:
            meta = graph.get("meta", {})
            print(f"\n  [OK] Graph built: {meta.get('entity_count', 0)} entities, "
                  f"{meta.get('relationship_count', 0)} relationships "
                  f"({', '.join(meta.get('sources', ['?']))})\n")
        return

    # Load graph for read operations
    graph = load_graph()

    # ── Stats ─────────────────────────────────────────────────────────────
    if args.stats:
        show_stats(graph)
        return

    # ── Category filter (list products by category or filter query) ──────
    if args.category:
        cat = args.category.lower().replace(" ", "-")
        matching = [e for e in graph.get("entities", [])
                    if e.get("category", "").lower().replace(" ", "-") == cat]
        if not matching:
            print(f"\n  No products found in category '{args.category}'")
            print(f"  Available categories:")
            cats = set()
            for e in graph.get("entities", []):
                c = e.get("category", "")
                if c:
                    cats.add(c)
            for c in sorted(cats):
                print(f"    - {c}")
            return
        print(f"\n  Products in '{args.category}' ({len(matching)}):")
        print(f"  {'-'*50}")
        for e in matching:
            price = e.get("price", 0)
            status = e.get("status", "?")
            ptype = e.get("product_type", "")
            tags = e.get("tags", [])
            tag_str = f" [{', '.join(tags[:4])}]" if tags else ""
            print(f"  {e.get('name', '?')[:55]:55s} | ${price:<5} | {status:<10}{tag_str}")
        return

    # ── Query ─────────────────────────────────────────────────────────────
    if args.query:
        result = query_entity(graph, args.query)
        show_query_result(result)
        return

    # ── Path ──────────────────────────────────────────────────────────────
    if args.path:
        from_ent, to_ent = args.path
        path = shortest_path(graph, from_ent, to_ent)
        if path and "error" not in path[0]:
            print(f"\n  Path: '{from_ent}' -> '{to_ent}'")
            print(f"  {'-'*50}")
            for i, step in enumerate(path, 1):
                print(f"  {i}. [{step.get('relationship', '?')}]")
                print(f"     {step.get('from_name', step.get('from', '?'))[:60]}")
                print(f"     -> {step.get('to_name', step.get('to', '?'))[:60]}")
                if i < len(path):
                    print()
        else:
            err = path[0].get("error", path[0].get("message", "Unknown error")) if path else "No path found"
            print(f"  {err}")
        return

    # ── Visualize ─────────────────────────────────────────────────────────
    if args.visualize:
        show_visualization(graph)
        return

    # ── Export ────────────────────────────────────────────────────────────
    if args.export:
        output = export_graph(graph, args.export)
        print(output)
        return

    # ── Clean ─────────────────────────────────────────────────────────────
    if args.clean:
        graph = cleanup_orphans(graph)
        _write_json(KNOWLEDGE_GRAPH_FILE, graph)
        return


if __name__ == "__main__":
    main()
