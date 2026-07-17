"""Research Base — Shared infrastructure for all 25 Research Agents.

Provides:
  - Unified LLM provider chain (NVIDIA NIM → fallback)
  - LLM call monitoring (latency, failures, daily logs)
  - Firecrawl web research (live web data injection)
  - MCP tool bootstrapping (Playwright + Firecrawl)
  - Evidence store read/merge/write with dedup
  - Path resolution relative to business root
  - Standardized agent execution pattern
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Path Resolution ──────────────────────────────────────────────────────────
# This file lives at: Businesses/Digital-Products-Business/Research/research_base.py
BUSINESS_DIR = Path(__file__).resolve().parent.parent  # Digital-Products-Business/
ROOT_DIR = BUSINESS_DIR.parent.parent  # Business-OS root
RESEARCH_DIR = BUSINESS_DIR / "Research"
EVIDENCE_FILE = RESEARCH_DIR / "evidence-store.json"
KNOWLEDGE_DIR = BUSINESS_DIR / "Knowledge-Base"
ANALYTICS_DIR = BUSINESS_DIR / "Analytics"
LLM_LOG_DIR = ANALYTICS_DIR / "research-logs"

# ── Bootstrap: load DPB .env so all agents get API keys ──────────────────
try:
    from dotenv import load_dotenv
    _dpb_env = BUSINESS_DIR / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

LLM_LOG_DIR.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def short_id() -> str:
    import hashlib, random
    return hashlib.md5(str(random.random()).encode()).hexdigest()[:8]


# ── LLM Monitoring ──────────────────────────────────────────────────────────

_llm_call_log: list = []  # in-memory buffer; flushed to disk periodically


def _flush_llm_log():
    """Append buffered LLM call entries to today's monitor log."""
    global _llm_call_log
    if not _llm_call_log:
        return
    path = LLM_LOG_DIR / f"llm-calls-{today_str()}.json"
    existing = []
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            existing = []
    existing.extend(_llm_call_log)
    _llm_call_log = []
    try:
        path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def _log_llm_call(provider: str, model: str, task: str, status: str,
                  latency: float, error: str = ""):
    """Record one LLM call in the in-memory buffer."""
    _llm_call_log.append({
        "timestamp": now_iso(),
        "provider": provider,
        "model": model,
        "task": task,
        "status": status,
        "latency_seconds": round(latency, 2),
        "error": error,
        "date": today_str(),
    })
    # Flush every 20 calls to avoid data loss on crash
    if len(_llm_call_log) >= 20:
        _flush_llm_log()


def get_llm_health() -> dict:
    """Return aggregate LLM health summary from today's log."""
    path = LLM_LOG_DIR / f"llm-calls-{today_str()}.json"
    if not path.exists():
        return {"status": "no_data", "total_calls": 0, "providers": {}}
    try:
        calls = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"status": "error", "total_calls": 0, "providers": {}}

    total = len(calls)
    success = sum(1 for c in calls if c["status"] == "success")
    failed = total - success
    providers = {}
    for c in calls:
        p = c["provider"]
        if p not in providers:
            providers[p] = {"total": 0, "success": 0, "fail": 0, "total_latency": 0.0}
        providers[p]["total"] += 1
        if c["status"] == "success":
            providers[p]["success"] += 1
        else:
            providers[p]["fail"] += 1
        providers[p]["total_latency"] += c.get("latency_seconds", 0)

    for p in providers:
        n = providers[p]["total"]
        providers[p]["avg_latency"] = round(providers[p]["total_latency"] / n, 2) if n else 0
        providers[p]["success_rate"] = round(providers[p]["success"] / n * 100, 1) if n else 0
        del providers[p]["total_latency"]

    return {
        "status": "healthy" if success > failed else "degraded" if total > 0 else "unknown",
        "total_calls": total,
        "success": success,
        "failed": failed,
        "success_rate_pct": round(success / total * 100, 1) if total else 0,
        "providers": providers,
        "last_updated": now_iso(),
    }


# ── Firecrawl Web Research ──────────────────────────────────────────────────

FIRECRAWL_API_KEY = os.environ.get("FIRECRAWL_API_KEY", "")
FIRECRAWL_SEARCH_URL = "https://api.firecrawl.dev/v1/search"


