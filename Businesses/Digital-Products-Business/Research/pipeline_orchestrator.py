"""Research Pipeline Orchestrator — 19-stage automated research pipeline.

Stages:
  1.  Source Discovery      — Identify new sources to monitor
  2.  Data Collection       — Gather raw data from all sources
  3.  Cleaning              — Normalize and clean raw data
  4.  Filtering             — Remove noise, keep signal
  5.  Deduplication         — Remove duplicate observations
  6.  Classification        — Tag by theme, intent, sentiment, urgency
  7.  Trend Analysis        — Detect rising/falling patterns
  8.  Opportunity Detection — Surface product/content opportunities
  9.  Competitor Analysis   — Track competitor moves and positioning
  10. Customer Analysis     — Extract persona insights and pain points
  11. Keyword Extraction    — Surface high-value keywords
  12. Question Extraction   — Find customer questions across sources
  13. Pain Point Extraction — Identify recurring frustrations
  14. Content Ideas         — Generate content concepts from data
  15. Product Ideas         — Surface product opportunities
  16. Decision Engine       — Score and prioritize findings
  17. Knowledge Graph       — Build entity-relationship graph
  18. Business Memory       — Update persistent business memory
  19. Reports               — Generate 17 intelligence reports
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

BUSINESS_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
RESEARCH_DIR = BUSINESS_DIR / "Research"

sys.path.insert(0, str(RESEARCH_DIR))

from research_base import (
    load_evidence, save_evidence, add_observation, add_competitor,
    mark_source_consulted, call_llm, call_llm_json, now_iso, today_str,
    short_id, ensure_knowledge_stores,
)
from knowledge_stores import (
    get_business_memory, save_business_memory, record_learning,
    get_knowledge_graph, add_node, add_edge,
    get_trend_db, add_trend,
    get_competitor_db, upsert_competitor,
    get_customer_db, upsert_persona,
    get_keyword_db, upsert_keyword,
    get_question_db, add_question,
    get_opportunity_db, add_opportunity,
    init_all,
)
from department_comms import send_intel, send_broadcast, DEPARTMENTS, REPORT_TYPES


def stage(n: int, name: str, total: int = 19):
    """Print a formatted stage header."""
    print(f"\n  +- [{n}/{total}] {name}")
    print(f"  +{'-' * (len(name) + 10)}")


def run_pipeline(topic: str = "nervous system regulation anxiety relief",
                 full: bool = False, quick: bool = True):
    """Run the research pipeline end-to-end.

    Args:
        topic: Research topic/focus
        full: Run all 19 stages (default: False — skip slow web stages)
        quick: Run minimal stages for fast daily refresh
    """
    print("=" * 60)
    print(f"  Research Pipeline — {topic}")
    print(f"  Mode: {'Full' if full else 'Quick Daily' if quick else 'Standard'}")
    print(f"  Started: {now_iso()}")
    print("=" * 60)

    # Load existing state
    evidence = load_evidence()
    ensure_knowledge_stores()
    init_all()

    # Set niche context for nervous system regulation business
    try:
        from research_base import set_niche_context
        set_niche_context()
    except Exception:
        pass

    # ── Quick mode: stages 6-19 only (analysis of existing data) ─────
    stages_to_run = list(range(6, 20)) if quick else list(range(1, 20))
    if full:
        stages_to_run = list(range(1, 20))

    results = {}

    for s in stages_to_run:
        if s == 1 and full:
            stage(1, "Source Discovery")
            results["sources"] = _source_discovery(topic, evidence)
        elif s == 2 and full:
            stage(2, "Data Collection")
            results["raw_data"] = _data_collection(topic)
        elif s == 3 and full:
            stage(3, "Cleaning")
            results["cleaned"] = _cleaning(results.get("raw_data", {}))
        elif s == 4 and full:
            stage(4, "Filtering")
            results["filtered"] = _filtering(results.get("cleaned", {}))
        elif s == 5 and full:
            stage(5, "Deduplication")
            results["deduped"] = _deduplication(results.get("filtered", {}), evidence)
        elif s == 6:
            stage(6, "Classification")
            results["classified"] = _classification(topic, evidence)
        elif s == 7:
            stage(7, "Trend Analysis")
            results["trends"] = _trend_analysis(topic)
        elif s == 8:
            stage(8, "Opportunity Detection")
            results["opportunities"] = _opportunity_detection(topic, evidence)
        elif s == 9:
            stage(9, "Competitor Analysis")
            results["competitors"] = _competitor_update(topic, evidence)
        elif s == 10:
            stage(10, "Customer Analysis")
            results["customers"] = _customer_analysis(evidence)
        elif s == 11:
            stage(11, "Keyword Extraction")
            results["keywords"] = _keyword_extraction(topic)
        elif s == 12:
            stage(12, "Question Extraction")
            results["questions"] = _question_extraction(evidence)
        elif s == 13:
            stage(13, "Pain Point Extraction")
            results["pain_points"] = _pain_point_analysis(evidence)
        elif s == 14:
            stage(14, "Content Ideas")
            results["content_ideas"] = _content_ideas(topic, results)
        elif s == 15:
            stage(15, "Product Ideas")
            results["product_ideas"] = _product_ideas(topic, results)
        elif s == 16:
            stage(16, "Decision Engine")
            results["decisions"] = _decision_engine(results)
        elif s == 17:
            stage(17, "Knowledge Graph")
            results["graph"] = _knowledge_graph(results)
        elif s == 18:
            stage(18, "Business Memory")
            results["memory"] = _business_memory(results)
        elif s == 19:
            stage(19, "Reports")
            results["reports"] = _generate_reports(topic, results)

        time.sleep(0.5)  # brief breathing room

    # ── Finalize ──────────────────────────────────────────────────────
    evidence["research_complete"] = True
    save_evidence(evidence)
    save_business_memory(get_business_memory())

    print("\n" + "=" * 60)
    print(f"  Pipeline Complete — {now_iso()}")
    print(f"  Stages executed: {len(stages_to_run)}/19")
    print("=" * 60)

    return results


# ── Stage Implementations ──────────────────────────────────────────────────

def _source_discovery(topic: str, evidence: dict) -> list:
    """Stage 1: Identify new sources to monitor."""
    prompt = f"""Identify 10 valuable research sources for the topic: {topic}

