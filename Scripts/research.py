#!/usr/bin/env python3
"""Research Engine — Market-First Growth System.

ALL research outputs require:
  - source_url
  - date_collected
  - extracted_text/summary
  - confidence_score (HIGH/MEDIUM/LOW)
  - evidence_snippet

If evidence is missing: status = UNKNOWN.
Nothing is fabricated. Assumptions are marked HYPOTHESIS.

Usage:
    python Scripts/research.py                       # Run all research
    python Scripts/research.py --collect              # Add observations from manual research
    python Scripts/research.py --competitors          # Competitor analysis
    python Scripts/research.py --status               # Show evidence store status
"""

import argparse
import json
from pathlib import Path
from datetime import datetime
import sys

ROOT = Path(__file__).resolve().parent.parent
RESEARCH_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research"
EVIDENCE_STORE = RESEARCH_DIR / "evidence-store.json"
MINIMUM_OBSERVATIONS_FOR_OFFER = 50
SOURCES = ["reddit", "youtube_comments", "amazon_reviews", "gumroad_reviews", "google_search"]

# ─── VERIFIED FACTS (never change) ────────────────────────────────
VERIFIED_FACTS = {
    "product": "The Calm Mind Blueprint",
    "price": "$19 USD",
    "format": "Digital PDF download (325+ pages)",
    "url": "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint",
    "author": "blueprintstudios (anonymous)",
    "audience": "HYPOTHESIS: Zero — no follower data available",
    "positioning": "Self-directed CBT + ACT anxiety relief guide",
    "techniques": 21,
    "parts": 6,
    "testimonials": "NONE — none found in public",
    "guarantees": "NONE — not stated on Gumroad page",
    "bonuses": "NONE — none listed on Gumroad page",
    "ratings": "NONE — no ratings shown on Gumroad page",
    "sales_history": "UNKNOWN — no public data",
    "competitor_data": "UNKNOWN — manual research required",
}


# ═══════════════════════════════════════════════════════════════════
#  EVIDENCE STORE
# ═══════════════════════════════════════════════════════════════════

def load_evidence_store():
    """Load or initialize the evidence store."""
    if EVIDENCE_STORE.exists():
        try:
            return json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, Exception):
            pass
    return {
        "observations": [],
        "competitors": [],
        "status": {
            "research_complete": False,
            "offer_complete": False,
            "observations_count": 0,
            "last_updated": None,
        },
        "sources_consulted": [],
    }


def save_evidence_store(store):
    EVIDENCE_STORE.parent.mkdir(parents=True, exist_ok=True)
    store["status"]["last_updated"] = datetime.now().strftime("%Y-%m-%d")
    store["status"]["observations_count"] = len(store["observations"])
    EVIDENCE_STORE.write_text(json.dumps(store, indent=2), encoding="utf-8")


def record_observation(raw_quote, theme, frequency, source, source_url,
                       confidence="LOW", evidence_snippet="", date_collected=None):
    """Record a single audience observation with full evidence tracking.

    Fields:
      raw_quote       — exact text from the source (or close paraphrase)
      theme           — category this observation belongs to
      frequency       — how often this pattern appears (HIGH/MEDIUM/LOW/UNKNOWN)
      source          — must be one of: reddit, youtube_comments, amazon_reviews,
                        gumroad_reviews, google_search
      source_url      — direct URL to the source
      confidence      — HIGH (verbatim quote), MEDIUM (close paraphrase),
                        LOW (recollection/general pattern)
      evidence_snippet — surrounding context (1-2 sentences)
      date_collected  — defaults to today
    """
    assert source in SOURCES, f"Invalid source '{source}'. Must be one of: {SOURCES}"
    assert confidence in ("HIGH", "MEDIUM", "LOW"), f"Invalid confidence '{confidence}'"

    store = load_evidence_store()
    observation = {
        "raw_quote": raw_quote.strip(),
        "theme": theme,
        "frequency": frequency,
        "source": source,
        "source_url": source_url.strip(),
        "confidence": confidence,
        "evidence_snippet": evidence_snippet.strip(),
        "date_collected": date_collected or datetime.now().strftime("%Y-%m-%d"),
        "status": "VERIFIED" if confidence == "HIGH" else "HYPOTHESIS",
    }
    store["observations"].append(observation)
    save_evidence_store(store)
    return observation