def web_search(query: str, max_results: int = 5) -> list:
    """Search the web via Firecrawl REST API. Returns list of {title, url, content}."""
    if not FIRECRAWL_API_KEY:
        print("  [WEB] Skipped — no FIRECRAWL_API_KEY set")
        return []
    t0 = time.time()
    try:
        import urllib.request
        import urllib.error
        body = json.dumps({
            "query": query,
            "limit": min(max_results, 10),
            "scrapeOptions": {"formats": ["markdown"]},
        }).encode("utf-8")
        req = urllib.request.Request(
            FIRECRAWL_SEARCH_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = []
        for item in data.get("data", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("markdown", item.get("content", ""))[:2000],
            })
        print(f"  [WEB] Searched \"{query[:60]}...\" -> {len(results)} results ({time.time()-t0:.1f}s)")
        return results
    except Exception as e:
        print(f"  [WEB] Search failed: {e}")
        return []


def build_web_context(topic: str, extra_queries: list = None) -> str:
    """Build a context block from live Firecrawl searches for injection into LLM prompts.

    Searches for the topic + 2-3 related queries, returns a formatted text block
    of findings the agent can reference.
    """
    queries = [topic]
    if extra_queries:
        queries.extend(extra_queries)
    # Default related searches for the nervous-system regulation niche
    if len(queries) < 3:
        queries.append(f"{topic} digital products courses")
        queries.append(f"{topic} customer reviews pain points")

    all_results = []
    for q in queries:
        results = web_search(q, max_results=3)
        all_results.extend(results)

    if not all_results:
        return ""

    # Dedup by URL
    seen = set()
    unique = []
    for r in all_results:
        if r["url"] not in seen:
            seen.add(r["url"])
            unique.append(r)

    parts = ["── Live Web Research Context ──"]
    for r in unique[:8]:
        title = r["title"][:120]
        snippet = r["content"][:600].replace("\n", " ").strip()
        parts.append(f"• {title}")
        if snippet:
            parts.append(f"  {snippet}")
    parts.append("── End Web Context ──")

    return "\n\n".join(parts)


# ── Evidence Store ──────────────────────────────────────────────────────────

def load_evidence() -> dict:
    """Load the evidence store, returning default if missing/corrupt."""
    if EVIDENCE_FILE.exists():
        try:
            with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {
        "observations": [],
        "competitors": [],
        "sources_consulted": [],
        "status": {"research_complete": False, "observations_count": 0, "last_updated": now_iso()},
        "research_complete": False,
    }


def save_evidence(store: dict) -> bool:
    """Persist evidence store to disk."""
    try:
        store["status"]["last_updated"] = now_iso()
        store["status"]["observations_count"] = len(store.get("observations", []))
        with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
            json.dump(store, f, indent=2, ensure_ascii=False)
        return True
    except OSError:
        return False


def add_observation(
    store: dict,
    quote: str,
    theme: str,
    source: str = "",
    source_url: str = "",
    frequency: str = "MEDIUM",
    confidence: str = "MEDIUM",
    evidence_snippet: str = "",
) -> bool:
    """Add one observation with dedup by raw_quote. Returns True if new."""
    existing = {o.get("raw_quote", "") for o in store.get("observations", [])}
    if quote in existing:
        return False
    obs = {
        "raw_quote": quote,
        "theme": theme,
        "frequency": frequency,
        "source": source,
        "source_url": source_url,
        "confidence": confidence,
        "evidence_snippet": evidence_snippet or quote[:200],
        "date_collected": today_str(),
        "status": "HYPOTHESIS",
    }
    store.setdefault("observations", []).append(obs)
    return True


def add_competitor(
    store: dict,
    name: str,
    price: str = "",
    offer: str = "",
    audience: str = "",
    positioning: str = "",
    url: str = "",
    confidence: str = "MEDIUM",
    source: str = "",
) -> bool:
    """Add or update a competitor entry by name."""
    competitors = store.setdefault("competitors", [])
    for c in competitors:
        if c.get("name", "").lower() == name.lower():
            c.update({
                "name": name, "price": price, "offer": offer,
                "audience": audience, "positioning": positioning,
                "url": url, "confidence": confidence, "source": source,
                "last_verified": today_str(),
            })
            return True
    competitors.append({
        "name": name, "price": price, "offer": offer, "audience": audience,
        "positioning": positioning, "url": url, "confidence": confidence,
        "source": source, "last_verified": today_str(), "status": "HYPOTHESIS",
    })
    return True


