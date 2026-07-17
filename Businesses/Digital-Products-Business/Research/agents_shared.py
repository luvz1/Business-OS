"""Shared Agent Infrastructure — unified adapter for all 25 Research Agents.

Provides common functionality that every agent imports:
  - LLM provider chain (NVIDIA NIM → fallback)
  - Evidence store read/merge/write (thread-safe within single process)
  - MCP tool bootstrapping (Playwright + Firecrawl)
  - CLI argument parsing (topic, force, quick, skip-mcp)
  - Banner printing, file saving, status reporting

Usage:
    from agents_shared import (
        AgentContext, research_banner, get_evidence_store, update_evidence_store,
        build_provider, save_output, run_cli, parse_cli, DEFAULT_TOPIC
    )
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import sys as _sys

ROOT = Path(__file__).resolve().parent.parent.parent.parent  # Business-OS root
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
RESEARCH_DIR = BUSINESS_DIR / "Research"
EVIDENCE_STORE = RESEARCH_DIR / "evidence-store.json"

DEFAULT_TOPIC = "nervous system regulation anxiety relief"


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


# ── CLI Parsing ──────────────────────────────────────────────────────────────

def parse_cli(description: str, default_topic: str = DEFAULT_TOPIC) -> argparse.Namespace:
    """Standard CLI argument parser for all research agents."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--topic", "-t", default=default_topic,
                        help=f"Research topic (default: {default_topic})")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip slower phases for faster runs")
    parser.add_argument("--skip-mcp", action="store_true",
                        help="Skip MCP tools, use LLM only")
    parser.add_argument("--days", type=int, default=7,
                        help="Lookback window in days (default: 7)")
    return parser.parse_args()


def run_cli(entry_func, description: str, default_topic: str = DEFAULT_TOPIC, **kwargs):
    """Parse args and run async entry function. Returns result dict."""
    args = parse_cli(description, default_topic)
    return asyncio.run(entry_func(args, **kwargs))


# ── Banner ───────────────────────────────────────────────────────────────────

def research_banner(agent_name: str, topic: str, phases: list, mode: str = "Full"):
    """Print standardized execution banner."""
    print()
    print("=" * 60)
    print(f"  {agent_name}")
    print(f"  Phase 1 — Research Department")
    print("=" * 60)
    print(f"  Started: {now_iso()}")
    print(f"  Topic:   {topic}")
    print(f"  Mode:    {mode}")
    print(f"  Phases:  {', '.join(phases)}")
    print()


# ── Evidence Store ────────────────────────────────────────────────────────────

def get_evidence() -> dict:
    """Load evidence store (thread-safe for single process)."""
    if EVIDENCE_STORE.exists():
        try:
            return json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {"observations": [], "competitors": [], "sources_consulted": [],
            "status": {"research_complete": False, "observations_count": 0, "last_updated": now_iso()}}


def save_evidence(data: dict) -> bool:
    """Save evidence store."""
    try:
        obs = data.get("observations", [])
        data.setdefault("status", {})["observations_count"] = len(obs)
        data.setdefault("status", {})["last_updated"] = today_str()
        EVIDENCE_STORE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True
    except OSError:
        return False


def add_observation(evidence: dict, text: str, theme: str, source: str = "",
                    confidence: str = "MEDIUM", frequency: str = "MEDIUM") -> bool:
    """Add an observation with dedup by raw text."""
    existing = {o.get("raw_quote", "") for o in evidence.get("observations", [])}
    if text in existing:
        return False
    evidence.setdefault("observations", []).append({
        "raw_quote": text,
        "theme": theme,
        "frequency": frequency,
        "confidence": confidence,
        "source": source or "unknown",
        "source_url": "",
        "evidence_snippet": text[:200],
        "date_collected": today_str(),
        "status": "HYPOTHESIS",
    })
    return True


def add_competitor(evidence: dict, name: str, **fields) -> bool:
    """Add/update competitor record."""
    for c in evidence.setdefault("competitors", []):
        if c.get("name", "").lower() == name.lower():
            c.update(fields)
            c["last_verified"] = today_str()
            return True
    evidence["competitors"].append({
        "name": name, "last_verified": today_str(), "confidence": "MEDIUM",
        "status": "HYPOTHESIS", "source": "", **fields,
    })
    return True