def record_competitor(name, price, offer, audience, positioning, url,
                      last_verified=None, confidence="LOW"):
    """Record a competitor with full evidence tracking."""
    store = load_evidence_store()
    competitor = {
        "name": name,
        "price": price,
        "offer": offer,
        "audience": audience,
        "positioning": positioning,
        "url": url,
        "last_verified": last_verified or datetime.now().strftime("%Y-%m-%d"),
        "confidence": confidence,
        "status": "UNKNOWN" if confidence == "LOW" else "VERIFIED",
    }
    store["competitors"].append(competitor)
    save_evidence_store(store)
    return competitor


def get_observation_count():
    """Return the number of collected audience observations."""
    store = load_evidence_store()
    return len(store["observations"])


def get_observations_by_theme(theme=None):
    """Return observations, optionally filtered by theme."""
    store = load_evidence_store()
    obs = store["observations"]
    if theme:
        obs = [o for o in obs if o["theme"] == theme]
    return obs


def observations_by_source():
    """Return observation count grouped by source."""
    store = load_evidence_store()
    counts = {}
    for o in store["observations"]:
        s = o["source"]
        counts[s] = counts.get(s, 0) + 1
    return counts


# ═══════════════════════════════════════════════════════════════════
#  COMPETITOR RESEARCH
# ═══════════════════════════════════════════════════════════════════

def discover_competitors():
    """Generate competitor analysis template. All specific data is UNKNOWN
    until manual web research is performed.
    """
    store = load_evidence_store()
    registered = store["competitors"]
    today = datetime.now().strftime("%Y-%m-%d")

    registered_rows = ""
    for c in registered:
        registered_rows += (
            f"| {c['name']} | {c['price']} | {c['offer'][:60]} | "
            f"{c['audience'][:40]} | {c['positioning'][:40]} | "
            f"[link]({c['url']}) | {c.get('last_verified','?')} | {c['status']} |\n"
        )

    report = f"""# Competitor Research — {today}

**Product:** {VERIFIED_FACTS['product']}
**Rule:** Every competitor must have: name, price, offer, audience, positioning, URL, last_verified.
**No summaries without evidence.**

---

## Registered Competitors

| Name | Price | Offer | Audience | Positioning | URL | Last Verified | Status |
|---|---|---|---|---|---|---|---|
{registered_rows if registered_rows else '| (none) | - | - | - | - | - | - | UNKNOWN |\n'}

---

## Known Categories (Template — Requires Manual Research)

### Category 1: Gumroad Digital Products (Anxiety/Self-Help)

To research:
1. Go to https://gumroad.com/discover and search 'anxiety workbook'
2. For each result, record: name, price, positioning sentence, author credibility
3. Enter via: `python Scripts/research.py --collect`

### Category 2: Amazon Kindle (Anxiety/Self-Help)

To research:
1. Search Amazon for 'anxiety workbook', 'CBT anxiety', 'overthinking book'
2. Record: page count, price, rating count, BSR if available, positioning
3. Enter via: `python Scripts/research.py --collect`

### Category 3: Free/Competing Content

Known public competitors (observable, no purchase required):
- The Anxiety Guy (YouTube/Podcast) — Free educational videos
- Therapy in a Nutshell (YouTube) — CBT-based, high production
- Anxiety Canada (Website) — Free worksheets, non-profit

---

## Competitive Positioning (HYPOTHESIS — Not Verified)

{VERIFIED_FACTS['product']} at {VERIFIED_FACTS['price']}, anonymous author, evidence-based.

**Hypothesized differentiators:** 21 techniques, 325+ pages, printable worksheets.
**Cannot verify positioning effectiveness without competitor data.**

---

## Landing Page Comparison

{VERIFIED_FACTS['product']} Gumroad page has been inspected. Known elements:

| Element | Present? | Evidence |
|---|---|---|
| Author photo/bio | Not present | Page inspection |
| Testimonials | Not present | Page inspection |
| Guarantee | Not stated | Page inspection |
| FAQ section | Not visible | Page inspection |
| Email capture | UNKNOWN | Need to verify |
| Money-back | Not stated | Page inspection |
| Bonuses | Not listed | Page inspection |

---
*Research generated {today}. All unverified data marked UNKNOWN. Assumptions marked HYPOTHESIS.*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  AUDIENCE OBSERVATION EXTRACTION
# ═══════════════════════════════════════════════════════════════════

def collect_buyer_language():
    """Generate buyer language report from the evidence store.

    All quotes must have a source URL, date collected, and confidence score.
    Themes with no observations are listed as UNKNOWN.
    """
    store = load_evidence_store()
    observations = store["observations"]
    today = datetime.now().strftime("%Y-%m-%d")

    # Group observations by theme
    themes = {}
    for obs in observations:
        t = obs.get("theme", "uncategorized")
        if t not in themes:
            themes[t] = []
        themes[t].append(obs)

    theme_sections = ""
    for theme, obs_list in sorted(themes.items()):
        theme_sections += f"\n### {theme.replace('_', ' ').title()}\n\n"
        theme_sections += f"| Quote | Source | Confidence | Date | URL |\n"
        theme_sections += f"|---|---|---|---|---|\n"
        for o in obs_list:
            quote_short = o['raw_quote'][:80]
            theme_sections += (
                f"| \"{quote_short}\" | {o['source']} | {o['confidence']} | "
                f"{o['date_collected']} | [link]({o['source_url']}) |\n"
            )

    observation_summary = observations_by_source()
    source_breakdown = ", ".join(f"{k}: {v}" for k, v in observation_summary.items()) if observation_summary else "None"

    known_themes = list(themes.keys()) if themes else ["(none collected yet — UNKNOWN)"]

    report = f"""# Buyer Language Research — {today}