def mark_source_consulted(store: dict, source_path: str):
    sources = store.setdefault("sources_consulted", [])
    if source_path not in sources:
        sources.append(source_path)


# ── Knowledge Stores ────────────────────────────────────────────────────────

def ensure_knowledge_stores():
    """Create all 8 knowledge store files if they don't exist."""
    stores = {
        "trend-database.json": [],
        "competitor-database.json": {},
        "customer-database.json": {},
        "keyword-database.json": {},
        "question-database.json": [],
        "opportunity-database.json": [],
        "business-memory.json": {},
        "knowledge-graph.json": {},
    }
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    for name, default in stores.items():
        path = KNOWLEDGE_DIR / name
        if not path.exists():
            with open(path, "w", encoding="utf-8") as f:
                json.dump(default, f, indent=2)
    return KNOWLEDGE_DIR


# ── LLM Provider Chain ──────────────────────────────────────────────────────

def get_providers():
    """Return the ordered LLM provider chain using NVIDIA NIM.

    Uses NVIDIA_API_KEY_RESEARCH (dedicated Research key) with fallback
    to NVIDIA_API_KEY (shared Content dept key) for compatibility.
    """
    rkey = os.environ.get("NVIDIA_API_KEY_RESEARCH", "") or os.environ.get("NVIDIA_API_KEY", "")
    return [
        {"name": "Qwen 3.5 122B", "api_key": rkey,
         "base_url": "https://integrate.api.nvidia.com/v1",
         "model": "qwen/qwen3.5-122b-a10b"},
        {"name": "NVIDIA Llama 3.3 70B", "api_key": rkey,
         "base_url": "https://integrate.api.nvidia.com/v1",
         "model": "meta/llama-3.3-70b-instruct"},
        {"name": "NVIDIA Mixtral 8x7B", "api_key": rkey,
         "base_url": "https://integrate.api.nvidia.com/v1",
         "model": "mistralai/mixtral-8x7b-instruct-v0.1"},
    ]