Include: subreddits, YouTube channels, newsletters, blogs, podcasts, forums.
For each source: name, type, URL pattern, why valuable.

Output as JSON array with: name, type, url, value_reason, priority (HIGH/MEDIUM/LOW)"""
    result = call_llm_json(prompt)
    sources = result if isinstance(result, list) else []
    print(f"  Discovered {len(sources)} sources")
    with open(RESEARCH_DIR / "source-registry.json", "w") as f:
        json.dump({"sources": sources, "last_updated": now_iso()}, f, indent=2)
    return sources


def _data_collection(topic: str) -> dict:
    """Stage 2: Gather raw data (placeholder — real MCP calls happen in agents)."""
    return {"topic": topic, "collected_at": now_iso(), "note": "MCP-based collection runs per-agent"}


def _cleaning(raw: dict) -> dict:
    return {"status": "passed", "note": "Cleaning applied during agent extraction"}


def _filtering(cleaned: dict) -> dict:
    return {"status": "passed", "note": "Filtering applied during agent classification"}


def _deduplication(filtered: dict, evidence: dict) -> dict:
    obs = evidence.get("observations", [])
    unique = set()
    deduped = []
    for o in obs:
        key = o.get("raw_quote", "")[:100]
        if key not in unique:
            unique.add(key)
            deduped.append(o)
    evidence["observations"] = deduped
    save_evidence(evidence)
    return {"before": len(obs), "after": len(deduped), "removed": len(obs) - len(deduped)}


def _classification(topic: str, evidence: dict) -> dict:
    """Classify unstructured observations by theme."""
    obs = evidence.get("observations", [])
    unscored = [o for o in obs if o.get("theme") in (None, "", "unclassified")]
    if not unscored:
        print("  No unclassified observations")
        return {"classified": 0}

    prompt = f"""Classify these observations into themes for {topic}.

Observations:
{json.dumps([o["raw_quote"][:200] for o in unscored[:20]], indent=2)}

Output JSON array: {{"theme": "...", "observation_indices": [0,1,...]}}
Use themes like: sleep_anxiety, physical_anxiety, overthinking, overwhelm, panic,
  social_anxiety, health_anxiety, work_stress, perfectionism, relationships"""
    result = call_llm_json(prompt)
    classifications = result if isinstance(result, list) else []
    if classifications:
        for c in classifications:
            for idx in c.get("observation_indices", []):
                if idx < len(unscored):
                    unscored[idx]["theme"] = c.get("theme", "unclassified")
        save_evidence(evidence)
    print(f"  Classified {len(classifications)} themes across observations")
    return {"classified": len(classifications)}


def _trend_analysis(topic: str) -> list:
    """Identify trending patterns."""
    trends_db = get_trend_db()
    prompt = f"""Identify 5 trending patterns in the {topic} space right now.