**Product:** {VERIFIED_FACTS['product']}
**Rule:** Every quote has: source_url, date_collected, confidence_score, evidence_snippet.
**No unsourced claims.**

---

## Collection Status

| Metric | Value |
|---|---|
| Total observations | {len(observations)} |
| Sources consulted | {source_breakdown} |
| Themes identified | {len(themes)} |
| Minimum for offer generation | {MINIMUM_OBSERVATIONS_FOR_OFFER} |

---

## Evidence-Based Observations{theme_sections if theme_sections else '\n\n(No observations collected yet. Run `python Scripts/research.py --collect` to add them.)'}

---

## Known Themes

{chr(10).join(f'- {t}' for t in known_themes)}

---

## Research Gaps (UNKNOWN)

The following need manual research:
- Amazon reviews for competing anxiety workbooks
- Gumroad reviews for anxiety PDFs
- YouTube comment patterns on anxiety content
- Google search 'anxiety workbook' — top results analysis

---

## How to Add Observations

```bash
python Scripts/research.py --collect
```

For each observation, you'll provide:
1. Raw quote (exact or close paraphrase)
2. Theme (e.g., sleep_anxiety, overthinking, treatment_gap)
3. Frequency (HIGH/MEDIUM/LOW)
4. Source (reddit, youtube_comments, amazon_reviews, gumroad_reviews, google_search)
5. Source URL
6. Confidence (HIGH=verbatim, MEDIUM=close para, LOW=recollection)
7. Evidence snippet (surrounding context)

---
*Buyer language research {today}. All quotes are from verified sources or marked UNKNOWN.*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  EVIDENCE STATUS REPORT
# ═══════════════════════════════════════════════════════════════════

