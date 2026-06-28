"""
Research Brief Builder — Step 1-2 of the content pipeline.

Scans the Business-OS Research/ directory for structured data:
  - Research/evidence-store.json (evidence-backed claims)
  - Research/intelligence/intel-*.json (daily intelligence briefs)
  - Research/competitors/competitor-analysis.md (competitive landscape)
  - Research/audience-language/buyer-language.md (audience language)
  - Research/01_market_map.md through 11_*.md (market research series)

Produces a structured ResearchBrief that feeds into content_agent.py.

Graceful degradation: If no research data exists, produces a valid-but-minimal
ResearchBrief using the topic alone (falls back to brand defaults).
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import ResearchBrief, ResearchSource, CompetitorAngle

logger = logging.getLogger("content_pipeline.research_brief_builder")


# ── Paths ─────────────────────────────────────────────────────────────

RESEARCH_DIR = Path(__file__).resolve().parent.parent.parent.parent / "Businesses" / "Digital-Products-Business" / "Research"
EVIDENCE_STORE = RESEARCH_DIR / "evidence-store.json"
COMPETITOR_ANALYSIS = RESEARCH_DIR / "competitors" / "competitor-analysis.md"
BUYER_LANGUAGE = RESEARCH_DIR / "audience-language" / "buyer-language.md"
INTELLIGENCE_DIR = RESEARCH_DIR / "intelligence"


def build_research_brief(topic: str) -> ResearchBrief:
    """Build a ResearchBrief for the given topic from all available research.

    Args:
        topic: Content topic (e.g., "Physiological Sigh Technique").

    Returns:
        ResearchBrief with populated fields. Always returns a valid object
        — if no research exists, it returns a minimal brief with defaults.
    """
    logger.info("Building research brief for topic: %s", topic)

    # Collect evidence claims
    claims, high_confidence = _load_evidence_claims(topic)

    # Load competitor intelligence
    competitor_angles = _load_competitor_angles()

    # Load audience language
    audience_lang = _load_audience_language()

    # Load daily intelligence
    intel = _load_daily_intelligence()

    # Load market research docs for angles & keywords
    market_angles, keywords = _load_market_research(topic)

    # Load pain points from evidence
    pain_points = _extract_pain_points(claims)

    # Determine target platforms from evidence themes
    target_platforms = _suggest_platforms(topic, claims)

    # Compute confidence score based on data availability
    confidence = _compute_confidence_score(
        claims=len(claims),
        competitor_data=len(competitor_angles),
        intelligence=bool(intel["headlines"]),
    )

    source_files = _discover_source_files()

    brief = ResearchBrief(
        topic=topic,
        source_files_used=source_files,
        audience_profile=_build_audience_profile(claims, audience_lang),
        pain_points=pain_points,
        audience_language=audience_lang,
        evidence_claims=claims[:10],  # Top 10 most relevant claims
        high_confidence_claims=high_confidence[:5],
        competitor_angles=competitor_angles,
        content_gaps=_extract_content_gaps(competitor_angles),
        keyword_targets=keywords,
        suggested_angles=market_angles,
        target_platforms=target_platforms,
        intel_headlines=intel["headlines"],
        trending_topics=intel["trending"],
        confidence_score=confidence,
    )

    logger.info(
        "Research brief built: %d claims, %d competitor angles, confidence=%.2f",
        len(claims), len(competitor_angles), confidence,
    )
    return brief


# ── Evidence Store Loader ─────────────────────────────────────────────


def _load_evidence_claims(topic: str) -> tuple[list[dict], list[ResearchSource]]:
    """Load evidence claims from evidence-store.json, filtered by topic relevance."""
    claims: list[dict] = []
    high_confidence: list[ResearchSource] = []

    if not EVIDENCE_STORE.exists():
        logger.debug("Evidence store not found at %s", EVIDENCE_STORE)
        return claims, high_confidence

    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        observations = data.get("observations", [])

        # Score each observation for topic relevance
        topic_keywords = set(topic.lower().split())
        for obs in observations:
            claim = {
                "quote": obs.get("raw_quote", ""),
                "theme": obs.get("theme", ""),
                "frequency": obs.get("frequency", "MEDIUM"),
                "confidence": obs.get("confidence", "MEDIUM"),
                "source": obs.get("source", ""),
                "source_url": obs.get("source_url", ""),
                "snippet": obs.get("evidence_snippet", ""),
                "date": obs.get("date_collected", ""),
            }

            # Relevance scoring
            text_for_scoring = (
                claim["quote"] + " " + claim["theme"] + " " + claim["snippet"]
            ).lower()
            relevance = sum(
                1 for kw in topic_keywords if kw in text_for_scoring
            )

            # Accept if relevant to topic or has high frequency
            if relevance > 0 or claim["frequency"] == "HIGH":
                claims.append(claim)

            # Build ResearchSource for high-confidence items
            if claim["confidence"] == "HIGH" and claim["frequency"] == "HIGH":
                high_confidence.append(ResearchSource(
                    raw_quote=claim["quote"],
                    theme=claim["theme"],
                    frequency=claim["frequency"],
                    source=claim["source"],
                    source_url=claim["source_url"],
                    confidence=claim["confidence"],
                    evidence_snippet=claim["snippet"],
                ))

        # Sort by relevance (claims with higher relevance first)
        claims.sort(key=lambda c: sum(
            1 for kw in topic_keywords if kw in (
                c["quote"] + " " + c["theme"] + " " + c["snippet"]
            ).lower()
        ), reverse=True)

        logger.debug("Loaded %d claims from evidence store", len(observations))
    except Exception as exc:
        logger.warning("Failed to load evidence store: %s", exc)

    return claims, high_confidence


# ── Competitor Analysis Loader ────────────────────────────────────────


def _load_competitor_angles() -> list[CompetitorAngle]:
    """Extract competitor positioning from competitor-analysis.md."""
    angles: list[CompetitorAngle] = []

    if not COMPETITOR_ANALYSIS.exists():
        logger.debug("Competitor analysis not found at %s", COMPETITOR_ANALYSIS)
        return angles

    try:
        text = COMPETITOR_ANALYSIS.read_text(encoding="utf-8")

        # Look for competitor sections (## Name or ### Name)
        sections = re.split(r"#{2,3}\s+", text)
        for section in sections:
            lines = section.strip().split("\n")
            if not lines:
                continue
            name = lines[0].strip()
            if not name or len(name) > 60:
                continue

            # Extract what they do well
            what_well = ""
            gap = ""

            for line in lines:
                lower = line.lower()
                if "strength" in lower or "good at" in lower or "well" in lower:
                    what_well = line.split(":", 1)[-1].strip() if ":" in line else line.strip()
                if "gap" in lower or "miss" in lower or "opportunity" in lower or "weakness" in lower:
                    gap = line.split(":", 1)[-1].strip() if ":" in line else line.strip()
                if "angle" in lower or "positioning" in lower or "approach" in lower:
                    if not what_well:
                        what_well = line.split(":", 1)[-1].strip() if ":" in line else line.strip()

            if name and what_well:
                angles.append(CompetitorAngle(
                    competitor=name,
                    angle=what_well[:200],
                    what_they_do_well=what_well[:200],
                    gap_to_exploit=gap[:200] if gap else "No clear competitor angle for this specific approach",
                ))

        logger.debug("Loaded %d competitor angles", len(angles))
    except Exception as exc:
        logger.warning("Failed to load competitor analysis: %s", exc)

    return angles


# ── Audience Language Loader ──────────────────────────────────────────


def _load_audience_language() -> list[str]:
    """Extract audience language patterns from buyer-language.md."""
    phrases: list[str] = []

    if not BUYER_LANGUAGE.exists():
        return phrases

    try:
        text = BUYER_LANGUAGE.read_text(encoding="utf-8")

        # Extract quoted phrases — these are buyer verbatim quotes
        quotes = re.findall(r'"([^"]+)"', text)
        phrases.extend(q.strip() for q in quotes if len(q.strip()) > 10)

        # Extract bullet point phrases
        bullets = re.findall(r'[-*]\s+(.+?)(?:\n|$)', text)
        phrases.extend(b.strip() for b in bullets if len(b.strip()) > 20)

        logger.debug("Loaded %d audience language phrases", len(phrases))
    except Exception as exc:
        logger.warning("Failed to load buyer language: %s", exc)

    return phrases


# ── Daily Intelligence Loader ─────────────────────────────────────────


def _load_daily_intelligence() -> dict[str, list[str]]:
    """Load latest intelligence briefs for current positioning context.

    Returns:
        dict with "headlines" and "trending" keys.
    """
    result: dict[str, list[str]] = {"headlines": [], "trending": []}

    if not INTELLIGENCE_DIR.exists():
        return result

    try:
        # Get the most recent intel files
        intel_files = sorted(INTELLIGENCE_DIR.glob("intel-*.json"), reverse=True)[:3]

        for fpath in intel_files:
            try:
                data = json.loads(fpath.read_text(encoding="utf-8"))

                # Extract tagline / summary if present
                if "tagline" in data:
                    result["headlines"].append(data["tagline"])
                if "summary" in data:
                    result["headlines"].append(data["summary"])

                # Extract key findings / opportunities
                for key in ("key_findings", "opportunities", "threats", "recommendations"):
                    items = data.get(key, [])
                    if isinstance(items, list):
                        result["headlines"].extend(
                            str(i)[:200] for i in items if i
                        )

                # Extract trending topics
                for key in ("trends", "trending", "hot_topics"):
                    items = data.get(key, [])
                    if isinstance(items, list):
                        result["trending"].extend(str(i)[:100] for i in items if i)

            except (json.JSONDecodeError, KeyError) as exc:
                logger.debug("Skipping intel file %s: %s", fpath.name, exc)
                continue

        logger.debug("Loaded %d intel items from %d files", len(result["headlines"]), len(intel_files))
    except Exception as exc:
        logger.warning("Failed to load intelligence: %s", exc)

    return result


# ── Market Research Docs Loader ───────────────────────────────────────


def _load_market_research(topic: str) -> tuple[list[str], list[str]]:
    """Scan market research docs for suggested angles and keywords.

    Returns:
        Tuple of (suggested_angles, keyword_targets).
    """
    angles: list[str] = []
    keywords: list[str] = []

    try:
        # Scan numbered docs (01_*, 02_*, etc.)
        md_files = sorted(RESEARCH_DIR.glob("*.md"))[:15]

        for fpath in md_files:
            try:
                text = fpath.read_text(encoding="utf-8")

                # Extract headings as angle candidates
                headings = re.findall(r"^#{2,4}\s+(.+)$", text, re.MULTILINE)
                for h in headings:
                    h = h.strip()
                    if len(h) > 15 and not h.startswith("!"):
                        angles.append(h)

                # Extract keywords from bold text
                bold = re.findall(r"\*\*(.+?)\*\*", text)
                keywords.extend(b.strip() for b in bold if 5 < len(b.strip()) < 50)

                # Extract hashtags
                hashtags = re.findall(r"#([A-Za-z]\w+)", text)
                keywords.extend(h for h in hashtags if len(h) > 3)

            except Exception:
                continue

        # Deduplicate
        angles = list(dict.fromkeys(angles))[:10]
        keywords = list(dict.fromkeys(keywords))[:20]

        logger.debug("Loaded %d angles and %d keywords from market research", len(angles), len(keywords))
    except Exception as exc:
        logger.warning("Failed to load market research: %s", exc)

    return angles, keywords


# ── Pain Point Extraction ─────────────────────────────────────────────


def _extract_pain_points(claims: list[dict]) -> list[str]:
    """Extract unique pain points from evidence claims."""
    seen = set()
    points: list[str] = []
    for c in claims:
        snippet = c.get("snippet", "")[:120]
        quote = c.get("quote", "")[:120]
        for text in (snippet, quote):
            if text and text not in seen:
                seen.add(text)
                points.append(text)
        if len(points) >= 10:
            break
    return points


# ── Platform Suggestion ───────────────────────────────────────────────


def _suggest_platforms(topic: str, claims: list[dict]) -> list[str]:
    """Suggest target platforms based on topic and evidence themes."""
    # Default platform set for anxiety/calm content
    platforms = [
        "tiktok", "instagram", "pinterest", "youtube_short",
        "reddit", "bluesky", "medium", "quora",
    ]

    # Adjust based on evidence type
    themes = {c.get("theme", "") for c in claims}
    if "sleep_anxiety" in themes:
        platforms = ["pinterest", "tiktok", "youtube_short", "bluesky"]
    elif "physical_anxiety" in themes:
        platforms = ["tiktok", "instagram", "pinterest", "youtube_short"]
    elif "overthinking" in themes:
        platforms = ["reddit", "medium", "bluesky", "quora"]

    return platforms


# ── Audience Profile Builder ──────────────────────────────────────────


def _build_audience_profile(claims: list[dict], audience_lang: list[str]) -> str:
    """Build a narrative audience profile from evidence."""
    themes = {c.get("theme", "") for c in claims}
    frequencies = {c.get("frequency", "") for c in claims}

    profile = "Audience: "
    if "sleep_anxiety" in themes:
        profile += "People struggling with nighttime anxiety and rumination"
    elif "overthinking" in themes:
        profile += "Chronic overthinkers seeking mental stillness"
    elif "physical_anxiety" in themes:
        profile += "Individuals experiencing physical anxiety symptoms"
    elif "morning_anxiety" in themes:
        profile += "People who wake up with anxiety"
    else:
        profile += "Adults seeking practical, science-backed anxiety relief"

    if audience_lang:
        profile += ". They describe their experience as: "
        profile += "; ".join(audience_lang[:3])

    profile += ". They want solutions that are evidence-based, actionable, and don't require major life changes."

    return profile


# ── Content Gap Extraction ────────────────────────────────────────────


def _extract_content_gaps(angles: list[CompetitorAngle]) -> list[str]:
    """Extract content gaps from competitor analysis."""
    gaps = []
    for a in angles:
        if a.gap_to_exploit and "No clear" not in a.gap_to_exploit:
            gaps.append(f"{a.competitor}: {a.gap_to_exploit}")
    if not gaps:
        gaps = [
            "Science-backed quick techniques (30-60 seconds)",
            "Multi-platform content repurposing from single insight",
            "Consistent daily practice content, not one-off tips",
        ]
    return gaps


# ── Confidence Score ──────────────────────────────────────────────────


def _compute_confidence_score(
    claims: int, competitor_data: int, intelligence: bool
) -> float:
    """Compute a 0.0-1.0 confidence score based on data richness."""
    score = 0.0
    if claims >= 20:
        score += 0.4
    elif claims >= 10:
        score += 0.25
    elif claims > 0:
        score += 0.1

    if competitor_data >= 3:
        score += 0.3
    elif competitor_data > 0:
        score += 0.15

    if intelligence:
        score += 0.3

    return min(1.0, score)


# ── Source File Discovery ─────────────────────────────────────────────


def _discover_source_files() -> list[str]:
    """List all research source files that were consulted."""
    files = []
    files.extend(str(p.relative_to(RESEARCH_DIR.parent))
                  for p in [EVIDENCE_STORE, COMPETITOR_ANALYSIS, BUYER_LANGUAGE]
                  if p.exists())
    files.extend(str(p.relative_to(RESEARCH_DIR.parent))
                  for p in sorted(INTELLIGENCE_DIR.glob("intel-*.json"))[:5])
    files.extend(str(p.relative_to(RESEARCH_DIR.parent))
                  for p in sorted(RESEARCH_DIR.glob("*.md"))[:5])
    return sorted(files)


# ── CLI Entry Point (for testing) ─────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"
    brief = build_research_brief(topic)
    print(brief.to_json(indent=2))
    print(f"\nConfidence score: {brief.confidence_score:.2f}")
    print(f"Source files: {len(brief.source_files_used)}")
    print(f"Evidence claims: {len(brief.evidence_claims)}")
    print(f"Competitor angles: {len(brief.competitor_angles)}")
    print(f"Pain points: {len(brief.pain_points)}")
    print(f"Keywords: {len(brief.keyword_targets)}")
    print(f"Suggested angles: {len(brief.suggested_angles)}")