For each trend: topic, platform (TikTok/Reddit/YouTube/General), description,
  velocity (RISING/HIGH/MEDIUM/LOW), why it matters.

Output JSON array."""
    result = call_llm_json(prompt)
    trends = result if isinstance(result, list) else []
    for t in trends:
        add_trend(trends_db, t.get("topic", ""), t.get("platform", "General"),
                  t.get("description", ""), t.get("velocity", "MEDIUM"))
    save("trend-database.json", trends_db)
    print(f"  Tracked {len(trends)} trends")
    return trends


def _opportunity_detection(topic: str, evidence: dict) -> list:
    """Surface content and product opportunities."""
    opps_db = get_opportunity_db()
    prompt = f"""Based on this research data about {topic}, identify 5 opportunities.

Evidence themes: {[o.get("theme") for o in evidence.get("observations", []) if o.get("theme")][:10]}

For each: title, type (content/product/partnership), description, confidence (HIGH/MEDIUM/LOW),
  evidence supporting it.

Output JSON array."""
    result = call_llm_json(prompt)
    opps = result if isinstance(result, list) else []
    for o in opps:
        add_opportunity(opps_db, o.get("title", ""), o.get("type", "content"),
                        o.get("description", ""), o.get("confidence", "MEDIUM"),
                        o.get("evidence", ""))
    save("opportunity-database.json", opps_db)
    print(f"  Found {len(opps)} opportunities")
    return opps


def _competitor_update(topic: str, evidence: dict) -> list:
    """Update competitor analysis with LLM-sourced insights."""
    prompt = f"""Analyze 5 key competitors in the {topic} market.

For each: name, price, offer, audience, positioning, url if known.

Output JSON array with exact fields."""
    result = call_llm_json(prompt)
    competitors = result if isinstance(result, list) else []
    for c in competitors:
        add_competitor(evidence, c.get("name", ""), c.get("price", ""),
                       c.get("offer", ""), c.get("audience", ""),
                       c.get("positioning", ""), c.get("url", ""),
                       source="pipeline_orchestrator")
        c_fixed = {k: v for k, v in c.items() if k != 'name'}
        upsert_competitor(get_competitor_db(), c.get("name", ""), **c_fixed)
    save_evidence(evidence)
    print(f"  Updated {len(competitors)} competitor profiles")
    return competitors


def _customer_analysis(evidence: dict) -> list:
    """Extract customer personas and insights."""
    cdb = get_customer_db()
    obs = evidence.get("observations", [])
    themes = list({o.get("theme", "unknown") for o in obs if o.get("theme")})
    prompt = f"""Define 3 customer personas for a digital product in nervous system regulation.

Research themes observed: {themes}

For each persona: name, demographics, goals, pain_points, preferred_platforms,
  buying_motivations, objections.

Output JSON array."""
    result = call_llm_json(prompt)
    personas = result if isinstance(result, list) else []
    for p in personas:
        p_fixed = {k: v for k, v in p.items() if k != 'name'}
        upsert_persona(cdb, p.get("name", ""), **p_fixed)
    save("customer-database.json", cdb)
    print(f"  Defined {len(personas)} customer personas")
    return personas


def _keyword_extraction(topic: str) -> list:
    """Extract high-value keywords."""
    kdb = get_keyword_db()
    prompt = f"""Extract 10 high-value keywords for {topic}.

For each: keyword, search_intent (informational/commercial/transactional),
  estimated_difficulty (HIGH/MEDIUM/LOW), related_questions (2-3).

Output JSON array."""
    result = call_llm_json(prompt)
    keywords = result if isinstance(result, list) else []
    for k in keywords:
        k_fixed = {key: val for key, val in k.items() if key != 'keyword'}
        upsert_keyword(kdb, k.get("keyword", ""), **k_fixed)
    save("keyword-database.json", kdb)
    print(f"  Extracted {len(keywords)} keywords")
    return keywords


def _question_extraction(evidence: dict) -> list:
    """Extract customer questions from evidence."""
    qdb = get_question_db()
    obs = evidence.get("observations", [])
    prompt = f"""Extract customer questions from these observations.

Observations: {[o["raw_quote"][:200] for o in obs[:30]]}

Output JSON array with: question, topic, frequency (HIGH/MEDIUM/LOW)."""
    result = call_llm_json(prompt)
    questions = result if isinstance(result, list) else []
    for q in questions:
        add_question(qdb, q.get("question", ""), "evidence_store",
                     q.get("topic", ""), q.get("frequency", "MEDIUM"))
    save("question-database.json", qdb)
    print(f"  Extracted {len(questions)} questions")
    return questions


def _pain_point_analysis(evidence: dict) -> list:
    """Identify recurring pain points."""
    obs = evidence.get("observations", [])
    prompt = f"""Identify 7 recurring pain points from these observations.