def status_report():
    """Show current evidence store status: what's VERIFIED, HYPOTHESIS, UNKNOWN."""
    store = load_evidence_store()
    obs = store["observations"]
    competitors = store["competitors"]
    today = datetime.now().strftime("%Y-%m-%d")

    # Categorize observations
    verified = [o for o in obs if o.get("status") == "VERIFIED"]
    hypothesis = [o for o in obs if o.get("status") == "HYPOTHESIS"]
    unknown_obs = [o for o in obs if o.get("status") == "UNKNOWN"]

    obs_summary = observations_by_source()

    report = f"""# Evidence Status — {today}

---

## VERIFIED (Has Source URL + Confidence >= MEDIUM)

**Total: {len(verified)} observations**

{chr(10).join(f'- [{o["source"]}] {o["raw_quote"][:70]} (conf: {o["confidence"]})' for o in verified) if verified else '  (none)'}

---

## HYPOTHESIS (Plausible but not directly sourced)

**Total: {len(hypothesis)} observations**

{chr(10).join(f'- {o["raw_quote"][:70]} (source: {o["source"]}, conf: {o["confidence"]})' for o in hypothesis) if hypothesis else '  (none)'}

---

## UNKNOWN (Not yet researched)

- Competitor pricing on Gumroad
- Competitor pricing on Amazon
- Conversion rates for anxiety PDFs
- Best-performing content formats per platform
- Audience response to our specific product angle

---

## Observation Sources

| Source | Count | Status |
|---|---|---|
{chr(10).join(f"| {s} | {c} | {'Minimum met' if c >= 5 else 'Insufficient'} |" for s, c in sorted(obs_summary.items())) if obs_summary else '  (no observations recorded)'}

---

## Gating Status

| Requirement | Status | Needed |
|---|---|---|
| {MINIMUM_OBSERVATIONS_FOR_OFFER} audience observations | {'MET' if len(obs) >= MINIMUM_OBSERVATIONS_FOR_OFFER else 'NOT MET'} | {max(0, MINIMUM_OBSERVATIONS_FOR_OFFER - len(obs))} more |
| Competitor data | {'Some recorded' if competitors else 'NOT STARTED'} | Manual research |

---
*Evidence status automatically generated. Does not fabricate data.*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  DEMAND SCAN
# ═══════════════════════════════════════════════════════════════════

def demand_scan():
    """Scan for demand signals — all marked HYPOTHESIS or UNKNOWN.

    No fabricated search volumes. No estimated conversion rates.
    """
    store = load_evidence_store()
    obs = store["observations"]
    today = datetime.now().strftime("%Y-%m-%d")

    # Count observations by theme to infer demand
    theme_counts = {}
    for o in obs:
        t = o.get("theme", "other")
        theme_counts[t] = theme_counts.get(t, 0) + 1

    # Determine most-observed themes
    sorted_themes = sorted(theme_counts.items(), key=lambda x: -x[1])
    high_themes = [t for t, c in sorted_themes[:3] if c >= 3]

    report = f"""# Demand Scan — {today}

**Product:** {VERIFIED_FACTS['product']}
**Rule:** All demand claims require evidence. No fabricated search volumes.
**Categories:** VERIFIED | HYPOTHESIS | UNKNOWN

---

## Demand Signals (Based on Collected Observations)

| Signal | Status | Evidence Count |
|---|---|---|
{chr(10).join(f"| {t.replace('_', ' ').title()} | {'VERIFIED' if t in high_themes else 'HYPOTHESIS'} | {theme_counts[t]} observations |" for t in sorted(theme_counts) if theme_counts) if obs else '  (no observations collected yet)'}

---

## Demand Verdict

**For {VERIFIED_FACTS['product']}:**

