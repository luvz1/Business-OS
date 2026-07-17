#!/usr/bin/env python3
"""
Unified Agent Runner — execute any of the 25 Research Department agents by name.

Usage:
    python agent_runner.py --agent market-research --topic "nervous system regulation"
    python agent_runner.py --agent competitor-intelligence --topic "anxiety relief"
    python agent_runner.py --list                                  # List all agents
    python agent_runner.py --all --topic "nervous system"          # Run ALL agents (sequential)
"""

import argparse
import importlib.util
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent.parent  # Business-OS
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
RESEARCH_DIR = BUSINESS_DIR / "Research"
sys.path.insert(0, str(RESEARCH_DIR))

# ── Agent Registry ───────────────────────────────────────────────────────────
# Maps agent_name -> (module_path, description, type)
# type: "executable" = existing agent.py with async/run interface
#        "template"  = new agent using research_base synchronous pattern

AGENTS = {
    # ── Phase 1 — executable agents (5 existing) ──
    "competitor-intelligence": ("competitor-intelligence-agent/agent.py", "Competitor competitive analysis (async, 4-phase)", "executable"),
    "deep-research":          ("deep-research-agent/agent.py", "Deep market research (async, 4-phase)", "executable"),
    "social-intelligence":    ("social-intelligence-agent/agent.py", "Social media monitoring (async)", "executable"),
    "voice-of-customer":      ("voice-of-customer-agent/agent.py", "Customer persona & pain point synthesis (async)", "executable"),
    "comment-mining":         ("comment-mining-agent/agent.py", "Comment section intelligence (async)", "executable"),

    # ── Phase 2 — synchronous template agents (20 new) ──
    "market-research":        ("market-research-agent/agent.py", "Market sizing & segment analysis", "template"),
    "customer-research":      ("customer-research-agent/agent.py", "Deep customer persona research", "template"),
    "product-opportunity":    ("product-opportunity-agent/agent.py", "Product gap & opportunity identification", "template"),
    "trend-research":         ("trend-research-agent/agent.py", "Multi-platform trend monitoring", "template"),
    "keyword-research":       ("keyword-research-agent/agent.py", "Keyword extraction & intent scoring", "template"),
    "google-search":          ("google-search-agent/agent.py", "Google SERP analysis & featured snippets", "template"),
    "reddit-research":        ("reddit-research-agent/agent.py", "Reddit thread & sentiment analysis", "template"),
    "pinterest-research":     ("pinterest-research-agent/agent.py", "Pinterest trend & board strategy", "template"),
    "youtube-research":       ("youtube-research-agent/agent.py", "YouTube channel & video analysis", "template"),
    "tiktok-trend":           ("tiktok-trend-agent/agent.py", "TikTok trend & format analysis", "template"),
    "amazon-book-research":   ("amazon-book-research-agent/agent.py", "Amazon book market intelligence", "template"),
    "gumroad-research":       ("gumroad-research-agent/agent.py", "Gumroad product & pricing research", "template"),
    "etsy-research":          ("etsy-research-agent/agent.py", "Etsy marketplace trend research", "template"),
    "appsumo-research":       ("appsumo-research-agent/agent.py", "AppSumo deal & category analysis", "template"),
    "seo-research":           ("seo-research-agent/agent.py", "SEO keyword gap & content audit", "template"),
    "question-research":      ("question-research-agent/agent.py", "Customer question harvesting & classification", "template"),
    "pain-point-research":    ("pain-point-research-agent/agent.py", "Pain point mining & severity assessment", "template"),
    "review-mining":          ("review-mining-agent/agent.py", "Product review sentiment & feature extraction", "template"),
    "community-intelligence": ("community-intelligence-agent/agent.py", "Online community monitoring & mapping", "template"),
    "search-intent":          ("search-intent-agent/agent.py", "Search intent classification & mapping", "template"),
    "social-listening":       ("social-listening-agent/agent.py", "Social media mention & trend scanning", "template"),
    "news-monitoring":        ("news-monitoring-agent/agent.py", "News source scanning & impact assessment", "template"),
    "ai-industry-monitoring": ("ai-industry-monitoring-agent/agent.py", "AI industry development scanning", "template"),
}