Observations: {[o["raw_quote"][:200] for o in obs[:30]]}

For each: pain_point, severity (HIGH/MEDIUM/LOW), frequency,
  underlying_need, potential_solution.

Output JSON array."""
    result = call_llm_json(prompt)
    pain_points = result if isinstance(result, list) else []
    for pp in pain_points:
        add_observation(evidence, pp.get("pain_point", ""), "pain_point",
                        source="pipeline_analysis", frequency=pp.get("frequency", "MEDIUM"),
                        confidence=pp.get("severity", "MEDIUM"),
                        evidence_snippet=pp.get("underlying_need", ""))
    save_evidence(evidence)
    print(f"  Extracted {len(pain_points)} pain points")
    return pain_points


def _content_ideas(topic: str, results: dict) -> list:
    """Generate content ideas from all pipeline outputs."""
    prompt = f"""Generate 10 content ideas for {topic} based on research.

For each: title, platform (TikTok/Reddit/YouTube/Blog/Pinterest), format,
  hook, target_emotion, why_it_will_work.

Output JSON array."""
    result = call_llm_json(prompt)
    ideas = result if isinstance(result, list) else []
    if ideas:
        ideas_file = RESEARCH_DIR / "content-ideas.json"
        with open(ideas_file, "w") as f:
            json.dump({"ideas": ideas, "generated": now_iso()}, f, indent=2)
    print(f"  Generated {len(ideas)} content ideas")
    return ideas


def _product_ideas(topic: str, results: dict) -> list:
    """Generate product opportunity ideas."""
    prompt = f"""Generate 5 product ideas for a digital product business in {topic}.

For each: name, description, target_audience, price_point ($),
  differentiation, feasibility (HIGH/MEDIUM/LOW).