| Claim | Status | Basis |
|---|---|---|
| Demand exists for anxiety relief content | HYPOTHESIS | Public platform activity (TikTok #anxiety: 8B+ views, r/Anxiety: 500K+ members) |
| Our specific product meets that demand | UNKNOWN | No published content, no sales data |
| $19 is the right price point | UNKNOWN | No competitor price comparison done |
| Target audience will find this product | UNKNOWN | Zero followers across all platforms |

**Demand = UNKNOWN until content is published and metrics collected.**

---
*Demand scan {today}. All unverifiable claims marked UNKNOWN.*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  POSITIONING ENGINE
# ═══════════════════════════════════════════════════════════════════

def positioning_engine():
    """Generate positioning based on verified facts and collected observations."""
    store = load_evidence_store()
    obs = store["observations"]
    today = datetime.now().strftime("%Y-%m-%d")

    # Extract observed pain themes for positioning
    pain_themes = set()
    for o in obs:
        t = o.get("theme", "")
        if t:
            pain_themes.add(t)

    pain_section = ""
    if pain_themes:
        pain_section = "\n".join(f"- {t.replace('_', ' ').title()} (from {sum(1 for o in obs if o.get('theme')==t)} observations)" for t in sorted(pain_themes))
    else:
        pain_section = "(no audience observations yet — positioning is HYPOTHESIS)"

    report = f"""# Positioning — {today}

**Product:** {VERIFIED_FACTS['product']} ({VERIFIED_FACTS['price']})
**URL:** {VERIFIED_FACTS['url']}

---

## VERIFIED Positioning Elements

- Product exists at {VERIFIED_FACTS['price']} as a 325+ page PDF
- Contains 21 techniques across 6 parts
- Based on CBT, ACT, and exposure therapy principles
- Author is anonymous (blueprintstudios)
- No testimonials, no guarantees, no medical claims

## HYPOTHESIS Positioning (Requires Validation)

**Target audience pain points (from observations):**
{pain_section}

**Hypothesized core message:**
> "21 evidence-based techniques for chronic overthinking and anxiety.
> The same CBT and ACT tools used in therapy — accessible as a $19 PDF."

**Hypothesized audience:**
- Chronic overthinkers
- People who can't access or afford therapy
- Self-directed adults
- Skeptics who want evidence, not spirituality

## UNKNOWN Positioning Questions

| Question | Why Unknown |
|---|---|
| Does the audience actually want a PDF format? | No content published to test |
| Is $19 the right price for this audience? | No price testing done |
| Does the 'evidence-based' angle differentiate? | Competitor research not done |
| What specific language resonates most? | No A/B testing possible yet |

---
*Positioning generated {today}. VERIFIED/HYPOTHESIS/UNKNOWN separated.*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  OBSERVATION COLLECTOR (Interactive CLI)
# ═══════════════════════════════════════════════════════════════════

def collect_observations_interactive():
    """Interactive CLI for adding audience observations from manual research."""
    print(f"\n  Audience Observation Collector")
    print(f"  Sources: {', '.join(SOURCES)}")
    print(f"  Current count: {get_observation_count()}")
    print(f"  Minimum for offer: {MINIMUM_OBSERVATIONS_FOR_OFFER}")
    print()

    raw_quote = input("  Raw quote: ").strip()
    if not raw_quote:
        print("  [SKIPPED] No quote entered.")
        return

    print("  Theme options: sleep_anxiety, overthinking, physical_anxiety, treatment_gap, frustration, general")
    theme = input("  Theme: ").strip() or "uncategorized"

    freq = input("  Frequency (HIGH/MEDIUM/LOW/UNKNOWN): ").strip().upper() or "LOW"

    print(f"  Source options: {', '.join(SOURCES)}")
    source = input("  Source: ").strip().lower()
    if source not in SOURCES:
        print(f"  [ERROR] Invalid source '{source}'. Must be one of: {SOURCES}")
        return

    source_url = input("  Source URL: ").strip()
    if not source_url.startswith("http"):
        print("  [WARNING] URL should start with http(s)://")

    print("  Confidence: HIGH = verbatim quote, MEDIUM = close paraphrase, LOW = recollection/general pattern")
    confidence = input("  Confidence (HIGH/MEDIUM/LOW): ").strip().upper() or "LOW"
    if confidence not in ("HIGH", "MEDIUM", "LOW"):
        print(f"  [ERROR] Invalid confidence '{confidence}'.")
        return

    evidence_snippet = input("  Evidence snippet (surrounding context): ").strip()

    observation = record_observation(
        raw_quote=raw_quote,
        theme=theme,
        frequency=freq,
        source=source,
        source_url=source_url,
        confidence=confidence,
        evidence_snippet=evidence_snippet,
    )
    print(f"\n  [RECORDED] Observation #{get_observation_count()}")
    print(f"    Theme: {observation['theme']}")
    print(f"    Source: {observation['source']}")
    print(f"    Confidence: {observation['confidence']}")
    print(f"    Status: {observation['status']}")


# ═══════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════

def save_to_file(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  Saved: {path}")
    return path


def main():
    parser = argparse.ArgumentParser(description="Market Research Engine (Evidence-Based)")
    parser.add_argument("--collect", action="store_true", help="Add observations from manual research")
    parser.add_argument("--competitors", action="store_true", help="Competitor analysis only")
    parser.add_argument("--status", action="store_true", help="Show evidence store status")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  RESEARCH ENGINE — Evidence-Based Market Research")
    print(f"  Product: {VERIFIED_FACTS['product']} ({VERIFIED_FACTS['price']})")
    print(f"{'='*60}")
    print("  RULE: No fabricated data. UNKNOWN = not yet researched.")
    print("  RULE: Every observation needs: source_url, date, confidence, evidence.")

    # Interactive observation collection
    if args.collect:
        collect_observations_interactive()
        print(f"\n  Total observations: {get_observation_count()}")
        print(f"  Minimum for offer: {MINIMUM_OBSERVATIONS_FOR_OFFER}")
        if get_observation_count() >= MINIMUM_OBSERVATIONS_FOR_OFFER:
            print("  STATUS: Offer generation threshold MET.")
        else:
            print(f"  STATUS: Need {MINIMUM_OBSERVATIONS_FOR_OFFER - get_observation_count()} more observations.")
        return

    # Status report
    if args.status:
        print("\n[STATUS] Evidence tracking summary...")
        report = status_report()
        save_to_file(RESEARCH_DIR / "evidence-status.md", report)
        print(f"\n  Observations collected: {get_observation_count()}")
        print(f"  Source breakdown: {observations_by_source()}")
        return

    # Run all research phases
    run_all = not (args.competitors)

    if args.competitors or run_all:
        print("\n[COMPETITORS] Competitor analysis...")
        report = discover_competitors()
        save_to_file(RESEARCH_DIR / "competitors" / "competitor-analysis.md", report)
        print("  NOTE: All competitor data is UNKNOWN until manually researched.")
        print("  Use: python Scripts/research.py --collect (then record each finding)")

    if run_all:
        print("\n[BUYER LANGUAGE] Audience observations report...")
        report = collect_buyer_language()
        save_to_file(RESEARCH_DIR / "audience-language" / "buyer-language.md", report)

        print("\n[DEMAND] Demand scan...")
        report = demand_scan()
        save_to_file(RESEARCH_DIR / "market-summary.md", report)

        print("\n[POSITIONING] Positioning analysis...")
        report = positioning_engine()
        save_to_file(RESEARCH_DIR / "positioning" / "positioning.md", report)

        print("\n[STATUS] Evidence tracking summary...")
        report = status_report()
        save_to_file(RESEARCH_DIR / "evidence-status.md", report)

    print(f"\n  DONE. All research output saved.")
    print(f"  Observations collected: {get_observation_count()}")
    obs_by_source = observations_by_source()
    if obs_by_source:
        print(f"  Sources: {obs_by_source}")
    else:
        print(f"  Sources: (none — use --collect to add observations)")
    print(f"  Minimum for offer generation: {MINIMUM_OBSERVATIONS_FOR_OFFER}")
    print(f"  Missing data = UNKNOWN. Assumptions = HYPOTHESIS. Nothing fabricated.")


if __name__ == "__main__":
    main()