CATEGORIES = {
    "Market Intelligence":      ["market-research", "trend-research", "google-search", "seo-research", "search-intent"],
    "Competitor & Product":     ["competitor-intelligence", "product-opportunity", "deep-research", "amazon-book-research"],
    "Platform Research":        ["reddit-research", "pinterest-research", "youtube-research", "tiktok-trend"],
    "Marketplace Research":     ["gumroad-research", "etsy-research", "appsumo-research"],
    "Customer Intelligence":    ["voice-of-customer", "customer-research", "keyword-research", "question-research", "pain-point-research"],
    "Social & Community":       ["social-intelligence", "social-listening", "comment-mining", "review-mining", "community-intelligence"],
    "Monitoring & Alerts":      ["news-monitoring", "ai-industry-monitoring"],
}


def list_agents():
    """Print all registered agents grouped by category."""
    print(f"\n{'='*60}")
    print(f"  RESEARCH DEPARTMENT — 25 AGENTS")
    print(f"{'='*60}")
    for category, names in CATEGORIES.items():
        print(f"\n  [{category}]")
        for name in names:
            path, desc, atype = AGENTS.get(name, (None, "?", "?"))
            full_path = RESEARCH_DIR / path if path else "MISSING"
            exists = full_path.exists() if path else False
            status = "✅" if exists else "❌"
            print(f"    {status} {name:25s} — {desc}")
    print(f"\n  Total: {len(AGENTS)} agents registered")
    print()


def import_agent_module(agent_key: str):
    """Dynamically import an agent's module by registry key."""
    if agent_key not in AGENTS:
        print(f"ERROR: Unknown agent '{agent_key}'")
        print(f"  Use --list to see available agents")
        return None

    rel_path, desc, atype = AGENTS[agent_key]
    full_path = RESEARCH_DIR / rel_path

    if not full_path.exists():
        print(f"ERROR: Agent module not found: {full_path}")
        return None

    # Load as module
    spec = importlib.util.spec_from_file_location(agent_key, full_path)
    if spec is None or spec.loader is None:
        print(f"ERROR: Cannot load module from {full_path}")
        return None

    mod = importlib.util.module_from_spec(spec)
    sys.modules[agent_key] = mod
    spec.loader.exec_module(mod)
    return mod


def run_template_agent(agent_key: str, topic: str, args) -> dict:
    """Run a template-style agent (synchronous, uses run() function)."""
    # Inject live web context before agent runs — every LLM call gets enriched
    try:
        from research_base import set_web_context
        set_web_context(topic)
    except Exception:
        pass

    mod = import_agent_module(agent_key)
    if mod is None:
        return {"status": "error", "agent": agent_key}

    if not hasattr(mod, "run"):
        print(f"ERROR: Agent module has no run() function")
        return {"status": "error", "agent": agent_key}

    print(f"\n  Starting {AGENTS[agent_key][1]}...")
    start = time.time()
    try:
        result = mod.run(topic=topic)
        elapsed = time.time() - start
        print(f"  Completed in {elapsed:.1f}s")
        return {"status": "ok", "agent": agent_key, "elapsed": elapsed, "result": str(result)[:200]}
    except Exception as e:
        elapsed = time.time() - start
        print(f"  FAILED after {elapsed:.1f}s: {e}")
        return {"status": "error", "agent": agent_key, "error": str(e), "elapsed": elapsed}