Output JSON array."""
    result = call_llm_json(prompt)
    ideas = result if isinstance(result, list) else []
    for idea in ideas:
        add_opportunity(get_opportunity_db(), idea.get("name", ""), "product",
                        idea.get("description", ""), idea.get("feasibility", "MEDIUM"))
    print(f"  Generated {len(ideas)} product ideas")
    return ideas


def _decision_engine(results: dict) -> dict:
    """Score and prioritize all findings."""
    evidence = load_evidence()
    obs_count = len(evidence.get("observations", []))
    comp_count = len(evidence.get("competitors", []))

    decision = {
        "timestamp": now_iso(),
        "observations_scored": obs_count,
        "competitors_tracked": comp_count,
        "priorities": [
            {"rank": 1, "area": "Content Production", "reason": f"{obs_count} observations ready to fuel content"},
            {"rank": 2, "area": "Competitor Monitoring", "reason": f"{comp_count} competitors tracked"},
            {"rank": 3, "area": "Knowledge Store Sync", "reason": "All 8 stores initialized"},
        ]
    }
    decision_file = RESEARCH_DIR / "Intelligence" / f"decision-brief-{today_str()}.json"
    decision_file.parent.mkdir(parents=True, exist_ok=True)
    with open(decision_file, "w") as f:
        json.dump(decision, f, indent=2)
    print(f"  Decision engine: {obs_count} observations, {comp_count} competitors")
    return decision


def _knowledge_graph(results: dict) -> dict:
    """Build entity-relationship graph from research data."""
    graph = get_knowledge_graph()
    evidence = load_evidence()

    # Add topic as root node
    add_node(graph, "Nervous System Regulation", "domain", {"products": ["The Calm Mind Blueprint"]})

    # Add competitors as nodes
    for c in evidence.get("competitors", []):
        name = c.get("name", "")
        if name and len(name) < 100:
            add_node(graph, name, "competitor", {"price": c.get("price", ""), "positioning": c.get("positioning", "")})
            add_edge(graph, "Nervous System Regulation", name, "competes_in", 0.7)

    # Add theme nodes
    themes = set()
    for o in evidence.get("observations", []):
        t = o.get("theme", "")
        if t and len(t) < 100:
            themes.add(t)
    for theme in themes:
        add_node(graph, theme, "theme")
        add_edge(graph, "Nervous System Regulation", theme, "has_theme", 0.5)

    graph["last_updated"] = now_iso()
    save("knowledge-graph.json", graph)
    print(f"  Graph: {len(graph.get('nodes', []))} nodes, {len(graph.get('edges', []))} edges")
    return graph


def _business_memory(results: dict) -> dict:
    """Update persistent business memory."""
    memory = get_business_memory()
    record_learning(memory, "pipeline", f"Research pipeline ran at {now_iso()}")
    evidence = load_evidence()
    memory["key_metrics"] = {
        "observations": len(evidence.get("observations", [])),
        "competitors": len(evidence.get("competitors", [])),
        "last_pipeline_run": now_iso(),
        "sources_consulted": len(evidence.get("sources_consulted", [])),
    }
    save_business_memory(memory)
    print(f"  Updated business memory with {len(memory.get('learnings', []))} learnings")
    return memory


def _generate_reports(topic: str, results: dict) -> dict:
    """Generate all 17 intelligence reports as JSON files."""
    from department_comms import REPORT_TYPES
    reports_dir = BUSINESS_DIR / "Analytics" / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    evidence = load_evidence()
    reports_generated = []

    for rtype in REPORT_TYPES:
        report = {
            "report_type": rtype,
            "topic": topic,
            "generated_at": now_iso(),
            "observations_count": len(evidence.get("observations", [])),
            "competitors_count": len(evidence.get("competitors", [])),
            "summary": f"{rtype.replace('-', ' ').title()} for {today_str()}",
            "data_sources": evidence.get("sources_consulted", []),
            "findings": _get_report_findings(rtype, evidence, results),
        }
        filename = f"{rtype}-{today_str()}.json"
        filepath = reports_dir / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        reports_generated.append(filename)

        # Also send to department
        target_dept = _report_to_department(rtype)
        send_intel(target_dept, rtype, report["summary"],
                   f"{report['summary']} — {report['observations_count']} observations",
                   json.dumps(report, indent=2)[:2000])

    print(f"  Generated {len(reports_generated)} reports")
    return {"files": reports_generated, "count": len(reports_generated)}


def _report_to_department(report_type: str) -> str:
    mapping = {
        "daily-trend-report": "Content-Factory",
        "daily-competitor-report": "Strategy",
        "daily-product-opportunities": "Product-Factory",
        "daily-customer-pain-points": "Sales",
        "keyword-report": "SEO",
        "seo-report": "SEO",
        "market-report": "Strategy",
        "reddit-insight": "Content-Factory",
        "youtube-trend": "Video-Production",
        "pinterest-trend": "Content-Factory",
        "tiktok-trend": "Content-Factory",
        "emerging-products": "Product-Factory",
        "threat-report": "Decision-Executive",
        "opportunity-report": "Decision-Executive",
        "weekly-executive": "Decision-Executive",
        "monthly-market": "Strategy",
        "ai-industry-report": "Continuous-Learning",
    }
    return mapping.get(report_type, "Analytics")


def _get_report_findings(report_type: str, evidence: dict, results: dict) -> list:
    """Return tailored findings per report type based on actual data."""
    obs = evidence.get("observations", [])
    comps = evidence.get("competitors", [])

    base_findings = {
        "daily-trend-report": [o for o in obs if o.get("frequency") == "HIGH"][:5],
        "daily-competitor-report": comps[:5],
        "daily-product-opportunities": results.get("product_ideas", [])[:3],
        "daily-customer-pain-points": [o for o in obs if o.get("theme") in ("pain_point", "sleep_anxiety", "overthinking")][:5],
        "keyword-report": results.get("keywords", [])[:10],
        "seo-report": results.get("keywords", [])[:5],
        "market-report": comps[:3],
        "reddit-insight": [o for o in obs if "reddit" in o.get("source", "").lower()][:5],
        "youtube-trend": results.get("trends", [])[:3],
        "pinterest-trend": results.get("trends", [])[:2],
        "tiktok-trend": results.get("trends", [])[:2],
        "emerging-products": comps[-3:],
        "threat-report": [c for c in comps if c.get("confidence") == "HIGH"][:3],
        "opportunity-report": results.get("opportunities", [])[:5],
        "weekly-executive": [{"observations_count": len(obs), "competitors_count": len(comps), "report_date": today_str()}],
        "monthly-market": comps[:5],
        "ai-industry-report": [{"note": "AI monitoring integrates with Continuous-Learning department"}],
    }
    return base_findings.get(report_type, [])


def save(name: str, data: Any):
    from knowledge_stores import save as ks_save
    ks_save(name, data)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Research Pipeline Orchestrator")
    parser.add_argument("--topic", default="nervous system regulation anxiety relief")
    parser.add_argument("--full", action="store_true", help="Run all 19 stages")
    parser.add_argument("--quick", action="store_true", default=True, help="Quick daily analysis")
    args = parser.parse_args()

    run_pipeline(args.topic, full=args.full, quick=args.quick)