# ── LLM Provider ──────────────────────────────────────────────────────────────

def build_provider() -> tuple:
    """Build an AsyncOpenAI client with provider fallback via NVIDIA NIM.

    Returns (client, model_name, provider_name) for the first working provider.
    """
    from openai import AsyncOpenAI

    providers = [
        {"name": "Qwen 3.5 122B",          "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "qwen/qwen3.5-122b-a10b"},
        {"name": "NVIDIA Llama 3.3 70B",    "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "meta/llama-3.3-70b-instruct"},
        {"name": "NVIDIA Mixtral 8x7B",     "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "mistralai/mixtral-8x7b-instruct-v0.1"},
    ]

    nv_key = (os.environ.get("NVIDIA_API_KEY_RESEARCH", "")
              or os.environ.get("NVIDIA_API_KEY", "")
              or os.environ.get("OPENAI_API_KEY", ""))
    for p in providers:
        if not nv_key:
            continue
        try:
            client = AsyncOpenAI(api_key=nv_key, base_url=p["url"])
            return client, p["model"], p["name"]
        except Exception:
            continue

    raise RuntimeError(
        "No working LLM provider. Set NVIDIA_API_KEY_RESEARCH in .env"
    )


def call_llm(prompt: str, system_prompt: str = "", temp: float = 0.5,
             max_tokens: int = 4096) -> Optional[str]:
    """Synchronous LLM call with provider fallback."""
    from openai import OpenAI
    from research_base import get_providers

    for p in get_providers():
        if not p["api_key"]:
            continue
        try:
            client = OpenAI(api_key=p["api_key"], base_url=p["base_url"])
            msgs = []
            if system_prompt:
                msgs.append({"role": "system", "content": system_prompt})
            msgs.append({"role": "user", "content": prompt})
            resp = client.chat.completions.create(
                model=p["model"], messages=msgs,
                temperature=temp, max_tokens=max_tokens,
            )
            content = resp.choices[0].message.content
            if content:
                return content
        except Exception as e:
            print(f"  [{p['name']}] Error: {e}")
            continue
    return None


def call_llm_json(prompt: str, system_prompt: str = "", temp: float = 0.3,
                   max_tokens: int = 4096) -> Optional[dict]:
    """Call LLM and parse JSON response."""
    import re
    result = call_llm(prompt, system_prompt, temp, max_tokens)
    if not result:
        return None
    result = re.sub(r'^```(?:json)?\s*', '', result.strip())
    result = re.sub(r'\s*```$', '', result)
    try:
        return json.loads(result)
    except json.JSONDecodeError:
        return None


# ── MCP Bootstrap ────────────────────────────────────────────────────────────

async def bootstrap_mcp(skip: bool = False) -> list:
    """Initialize MCP toolsets (Playwright + Firecrawl) for agents.

    Returns a list of MCP toolset objects.
    """
    if skip:
        print("  [SKIP] MCP tools disabled (--skip-mcp)")
        return []

    toolsets = []
    try:
        from pydantic_ai.mcp import StdioTransport, FastMCPClient, MCPToolset
    except ImportError:
        print("  [!] pydantic_ai.mcp not available — skip MCP or install pydantic-ai")
        return []

    # Playwright MCP
    try:
        transport = StdioTransport(command="npx", args=["@playwright/mcp"])
        client = FastMCPClient(transport)
        toolsets.append(MCPToolset(client, id="playwright"))
        print("  [OK] Playwright MCP connected")
    except Exception as e:
        print(f"  [!] Playwright MCP unavailable: {e}")

    # Firecrawl MCP
    fc_key = (os.environ.get("FIRECRAWL_API_KEY", "")
              or os.environ.get("FIRECRAWL_API_KEY", ""))
    if fc_key:
        try:
            transport = StdioTransport(
                command="npx", args=["firecrawl-mcp"],
                env={"FIRECRAWL_API_KEY": fc_key}
            )
            client = FastMCPClient(transport)
            toolsets.append(MCPToolset(client, id="firecrawl"))
            print("  [OK] Firecrawl MCP connected")
        except Exception as e:
            print(f"  [!] Firecrawl MCP unavailable: {e}")
    else:
        print("  [!] Firecrawl skipped (no FIRECRAWL_API_KEY)")

    return toolsets


# ── File Output ──────────────────────────────────────────────────────────────

def save_output(agent_dir: str, filename: str, content: str) -> Path:
    """Save agent output to its output directory."""
    out_dir = RESEARCH_DIR / agent_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / filename
    path.write_text(content, encoding="utf-8")
    return path


def status_report(agent_name: str, files: list, evidence_added: int = 0):
    """Print completion status."""
    print()
    print("=" * 60)
    print(f"  [DONE] {agent_name}")
    print(f"  Files produced:")
    for f in files:
        print(f"    - {f}")
    if evidence_added:
        print(f"  Evidence store: {evidence_added} new entries")
    print("=" * 60)
    print()


# ── Agent Execution Helper (synchronous) ─────────────────────────────────────

def execute_agent_phases(agent_name: str, topic: str, phases: list) -> dict:
    """Execute multi-phase research using synchronous LLM calls.

    Each phase is a (phase_name, prompt_template) tuple.
    Returns dict of {phase_name: phase_result}.
    """
    from research_base import agent_execution_banner, load_evidence, save_evidence, add_observation

    agent_execution_banner(agent_name, topic, [p[0] for p in phases])
    evidence = load_evidence()
    results = {}

    for phase_name, prompt_template in phases:
        print(f"\n  -- Phase: {phase_name} --")
        prompt = prompt_template.replace("{topic}", topic)

        result = call_llm_json(prompt, task=agent_name.lower().replace(" ", "_"),
                                temperature=0.4)
        if result:
            if isinstance(result, list):
                for item in result:
                    add_observation(evidence, json.dumps(item),
                                    f"{agent_name.lower().replace(' ', '_')}",
                                    source=agent_name,
                                    confidence=item.get("confidence", "MEDIUM"))
                results[phase_name] = result
            else:
                results[phase_name] = result
                if "observations" in result:
                    for o in result["observations"]:
                        txt = o.get("text", o.get("raw_quote", json.dumps(o)))
                        add_observation(evidence, txt, f"{agent_name}{phase_name}",
                                        source=agent_name)
            print(f"    -> Collected data")
        else:
            print(f"    -> No data (LLM unavailable)")
        print()

    save_evidence(evidence)
    print(f"  {agent_name} complete.")
    return results


# ── Async agent: create pydantic AI agent with MCP ──────────────────────────

async def build_async_agent(mcp_servers: list, system_prompt: str):
    """Build a PydanticAI Agent with provider fallback."""
    from pydantic_ai import Agent
    from pydantic_ai.providers.openai import OpenAIProvider
    from pydantic_ai.models.openai import OpenAIChatModel
    from openai import AsyncOpenAI

    nv_key = os.environ.get("NVIDIA_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "")
    providers = [
        {"name": "Qwen 3.5 122B",          "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "qwen/qwen3.5-122b-a10b"},
        {"name": "NVIDIA Llama 3.3 70B",    "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "meta/llama-3.3-70b-instruct"},
        {"name": "NVIDIA Mixtral 8x7B",     "key": "NVIDIA_API_KEY",
         "url": "https://integrate.api.nvidia.com/v1",
         "model": "mistralai/mixtral-8x7b-instruct-v0.1"},
    ]

    errors = []
    for p in providers:
        if not os.environ.get(p["key"], ""):
            errors.append(f"{p['name']}: no API key")
            continue
        try:
            client = AsyncOpenAI(api_key=os.environ[p["key"]], base_url=p["url"])
            await client.chat.completions.create(
                model=p["model"], messages=[{"role": "user", "content": "test"}], max_tokens=1,
            )
            provider = OpenAIProvider(openai_client=client)
            model = OpenAIChatModel(p["model"], provider=provider)
            print(f"  [OK] LLM: {p['name']} ({p['model']})")
            return Agent(model, toolsets=mcp_servers or None, system_prompt=system_prompt)
        except Exception as e:
            errors.append(f"{p['name']}: {e}")
            continue

    raise RuntimeError(
        f"All LLM providers failed:\n  " + "\n  ".join(errors) +
        "\nSet NVIDIA_API_KEY in .env"
    )