def run_executable_agent(agent_key: str, topic: str, args) -> dict:
    """Run an asynchronous executable agent via subprocess."""
    import subprocess

    rel_path = AGENTS[agent_key][0]
    full_path = RESEARCH_DIR / rel_path

    cmd = [sys.executable, str(full_path), "--topic", topic]
    if args.force:
        cmd.append("--force")
    if args.quick:
        cmd.append("--quick")
    if args.skip_mcp:
        cmd.append("--skip-mcp")

    print(f"\n  Subprocess: {' '.join(cmd)}")
    start = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
        elapsed = time.time() - start
        print(result.stdout[-1500:] if len(result.stdout) > 1500 else result.stdout)
        if result.returncode != 0:
            print(f"  STDERR: {result.stderr[-500:]}")
            return {"status": "error", "agent": agent_key, "returncode": result.returncode, "elapsed": elapsed}
        return {"status": "ok", "agent": agent_key, "elapsed": elapsed}
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"  TIMEOUT after {elapsed:.1f}s")
        return {"status": "timeout", "agent": agent_key, "elapsed": elapsed}
    except Exception as e:
        elapsed = time.time() - start
        print(f"  FAILED: {e}")
        return {"status": "error", "agent": agent_key, "error": str(e), "elapsed": elapsed}


def main():
    parser = argparse.ArgumentParser(
        description="Unified Agent Runner — execute any of the 25 Research Department agents",
    )
    parser.add_argument("--agent", "-a", help="Agent name (use --list to see all)")
    parser.add_argument("--topic", "-t", default="nervous system regulation anxiety relief",
                        help="Research topic (default: nervous system regulation anxiety relief)")
    parser.add_argument("--list", "-l", action="store_true", help="List all agents")
    parser.add_argument("--all", action="store_true", help="Run ALL agents sequentially")
    parser.add_argument("--category", "-c", help="Run all agents in a category")
    parser.add_argument("--force", "-f", action="store_true", help="Pass --force to executable agents")
    parser.add_argument("--quick", "-q", action="store_true", help="Pass --quick to executable agents")
    parser.add_argument("--skip-mcp", action="store_true", help="Skip MCP tools")
    parser.add_argument("--output", "-o", help="Save run log to JSON file")

    args = parser.parse_args()

    if args.list:
        list_agents()
        return

    # Build run list
    run_list = []
    if args.agent:
        run_list = [args.agent]
    elif args.category:
        if args.category in CATEGORIES:
            run_list = CATEGORIES[args.category]
        else:
            print(f"ERROR: Unknown category '{args.category}'")
            print(f"  Categories: {', '.join(CATEGORIES.keys())}")
            return
    elif args.all:
        run_list = list(AGENTS.keys())

    if not run_list:
        parser.print_help()
        print("\nUse --list to see all agents, or specify --agent, --category, or --all")
        return

    # Run agents
    print(f"\n{'='*60}")
    print(f"  RESEARCH AGENT RUNNER")
    print(f"  Topic:  {args.topic}")
    print(f"  Agents: {len(run_list)}")
    print(f"  Mode:   {'ALL' if args.all else 'Single'}")
    print(f"{'='*60}\n")

    results = []
    errors = 0

    for i, agent_key in enumerate(run_list, 1):
        if agent_key not in AGENTS:
            print(f"[{i}/{len(run_list)}] SKIP: unknown agent '{agent_key}'")
            continue

        print(f"\n{'-'*50}")
        print(f"  [{i}/{len(run_list)}] {agent_key}")
        print(f"{'-'*50}")

        _, _, atype = AGENTS[agent_key]

        if atype == "template":
            result = run_template_agent(agent_key, args.topic, args)
        else:
            result = run_executable_agent(agent_key, args.topic, args)

        results.append(result)
        if result.get("status") != "ok":
            errors += 1

    # Summary
    print(f"\n{'='*60}")
    ok_count = sum(1 for r in results if r.get("status") == "ok")
    print(f"  RESULTS: {ok_count}/{len(results)} agents succeeded")
    if errors:
        print(f"  ERRORS:  {errors}")
        for r in results:
            if r.get("status") != "ok":
                print(f"    ❌ {r['agent']}: {r.get('error', r.get('status', 'unknown'))}")
    print(f"{'='*60}")

    # Save log
    if args.output:
        log = {
            "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
            "topic": args.topic,
            "results": results,
            "summary": f"{ok_count}/{len(results)} succeeded",
        }
        output_path = Path(args.output)
        output_path.write_text(json.dumps(log, indent=2), encoding="utf-8")
        print(f"\n  Run log saved: {output_path}")

    return results


if __name__ == "__main__":
    main()