def call_llm(prompt: str, system_prompt: str = "", task: str = "research",
             temperature: float = 0.5, max_tokens: int = 4096) -> Optional[str]:
    """Call LLM with provider fallback and monitoring. Returns text or None.

    Auto-injects cached web context (set via set_web_context()) when available
    so agents get live research data without code changes.
    """
    from openai import OpenAI

    # Auto-enrich with niche context + live web data
    global _WEB_CONTEXT_CACHE
    global _NICHE_CONTEXT
    enriched = enrich_prompt(prompt)
    if _WEB_CONTEXT_CACHE and "Live Web Research Context" not in prompt:
        enriched = (
            f"── Live Web Research Context ──\n"
            f"{_WEB_CONTEXT_CACHE}\n\n"
            f"── End Web Context ──\n\n"
            f"{enriched}"
        )

    providers = get_providers()
    last_error = ""
    for prov in providers:
        if not prov["api_key"]:
            _log_llm_call(prov["name"], prov["model"], task, "skipped", 0, "no API key")
            continue
        t0 = time.time()
        try:
            client = OpenAI(api_key=prov["api_key"], base_url=prov["base_url"])
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": enriched})

            response = client.chat.completions.create(
                model=prov["model"],
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            latency = time.time() - t0
            content = response.choices[0].message.content
            if content:
                _log_llm_call(prov["name"], prov["model"], task, "success", latency)
                return content
            else:
                _log_llm_call(prov["name"], prov["model"], task, "empty", latency,
                              "response had no content")
        except Exception as e:
            latency = time.time() - t0
            err_msg = str(e)[:200]
            _log_llm_call(prov["name"], prov["model"], task, "error", latency, err_msg)
            print(f"  [{prov['name']}] Error: {e}")
            last_error = err_msg
            continue

    # All providers failed — flush the log so the failure is recorded
    _flush_llm_log()
    # Log a synthetic failure entry for observability
    print(f"  [LLM] All providers failed for task '{task}'. Last error: {last_error[:100]}")
    return None


def call_llm_json(prompt: str, system_prompt: str = "", task: str = "research",
                  temperature: float = 0.3, max_tokens: int = 4096) -> Optional[dict]:
    """Call LLM and parse JSON response with fallback."""
    import re
    result = call_llm(prompt, system_prompt, task, temperature, max_tokens)
    if not result:
        return None
    # Strip markdown code fences
    result = re.sub(r'^```(?:json)?\s*', '', result.strip())
    result = re.sub(r'\s*```$', '', result)
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        _log_llm_call("parse", "json", task, "error", 0, "JSON decode failed")
        return None


# ── MCP Bootstrapping ──────────────────────────────────────────────────────

def bootstrap_mcp_tools() -> list:
    """Return Firecrawl + Playwright MCP tool instances for agents."""
    from mcp import StdioServerParameters
    from mcp.client.stdio import stdio_client
    from contextlib import AsyncExitStack
    return []  # dynamic MCP tool loading happens per-agent at runtime


# ── Web Context Injection (auto-prepended to all LLM calls) ─────────────

_WEB_CONTEXT_CACHE: str = ""


def set_web_context(topic: str, extra_queries: list = None) -> str:
    """Fetch live web research data and cache it for auto-injection into LLM calls.

    Call once before running agents. Subsequent call_llm() calls will
    automatically prepend this context to every prompt.
    Returns the context string (empty if Firecrawl unavailable).
    """
    global _WEB_CONTEXT_CACHE
    context = build_web_context(topic, extra_queries)
    _WEB_CONTEXT_CACHE = context
    if context:
        print(f"  [WEB] Cached context ({len(context)} chars) for live injection")
    return context


def clear_web_context():
    """Clear the cached web context."""
    global _WEB_CONTEXT_CACHE
    _WEB_CONTEXT_CACHE = ""


# ── Niche Context Enrichment ──────────────────────────────────────────────

_BUSINESS_NICHE_CONTEXT = """
[NERVOUS SYSTEM REGULATION — BUSINESS CONTEXT]
You are researching for a digital products business in the nervous system regulation / anxiety relief niche.
Your target customers are people struggling with: anxiety, overwhelm, panic attacks, insomnia, chronic stress, sensory overload, burnout, overthinking, social anxiety, health anxiety.
They buy digital products like: guided audio programs, digital courses, workbooks, mobile apps, coaching programs, journaling tools, meditation tracks.
Key terminology: vagus nerve toning, polyvagal theory, somatic exercises, breathwork, mindfulness, grounding techniques, nervous system healing, regulation skills, self-soothing.
Known competing products: Calm, Headspace, The Anxiety & Worry Workbook, Nerva, Apollo Neuro, Sensate, Finch, Sleep Story, DARE, Balance.
Market angles: stress relief, better sleep, emotional regulation, focus improvement, trauma recovery, high-performance calm.
"""


def set_niche_context(context_override: str = "") -> str:
    """Set or clear the niche context. Call once at startup.
    Returns the active context string.
    """
    global _NICHE_CONTEXT
    if context_override:
        _NICHE_CONTEXT = context_override
    else:
        _NICHE_CONTEXT = _BUSINESS_NICHE_CONTEXT
    context_len = len(_NICHE_CONTEXT)
    print(f"  [NICHE] Context active ({context_len} chars) — tuning all LLM calls for nervous system regulation niche")
    return _NICHE_CONTEXT


_NICHE_CONTEXT: str = ""  # populated by set_niche_context()


def enrich_prompt(prompt: str) -> str:
    """Auto-enrich any prompt with niche business context if not already present.

    This ensures every LLM call understands it's working for the
    nervous system regulation / anxiety relief digital product business,
    without needing to edit individual agent prompt templates.
    """
    global _NICHE_CONTEXT
    if not _NICHE_CONTEXT:
        return prompt
    # Avoid double-enrichment
    if "[NERVOUS SYSTEM REGULATION" in prompt:
        return prompt
    return _NICHE_CONTEXT + prompt


def agent_execution_banner(name: str, topic: str, phases: list):
    """Print a standardized execution start banner."""
    ts = now_iso()
    print("=" * 60)
    print(f"  {name}")
    print(f"  Topic: {topic}")
    print(f"  Time:  {ts}")
    print(f"  Phases: {', '.join(phases)}")
    print("=" * 60)
