#!/usr/bin/env python3
"""Product-Opportunity-Agent — Opportunity identification, validation, and scoring.

Validates market gaps from research intelligence, scores opportunities against
a weighted model (demand 40%, feasibility 30%, revenue 30%), and produces
actionable briefs for the Product-Builder-Agent.

Three workflows from workflows.md:

  Workflow 1 — Daily opportunity pipeline review
    → Fetch briefs → analyse → cross-ref catalog → score → select top 1-3 → hand off

  Workflow 2 — Opportunity validation
    → Validate single opportunity → score → promote/flag/archive → log

  Workflow 3 — Weekly recommendation batch
    → Aggregate → rank → generate report → hand off to COO-Agent → log

Usage:
    # Workflow 1: Daily pipeline review
    python agent.py --daily

    # Workflow 2: Validate a specific brief
    python agent.py --validate path/to/brief.md

    # Workflow 2: Batch validate all pending briefs
    python agent.py --queue

    # Workflow 3: Weekly aggregation and report
    python agent.py --weekly

    # Info commands
    python agent.py --list-validated
    python agent.py --list-briefs
    python agent.py --stats
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

# ── Fix Windows console encoding ─────────────────────────────────────────────
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Paths ────────────────────────────────────────────────────────────────────

AGENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = AGENT_DIR.parent.parent  # Business-OS root

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ── Environment ──────────────────────────────────────────────────────────────

try:
    from Agents.Shared.env import load_env, status_banner
except ImportError:
    def load_env(_agent_name: str = "") -> dict[str, str]:
        from dotenv import load_dotenv
        load_dotenv()
        return {k: os.environ.get(k, "") for k in [
            "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "NVIDIA_API_KEY",
            "OPENROUTER_API_KEY", "GEMINI_API_KEY",
        ]}

    def status_banner(keys: dict[str, str], agent_name: str) -> None:
        print(f"\n{'='*60}")
        print(f"  {agent_name}")
        print(f"{'='*60}")
        has_openai = bool(keys.get("OPENAI_API_KEY"))
        has_anthropic = bool(keys.get("ANTHROPIC_API_KEY"))
        print(f"  API Keys: OPENAI={'OK' if has_openai else 'MISSING'}, "
              f"ANTHROPIC={'OK' if has_anthropic else 'MISSING'}")
        print(f"{'='*60}\n")

# ── Provider bridge ──────────────────────────────────────────────────────────

try:
    from Businesses.Digital_Products_Business.Creative.provider import call_llm_for_task
except ImportError:
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "provider",
        str(PROJECT_ROOT / "Businesses" / "Digital-Products-Business"
            / "Creative" / "provider.py"),
    )
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    call_llm_for_task = _mod.call_llm_for_task

# ── Constants ────────────────────────────────────────────────────────────────

AGENT_NAME = "Product-Opportunity-Agent"

RESEARCH_BRIEFS_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Research"
    / "Intelligence"
    / "routed"
)

VALIDATED_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Research"
    / "Intelligence"
    / "validated"
)

PRODUCT_OUTPUT_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Products"
    / "Factory"
    / "output"
)

REVIEW_BATCH_DIR = AGENT_DIR / "review-batch"
ARCHIVE_DIR = AGENT_DIR / "archived"

for d in [VALIDATED_DIR, REVIEW_BATCH_DIR, ARCHIVE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Opportunity Scoring Model weights
SCORE_WEIGHTS = {
    "demand": 0.40,
    "feasibility": 0.30,
    "revenue": 0.30,
}

# Thresholds
VALIDATED_THRESHOLD = 7.0
REVIEW_THRESHOLD = 4.0  # Below 4 → archive

# Product types for recommendation
PRODUCT_TYPES = [
    "workbook", "planner", "checklist", "journal", "prompt_pack",
    "printable", "canva_template", "notion_template", "business_template",
    "tracker", "cheat_sheet", "mini_guide", "digital_toolkit",
    "swipe_file", "lead_magnet", "course_outline",
]


# ═══════════════════════════════════════════════════════════════════════════════
# OPPORTUNITY SCORER
# ═══════════════════════════════════════════════════════════════════════════════


class OpportunityScorer:
    """Validates and scores product opportunities.

    Scoring model (from workflows.md):
      - Demand (40%): audience interest, search volume, pain-point intensity
      - Feasibility (30%): effort to produce, resources required, time to market
      - Revenue (30%): price point, market size, conversion likelihood
    """

    @staticmethod
    def score(
        opportunity: dict[str, Any],
        by_llm: bool = True,
    ) -> dict[str, Any]:
        """Apply the weighted scoring model to an opportunity.

        Returns the opportunity with score breakdown, total, recommendation,
        and status applied.
        """
        if by_llm:
            scores = OpportunityScorer._llm_score(opportunity)
        else:
            scores = OpportunityScorer._default_score(opportunity)

        # Calculate weighted total
        total = (
            scores.get("demand", 0) * SCORE_WEIGHTS["demand"]
            + scores.get("feasibility", 0) * SCORE_WEIGHTS["feasibility"]
            + scores.get("revenue", 0) * SCORE_WEIGHTS["revenue"]
        )
        total = round(total, 1)

        # Determine status
        if total >= VALIDATED_THRESHOLD:
            status = "validated"
            recommendation = "promote"
        elif total >= REVIEW_THRESHOLD:
            status = "flagged"
            recommendation = "review"
        else:
            status = "archived"
            recommendation = "archive"

        opportunity["score"] = {
            "demand": round(scores.get("demand", 0), 1),
            "feasibility": round(scores.get("feasibility", 0), 1),
            "revenue": round(scores.get("revenue", 0), 1),
            "total": total,
            "weights": dict(SCORE_WEIGHTS),
        }
        opportunity["status"] = status
        opportunity["recommendation"] = recommendation
        opportunity["scored_at"] = datetime.now(timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        )
        return opportunity

    @staticmethod
    def _default_score(opportunity: dict) -> dict[str, float]:
        """Heuristic baseline scoring when LLM is unavailable."""
        demand = 5.0
        feasibility = 5.0
        revenue = 5.0

        topic = (opportunity.get("topic", "") or "").lower()
        desc = (opportunity.get("description", "") or "").lower()
        combined = f"{topic} {desc}"

        # Demand signals
        demand_boost = 0
        for signal in ["urgent", "growing", "trending", "high demand", "pain point",
                        "struggling", "hard to", "difficult", "frustrated"]:
            if signal in combined:
                demand_boost += 1
        demand = min(10.0, 5.0 + demand_boost)

        # Revenue signals
        rev_boost = 0
        for signal in ["premium", "high ticket", "recurring", "subscription",
                        "$", "pricing", "willing to pay"]:
            if signal in combined:
                rev_boost += 1
        revenue = min(10.0, 5.0 + rev_boost)

        return {"demand": demand, "feasibility": feasibility, "revenue": revenue}

    @staticmethod
    def _llm_score(opportunity: dict) -> dict[str, float]:
        """Score dimensions using the LLM."""
        topic = opportunity.get("topic", "")
        desc = opportunity.get("description", "")
        product_type = opportunity.get("suggested_product_type", "")
        price = opportunity.get("suggested_price", 0)

        prompt = f"""Score this product opportunity on three dimensions from 0-10.

Return ONLY a JSON object with keys: demand, feasibility, revenue.

Scoring guidance:
  - demand (0-10): audience interest, search volume, pain-point intensity, trend trajectory
  - feasibility (0-10): production effort, resources needed, time to market, expertise required
  - revenue (0-10): price point viability, market size, conversion likelihood, margin potential

Be critical. Scores should follow a rough normal distribution centered at 5.
Only scores 8+ indicate exceptional opportunity. Scores 3- indicate weak opportunity.

Topic: {topic}
Description: {desc[:500]}
Suggested Type: {product_type}
Suggested Price: ${price}

JSON:
"""
        try:
            raw = call_llm_for_task(prompt, task="research")
            if raw:
                json_match = re.search(r"\{.*\}", raw, re.DOTALL)
                if json_match:
                    scores = json.loads(json_match.group(0))
                    return {
                        "demand": float(scores.get("demand", 5)),
                        "feasibility": float(scores.get("feasibility", 5)),
                        "revenue": float(scores.get("revenue", 5)),
                    }
        except Exception:
            pass

        return OpportunityScorer._default_score(opportunity)


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT OPPORTUNITY AGENT
# ═══════════════════════════════════════════════════════════════════════════════


class ProductOpportunityAgent:
    """Analyses market intelligence, scores opportunities, and produces
    validated briefs for downstream product creation."""

    def __init__(self, env: dict[str, str]):
        self.env = env
        self.scorer = OpportunityScorer()
        self._today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self._now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 1: Daily opportunity pipeline review
    # ──────────────────────────────────────────────────────────────────────────

    def run_daily_pipeline(self) -> dict:
        """Workflow 1 — Full daily opportunity pipeline review.

        Steps:
          1. Fetch latest product briefs from Research/Intelligence/routed/
          2. Analyse each for trend signals, pain points, and content gaps
          3. Cross-reference against existing product catalog
          4. Score each opportunity
          5. Select top 1-3 for validation
          6. Format validated briefs
          7. Hand off to Product-Builder-Agent
          8. Log results
        """
        results: list[dict] = []

        # ── Step 1: Fetch briefs ─────────────────────────────────────────
        briefs = self._get_todays_briefs()
        if not briefs:
            # Fallback: use newest briefs
            briefs = self._get_newest_briefs(limit=3)

        if not briefs:
            return {
                "status": "info",
                "workflow": "daily_pipeline",
                "message": "No product briefs available for processing.",
                "opportunities": [],
            }

        # ── Steps 2-4: Analyse, cross-ref, score ─────────────────────────
        for brief_file in briefs:
            print(f"\n  Processing: {brief_file.name}")
            opportunity = self._brief_to_opportunity(brief_file)

            if not opportunity.get("topic"):
                print(f"  ⚠️  Could not extract topic, skipping")
                continue

            # Cross-reference with existing catalog
            duplication = self._check_catalog(opportunity["topic"])
            if duplication:
                opportunity["duplication_warning"] = duplication
                print(f"  ⚠️  Possible duplication with: {duplication['product_id']}")

            # Score
            opportunity = self.scorer.score(opportunity)
            results.append(opportunity)

            # ── Step 5-6: Promote/flag/archive based on score ────────────
            self._save_result(opportunity)
            self._log_processing(opportunity)

            score_total = opportunity["score"]["total"]
            icon = "✅" if opportunity["status"] == "validated" else (
                "📋" if opportunity["status"] == "flagged" else "🗄️"
            )
            print(f"  {icon} Score: {score_total}/10 — {opportunity['status']}")

        # ── Step 7: Hand off top validated to Product-Builder-Agent ───────
        validated = [r for r in results if r.get("status") == "validated"]
        top_validated = validated[:3]

        handoff = self._handoff_to_builder(top_validated) if top_validated else None

        # ── Step 8: Summary ──────────────────────────────────────────────
        return {
            "status": "success",
            "workflow": "daily_pipeline",
            "date": self._today,
            "briefs_processed": len(results),
            "validated": len(validated),
            "flagged": len([r for r in results if r.get("status") == "flagged"]),
            "archived": len([r for r in results if r.get("status") == "archived"]),
            "opportunities": results,
            "handoff": handoff,
        }

    def _get_todays_briefs(self) -> list[Path]:
        """Find product briefs matching today's date."""
        if not RESEARCH_BRIEFS_DIR.exists():
            return []
        pattern = f"product-brief-{self._today}.md"
        return [p for p in RESEARCH_BRIEFS_DIR.glob(pattern) if p.is_file()]

    def _get_newest_briefs(self, limit: int = 3) -> list[Path]:
        """Get the N most recent product briefs."""
        if not RESEARCH_BRIEFS_DIR.exists():
            return []
        briefs = sorted(
            RESEARCH_BRIEFS_DIR.glob("product-brief-*.md"),
            reverse=True,
        )
        return briefs[:limit]

    def _brief_to_opportunity(self, brief_path: Path) -> dict[str, Any]:
        """Parse a brief markdown file into a structured opportunity dict."""
        text = brief_path.read_text(encoding="utf-8")

        opportunity: dict[str, Any] = {
            "source": brief_path.name,
            "source_path": str(brief_path.resolve()),
            "topic": "",
            "description": "",
            "suggested_product_type": "",
            "suggested_price": 0.0,
            "recommendations": [],
            "duplication_warning": None,
            "brief_date": self._extract_date(brief_path.name),
        }

        # ── Extract topic from H1 ────────────────────────────────────────
        h1_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
        if h1_match:
            heading = h1_match.group(1).strip()
            heading = re.sub(r"^🔍\s*", "", heading)
            heading = re.sub(r"\s*[—\-–]\s*.*$", "", heading).strip()
            if heading.lower() not in ("product brief", "brief", ""):
                opportunity["topic"] = heading

        # ── Extract sections ─────────────────────────────────────────────
        sections: dict[str, str] = {}
        current_heading = "preamble"
        current_lines: list[str] = []
        for line in text.split("\n"):
            h_match = re.match(r"^##\s+(.+)$", line)
            if h_match:
                if current_lines:
                    sections[current_heading] = "\n".join(current_lines).strip()
                current_heading = h_match.group(1).strip()
                current_lines = []
            else:
                current_lines.append(line)
        if current_lines:
            sections[current_heading] = "\n".join(current_lines).strip()

        # ── Extract from Product Recommendations ─────────────────────────
        recs_text = (
            sections.get("Product Recommendations")
            or sections.get("Recommendations")
            or ""
        )
        if recs_text:
            recs = re.findall(r"^\d+\.\s+(.+)$", recs_text, re.MULTILINE)
            opportunity["recommendations"] = [r.strip() for r in recs]
            opportunity["description"] = " ".join(
                opportunity["recommendations"]
            )[:500]

            # Infer product type from recommendations
            recs_lower = recs_text.lower()
            type_map = {
                "lead magnet": "lead_magnet", "free pdf": "lead_magnet",
                "checklist": "checklist", "workbook": "workbook",
                "journal": "journal", "planner": "planner",
                "course": "course_outline", "toolkit": "digital_toolkit",
                "template": "canva_template", "guide": "mini_guide",
                "printable": "printable", "tracker": "tracker",
                "email sequence": "digital_toolkit",
                "swipe file": "swipe_file",
            }
            for keyword, ptype in type_map.items():
                if keyword in recs_lower:
                    opportunity["suggested_product_type"] = ptype
                    break

        # ── Extract from Current Product State table ─────────────────────
        state_section = sections.get("Current Product State", "")
        if state_section and not opportunity["description"]:
            brief_desc = re.search(
                r"\|\s*Product\s*\|\s*(.+?)\s*\|", state_section, re.IGNORECASE
            )
            if brief_desc:
                opportunity["description"] = brief_desc.group(1).strip()

        # ── Fetch topic from table if still missing ──────────────────────
        if not opportunity["topic"] and opportunity["description"]:
            opportunity["topic"] = opportunity["description"]

        # ── LLM enrichment for fuzzier fields ────────────────────────────
        if not opportunity["suggested_product_type"]:
            enriched = self._llm_enrich_brief(text)
            if enriched:
                if enriched.get("product_type"):
                    opportunity["suggested_product_type"] = enriched["product_type"]
                if enriched.get("price"):
                    opportunity["suggested_price"] = enriched["price"]
                if enriched.get("tags"):
                    opportunity["tags"] = enriched["tags"]

        return opportunity

    def _extract_date(self, filename: str) -> str | None:
        """Extract ISO date from a product-brief-YYYY-MM-DD.md filename."""
        m = re.search(r"(\d{4}-\d{2}-\d{2})", filename)
        return m.group(1) if m else None

    def _llm_enrich_brief(self, brief_text: str) -> Optional[dict[str, Any]]:
        """Use LLM to extract product type, price, and tags from a brief."""
        prompt = f"""From this product brief, extract the following fields.

Return ONLY a JSON object with these optional keys:
- product_type (str): best product type from: {', '.join(PRODUCT_TYPES)}
- price (float): suggested price in USD
- tags (list[str]): 3-7 relevant tags
- demand_notes (str): 1-sentence note about audience demand
- competitive_notes (str): 1-sentence note about competition

If a field cannot be determined, omit it from the JSON.

BRIEF:
{brief_text[:3000]}

JSON:
"""
        try:
            raw = call_llm_for_task(prompt, task="research")
            if raw:
                json_match = re.search(r"\{.*\}", raw, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group(0))
        except Exception:
            pass
        return None

    def _check_catalog(self, topic: str) -> Optional[dict[str, Any]]:
        """Check if a topic already has a product in the catalog.
        Returns the matching product dict if found, None otherwise."""
        if not PRODUCT_OUTPUT_DIR.exists():
            return None

        topic_lower = topic.lower().strip()
        for fpath in PRODUCT_OUTPUT_DIR.glob("*.json"):
            try:
                data = json.loads(fpath.read_text(encoding="utf-8"))
                title = (data.get("title", "") or "").lower()
                desc = (data.get("description", "") or "").lower()
                product_topic = (data.get("topic", "") or "").lower()

                # Simple overlap check
                keywords = set(topic_lower.split())
                text = f"{title} {desc} {product_topic}"
                overlap = keywords & set(text.split())

                if len(overlap) >= 2:
                    return {
                        "product_id": data.get("product_id", fpath.stem),
                        "title": data.get("title", ""),
                        "overlap_keywords": list(overlap),
                    }
            except (json.JSONDecodeError, OSError):
                pass
        return None

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 2: Opportunity validation
    # ──────────────────────────────────────────────────────────────────────────

    def validate(self, brief_path: str) -> dict:
        """Workflow 2 — Validate a single opportunity brief.

        Steps:
          1. Run quick validation: search volume, existing product scan, competitor analysis
          2. Apply Opportunity Scoring Model
          3. If ≥ 7/10 — promote to validated
          4. If 4-6.9/10 — flag for review batch
          5. If < 4/10 — archive with rationale
          6. Log outcome
        """
        brief_file = Path(brief_path)
        if not brief_file.exists():
            return {"status": "error", "error": f"Brief not found: {brief_path}"}

        # ── Step 1-2: Parse and score ────────────────────────────────────
        opportunity = self._brief_to_opportunity(brief_file)

        if not opportunity.get("topic"):
            return {
                "status": "error",
                "error": f"Could not extract topic from: {brief_path}",
                "opportunity": opportunity,
            }

        # Check catalog for duplication
        duplication = self._check_catalog(opportunity["topic"])
        if duplication:
            opportunity["duplication_warning"] = duplication

        opportunity = self.scorer.score(opportunity)

        # ── Steps 3-5: Route based on score ──────────────────────────────
        self._save_result(opportunity)
        self._log_processing(opportunity)

        status = opportunity["status"]

        if status == "validated":
            handoff = self._handoff_to_builder([opportunity])
            opportunity["handoff"] = handoff

        return {
            "status": "success",
            "workflow": "validate",
            "opportunity": opportunity,
            "score": opportunity.get("score", {}),
            "outcome": status,
        }

    def validate_queue(self) -> dict:
        """Batch validate all product briefs that have not yet been processed."""
        if not RESEARCH_BRIEFS_DIR.exists():
            return {"status": "error", "error": f"Briefs dir not found: {RESEARCH_BRIEFS_DIR}"}

        # Determine which briefs are already processed
        processed_sources = self._get_processed_sources()

        briefs = sorted(RESEARCH_BRIEFS_DIR.glob("product-brief-*.md"), reverse=True)
        pending = [b for b in briefs if b.name not in processed_sources]

        if not pending:
            return {"status": "info", "message": "No pending briefs to validate."}

        results: list[dict] = []
        validated_count = 0
        flagged_count = 0
        archived_count = 0

        for i, brief_path in enumerate(pending):
            print(f"\n  [{i+1}/{len(pending)}] Validating: {brief_path.name}")
            result = self.validate(str(brief_path))
            results.append(result)

            if result.get("outcome") == "validated":
                validated_count += 1
            elif result.get("outcome") == "flagged":
                flagged_count += 1
            else:
                archived_count += 1

        return {
            "status": "success",
            "workflow": "queue",
            "total_pending": len(pending),
            "validated": validated_count,
            "flagged": flagged_count,
            "archived": archived_count,
            "results": results,
        }

    def _get_processed_sources(self) -> set[str]:
        """Return set of source brief filenames already processed."""
        processed: set[str] = set()
        if VALIDATED_DIR.exists():
            for f in VALIDATED_DIR.glob("*.json"):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    src = data.get("source", "")
                    if src:
                        processed.add(src)
                except (json.JSONDecodeError, OSError):
                    pass
        if REVIEW_BATCH_DIR.exists():
            for f in REVIEW_BATCH_DIR.glob("*.json"):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    src = data.get("source", "")
                    if src:
                        processed.add(src)
                except (json.JSONDecodeError, OSError):
                    pass
        return processed

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 3: Weekly recommendation batch
    # ──────────────────────────────────────────────────────────────────────────

    def run_weekly_report(self) -> dict:
        """Workflow 3 — Aggregate, rank, and generate weekly recommendation report.

        Steps:
          1. Aggregate validated opportunities from past 7 days
          2. Rank by combined score
          3. Generate report with top 5
          4. Include market evidence and revenue projections
          5. Flag urgent/seasonal items
          6. Hand off to COO-Agent
          7. Log batch summary
        """
        # ── Step 1: Aggregate from past 7 days ───────────────────────────
        cutoff = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()

        opportunities = self._load_recent_validated(cutoff)
        if not opportunities:
            return {
                "status": "info",
                "workflow": "weekly",
                "message": "No validated opportunities from the past 7 days.",
                "report": None,
            }

        # ── Steps 2-3: Rank by score, select top 5 ───────────────────────
        opportunities.sort(
            key=lambda o: o.get("score", {}).get("total", 0), reverse=True
        )
        top5 = opportunities[:5]

        # ── Step 4: Generate report ──────────────────────────────────────
        report = self._build_weekly_report(top5)

        report_path = (
            PROJECT_ROOT
            / "Businesses"
            / "Digital-Products-Business"
            / "Research"
            / "Intelligence"
            / f"weekly-recommendations-{self._today}.json"
        )
        report_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        # ── Step 6: Hand off to COO-Agent ────────────────────────────────
        handoff = self._handoff_to_coo(report)

        # ── Step 7: Log ──────────────────────────────────────────────────
        self._log_weekly(report)

        return {
            "status": "success",
            "workflow": "weekly",
            "report_period": f"7 days ending {self._today}",
            "total_opportunities_scored": len(opportunities),
            "top_5": [
                {"topic": o.get("topic", ""), "score": o.get("score", {}).get("total", 0)}
                for o in top5
            ],
            "report_path": str(report_path),
            "handoff": handoff,
        }

    def _load_recent_validated(self, cutoff_iso: str) -> list[dict]:
        """Load validated & flagged opportunities created after cutoff."""
        opportunities: list[dict] = []

        for src_dir in [VALIDATED_DIR, REVIEW_BATCH_DIR]:
            if not src_dir.exists():
                continue
            for fpath in src_dir.glob("*.json"):
                try:
                    data = json.loads(fpath.read_text(encoding="utf-8"))
                    scored_at = data.get("scored_at", "")
                    if scored_at and scored_at >= cutoff_iso:
                        opportunities.append(data)
                except (json.JSONDecodeError, OSError):
                    pass

        return opportunities

    def _build_weekly_report(self, top5: list[dict]) -> dict:
        """Assemble the weekly recommendation report structure."""
        report = {
            "report_type": "weekly_product_recommendations",
            "generated_at": self._now_iso,
            "period_end": self._today,
            "period_days": 7,
            "total_validated": len(top5),
            "recommendations": [],
            "urgent_flags": [],
            "summary": "",
        }

        # Use LLM to generate summary text if available
        top_descriptions = "\n".join(
            f"- {o.get('topic', '')} (score: {o.get('score', {}).get('total', 0)})"
            for o in top5
        )
        summary_prompt = f"""Write a 2-3 sentence executive summary for the top product opportunities this week.

Top opportunities:
{top_descriptions}

Focus on strategic value, timing, and expected revenue impact.
"""
        try:
            summary = call_llm_for_task(summary_prompt, task="research")
            if summary:
                report["summary"] = summary.strip()[:500]
        except Exception:
            report["summary"] = (
                f"{len(top5)} validated product opportunities identified this week "
                f"(ending {self._today}). Top score: {top5[0].get('score', {}).get('total', 0)}/10."
            )

        for opp in top5:
            entry = {
                "topic": opp.get("topic", ""),
                "score": opp.get("score", {}),
                "suggested_product_type": opp.get("suggested_product_type", ""),
                "suggested_price": opp.get("suggested_price", 0),
                "source": opp.get("source", ""),
                "source_date": opp.get("brief_date", ""),
                "recommendations": opp.get("recommendations", []),
                "duplication_warning": opp.get("duplication_warning"),
            }
            report["recommendations"].append(entry)

            # Flag urgent or seasonal
            topic_lower = (opp.get("topic", "") or "").lower()
            urgent_signals = ["urgent", "limited time", "seasonal", "holiday",
                              "new year", "back to school", "summer", "christmas"]
            for signal in urgent_signals:
                if signal in topic_lower:
                    report["urgent_flags"].append({
                        "topic": opp["topic"],
                        "reason": f"Signal detected: '{signal}'",
                        "score": opp.get("score", {}).get("total", 0),
                    })
                    break

        return report

    def _handoff_to_builder(self, opportunities: list[dict]) -> Optional[dict]:
        """Hand off validated opportunities to Product-Builder-Agent.

        Writes dispatch-style instructions so the downstream agent can
        pick them up and generate products.
        """
        if not opportunities:
            return None

        handoff = {
            "type": "opportunity_handoff",
            "from": AGENT_NAME,
            "to": "Product-Builder-Agent",
            "generated_at": self._now_iso,
            "count": len(opportunities),
            "opportunities": [
                {
                    "topic": o.get("topic", ""),
                    "description": (
                        o.get("description", "") or o.get("source", "")
                    )[:200],
                    "suggested_type": o.get("suggested_product_type", ""),
                    "suggested_price": o.get("suggested_price", 0),
                    "score": o.get("score", {}).get("total", 0),
                    "score_breakdown": o.get("score", {}),
                    "source": o.get("source", ""),
                    "recommendations": o.get("recommendations", []),
                }
                for o in opportunities
            ],
        }

        # Write to Product-Builder-Agent's inbox
        builder_inbox = AGENT_DIR / "inbox"
        builder_inbox.mkdir(parents=True, exist_ok=True)
        handoff_file = builder_inbox / f"handoff-{self._today}-{uuid.uuid4().hex[:4]}.json"
        handoff_file.write_text(
            json.dumps(handoff, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        return {
            "handoff_path": str(handoff_file),
            "n_opportunities": len(opportunities),
        }

    def _handoff_to_coo(self, report: dict) -> dict:
        """Hand off weekly report to COO-Agent for executive decision."""
        # Write to a shared dispatch-style location
        coo_inbox = (
            PROJECT_ROOT
            / "Agents"
            / "COO-Agent"
            / "inbox"
        )
        coo_inbox.mkdir(parents=True, exist_ok=True)
        report_copy = report.copy()
        report_copy["_handoff_metadata"] = {
            "from": AGENT_NAME,
            "to": "COO-Agent",
            "type": "weekly_product_recommendations",
            "generated_at": self._now_iso,
        }

        handoff_file = (
            coo_inbox / f"weekly-recommendations-{self._today}.json"
        )
        handoff_file.write_text(
            json.dumps(report_copy, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        return {
            "handoff_path": str(handoff_file),
            "report_generated": self._today,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Persistence
    # ──────────────────────────────────────────────────────────────────────────

    def _save_result(self, opportunity: dict) -> None:
        """Save a scored opportunity to the appropriate directory."""
        status = opportunity.get("status", "flagged")
        topic_slug = re.sub(
            r"[^a-z0-9]+", "-", (opportunity.get("topic", "") or "").lower()
        ).strip("-") or "untitled"
        brief_date = opportunity.get("brief_date", self._today)
        filename = f"{brief_date}-{topic_slug[:40]}-{uuid.uuid4().hex[:4].upper()}.json"

        if status == "validated":
            dest = VALIDATED_DIR / filename
        elif status == "flagged":
            dest = REVIEW_BATCH_DIR / filename
        else:
            dest = ARCHIVE_DIR / filename

        dest.write_text(
            json.dumps(opportunity, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # ──────────────────────────────────────────────────────────────────────────
    # Info commands
    # ──────────────────────────────────────────────────────────────────────────

    def list_briefs(self) -> list[dict]:
        """List all product briefs with status."""
        if not RESEARCH_BRIEFS_DIR.exists():
            return []

        processed = self._get_processed_sources()
        briefs: list[dict] = []

        for f in sorted(RESEARCH_BRIEFS_DIR.glob("product-brief-*.md"), reverse=True):
            date = self._extract_date(f.name)
            briefs.append({
                "filename": f.name,
                "date": date or "unknown",
                "processed": f.name in processed,
                "path": str(f),
            })

        return briefs

    def list_validated(self) -> list[dict]:
        """List all validated and flagged opportunities."""
        opportunities: list[dict] = []

        for src_dir, label in [
            (VALIDATED_DIR, "validated"),
            (REVIEW_BATCH_DIR, "flagged for review"),
        ]:
            if not src_dir.exists():
                continue
            for f in sorted(src_dir.glob("*.json"), reverse=True):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    score = data.get("score", {})
                    opportunities.append({
                        "file": f.name,
                        "topic": data.get("topic", ""),
                        "status": label,
                        "score": score.get("total", 0),
                        "demand": score.get("demand", 0),
                        "feasibility": score.get("feasibility", 0),
                        "revenue": score.get("revenue", 0),
                        "date": data.get("scored_at", ""),
                        "product_type": data.get("suggested_product_type", ""),
                    })
                except (json.JSONDecodeError, OSError):
                    pass

        return opportunities

    def get_stats(self) -> dict:
        """Aggregate statistics about validated opportunities."""
        validated = self.list_validated()
        return {
            "total_validated": len([v for v in validated if v["status"] == "validated"]),
            "total_flagged": len([v for v in validated if v["status"] == "flagged for review"]),
            "total_archived": len(list(ARCHIVE_DIR.glob("*.json"))),
            "avg_score": round(
                sum(v["score"] for v in validated if v["score"]) / max(len(validated), 1), 1
            ),
            "by_type": self._count_by_type(validated),
            "generated_at": self._now_iso,
        }

    @staticmethod
    def _count_by_type(validated: list[dict]) -> dict[str, int]:
        by_type: dict[str, int] = {}
        for v in validated:
            t = v.get("product_type") or "unknown"
            by_type[t] = by_type.get(t, 0) + 1
        return dict(sorted(by_type.items()))

    # ──────────────────────────────────────────────────────────────────────────
    # Memory logging
    # ──────────────────────────────────────────────────────────────────────────

    def _log_processing(self, opportunity: dict) -> None:
        """Log a processing entry to the agent's memory file."""
        memory_path = AGENT_DIR / "memory.md"
        status = opportunity.get("status", "?")
        topic = (opportunity.get("topic", "") or "")[:40]
        score_total = opportunity.get("score", {}).get("total", 0)
        entry = (
            f"\n| {self._today} | {topic:<40s} | {score_total:>4.1f} "
            f"| {status:<10s} |"
        )

        try:
            marker = "## Processing Log\n"
            if memory_path.exists():
                text = memory_path.read_text(encoding="utf-8")
                if marker in text:
                    lines = text.split("\n")
                    for i, line in enumerate(lines):
                        if line.startswith("|---") and i < len(lines) - 1:
                            lines.insert(i + 1, entry)
                            memory_path.write_text(
                                "\n".join(lines), encoding="utf-8"
                            )
                            return

            with open(memory_path, "a", encoding="utf-8") as f:
                f.write(
                    f"\n## Processing Log\n\n"
                    f"| Date | Topic | Score | Status |\n"
                    f"|---|-------|-------|--------|\n"
                    f"{entry}\n"
                )
        except OSError:
            pass

    def _log_weekly(self, report: dict) -> None:
        """Log weekly batch summary to memory."""
        memory_path = AGENT_DIR / "memory.md"
        entry = (
            f"\n| {self._today} | Weekly Report | {report.get('total_validated', 0)} "
            f"recommendations | Generated |"
        )

        try:
            marker = "## Weekly Log\n"
            if memory_path.exists():
                text = memory_path.read_text(encoding="utf-8")
                if marker in text:
                    lines = text.split("\n")
                    for i, line in enumerate(lines):
                        if line.startswith("|---") and i < len(lines) - 1:
                            lines.insert(i + 1, entry)
                            memory_path.write_text(
                                "\n".join(lines), encoding="utf-8"
                            )
                            return

            with open(memory_path, "a", encoding="utf-8") as f:
                f.write(
                    f"\n## Weekly Log\n\n"
                    f"| Date | Type | Details | Status |\n"
                    f"|---|------|---------|--------|\n"
                    f"{entry}\n"
                )
        except OSError:
            pass


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description=f"{AGENT_NAME} — Opportunity identification, validation, and scoring",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Workflow 1: Daily pipeline
    w1 = parser.add_argument_group("Workflow 1 — Daily Pipeline")
    w1.add_argument(
        "--daily", action="store_true",
        help="Run daily opportunity pipeline review (fetch briefs → analyse → "
             "cross-ref → score → hand off)",
    )

    # Workflow 2: Validation
    w2 = parser.add_argument_group("Workflow 2 — Opportunity Validation")
    w2.add_argument(
        "--validate", type=str, default="",
        help="Validate a single opportunity brief (path to .md file)",
    )
    w2.add_argument(
        "--queue", action="store_true",
        help="Batch validate all pending product briefs",
    )

    # Workflow 3: Weekly
    w3 = parser.add_argument_group("Workflow 3 — Weekly Report")
    w3.add_argument(
        "--weekly", action="store_true",
        help="Generate weekly recommendation report from past 7 days' validated "
             "opportunities",
    )

    # Info
    info = parser.add_argument_group("Info Commands")
    info.add_argument(
        "--list-briefs", action="store_true",
        help="Show all product briefs with processing status",
    )
    info.add_argument(
        "--list-validated", action="store_true",
        help="Show all validated and flagged opportunities",
    )
    info.add_argument(
        "--stats", action="store_true",
        help="Show aggregate statistics",
    )
    info.add_argument(
        "--json-output", action="store_true",
        help="Output results as JSON (machine-readable)",
    )

    return parser


def main() -> int:
    """Entry point."""
    keys = load_env(AGENT_NAME)
    status_banner(keys, AGENT_NAME)

    parser = build_parser()
    args = parser.parse_args()

    if not keys.get("openai") and not keys.get("nvidia") and not keys.get("anthropic"):
        print("⚠️  No LLM API keys found. Scoring will use heuristic baseline.\n")

    agent = ProductOpportunityAgent(keys)

    # ── Info commands ─────────────────────────────────────────────────────

    if args.list_briefs:
        briefs = agent.list_briefs()
        if args.json_output:
            print(json.dumps(briefs, indent=2))
        else:
            sep = "=" * 60
            print(f"\n{sep}")
            print(f"  Product Briefs ({len(briefs)} total)")
            print(f"{sep}")
            if not briefs:
                print("  (no briefs found)")
            else:
                print(f"  {'Date':<14s} {'Filename':<55s} {'Status':<10s}")
                sep_line = "  " + "─" * 14 + " " + "─" * 55 + " " + "─" * 10
                print(sep_line)
                for b in briefs:
                    status = "✅ Processed" if b["processed"] else "⏳ Pending"
                    print(f"  {b['date']:<14s} {b['filename']:<55s} {status:<10s}")
            print()
        return 0

    if args.list_validated:
        validated = agent.list_validated()
        if args.json_output:
            print(json.dumps(validated, indent=2))
        else:
            sep = "=" * 60
            print(f"\n{sep}")
            print(f"  Validated & Flagged Opportunities ({len(validated)} total)")
            print(f"{sep}")
            if not validated:
                print("  (no validated or flagged opportunities)")
            else:
                print(f"  {'Topic':<40s} {'Score':>6s} {'Status':<18s} {'Type':<18s}")
                sep2 = "  " + "─" * 40 + " " + "─" * 6 + " " + "─" * 18 + " " + "─" * 18
                print(sep2)
                for v in validated:
                    print(
                        f"  {v['topic'][:38]:<40s} "
                        f"{v['score']:>5.1f} "
                        f"{'✅' if v['status']=='validated' else '📋':<3s}"
                        f" {v['status'][:14]:<14s} "
                        f"{v['product_type'][:16]:<16s}"
                    )
            print()
        return 0

    if args.stats:
        stats = agent.get_stats()
        if args.json_output:
            print(json.dumps(stats, indent=2))
        else:
            sep = "=" * 60
            print(f"\n{sep}")
            print("  Opportunity Statistics")
            print(f"{sep}")
            print(f"  Total validated:     {stats['total_validated']}")
            print(f"  Total flagged:       {stats['total_flagged']}")
            print(f"  Total archived:      {stats['total_archived']}")
            print(f"  Average score:       {stats['avg_score']}/10")
            if stats.get("by_type"):
                print(f"\n  By Product Type:")
                for ptype, count in sorted(stats["by_type"].items()):
                    print(f"    {ptype}: {count}")
            print()
        return 0

    # ── Workflow 1: Daily pipeline ───────────────────────────────────────

    if args.daily:
        result = agent.run_daily_pipeline()
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            status = result.get("status", "?")
            if result.get("message"):
                print(f"\nℹ️  {result['message']}\n")
            else:
                print(f"\n{'='*60}")
                print(f"  Daily Pipeline — {status}")
                print(f"{'='*60}")
                print(f"  Date:            {result.get('date', '?')}")
                print(f"  Briefs processed: {result.get('briefs_processed', 0)}")
                print(f"  Validated:       {result.get('validated', 0)}")
                print(f"  Flagged:         {result.get('flagged', 0)}")
                print(f"  Archived:        {result.get('archived', 0)}")
                if result.get("opportunities"):
                    print(f"\n  Opportunities:")
                    for opp in result["opportunities"]:
                        s = opp.get("score", {}).get("total", 0)
                        icon = "✅" if opp.get("status") == "validated" else (
                            "📋" if opp.get("status") == "flagged" else "🗄️"
                        )
                        print(f"    {icon} {opp.get('topic', '?'):<50s} {s:>4.1f}/10")
                if result.get("handoff"):
                    print(f"\n  Handoff: {result['handoff'].get('handoff_path', '?')}")
                print()
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 2: Validate single brief ─────────────────────────────────

    if args.validate:
        result = agent.validate(args.validate)
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            self._print_result(result)
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 2: Queue ─────────────────────────────────────────────────

    if args.queue:
        result = agent.validate_queue()
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n{'='*60}")
            print("  Queue Validation Complete")
            print(f"{'='*60}")
            print(f"  Total pending:  {result.get('total_pending', 0)}")
            print(f"  Validated:      {result.get('validated', 0)}")
            print(f"  Flagged:        {result.get('flagged', 0)}")
            print(f"  Archived:       {result.get('archived', 0)}")
            if result.get("results"):
                for r in result["results"]:
                    opp = r.get("opportunity", {})
                    s = opp.get("score", {}).get("total", 0)
                    icon = "✅" if opp.get("status") == "validated" else (
                        "📋" if opp.get("status") == "flagged" else "🗄️"
                    )
                    print(f"  {icon} {opp.get('topic', '?'):<50s} {s:>4.1f}/10 — {opp.get('status', '?')}")
            print()
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 3: Weekly report ────────────────────────────────────────

    if args.weekly:
        result = agent.run_weekly_report()
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            if result.get("message"):
                print(f"\nℹ️  {result['message']}\n")
            else:
                print(f"\n{'='*60}")
                print("  Weekly Recommendation Report")
                print(f"{'='*60}")
                print(f"  Period ending:     {result.get('report_period', '?')}")
                print(f"  Total scored:      {result.get('total_opportunities_scored', 0)}")
                print(f"  Top 5 generated:   {len(result.get('top_5', []))}")
                print(f"  Report path:       {result.get('report_path', '?')}")
                if result.get("top_5"):
                    print(f"\n  Top 5 Opportunities:")
                    for i, item in enumerate(result["top_5"], 1):
                        print(f"    {i}. {item.get('topic', '?'):<50s} {item.get('score', 0):>4.1f}/10")
                if result.get("handoff"):
                    print(f"\n  COO-Agent Handoff: {result['handoff'].get('handoff_path', '?')}")
                print()
        return 0 if result.get("status") == "success" else 1

    # ── No action ─────────────────────────────────────────────────────────

    parser.print_help()
    return 0


# Need _print_result as a static method or standalone function
def _print_result(result: dict) -> None:
    """Pretty-print a validation result."""
    status = result.get("status", "?")
    workflow = result.get("workflow", "?")
    outcome = result.get("outcome", "?")

    if status == "success":
        icon = "✅" if outcome == "validated" else "📋" if outcome == "flagged" else "🗄️"
    else:
        icon = "❌"

    print(f"\n{icon}  [{workflow.upper()}] {status.upper()} — {outcome.replace('_', ' ').title()}")

    opp = result.get("opportunity", {})
    if opp:
        print(f"  Topic:   {opp.get('topic', '?')}")
        score = opp.get("score", {})
        if score:
            print(f"  Score:   {score.get('total', 0):.1f}/10 "
                  f"(demand={score.get('demand', 0):.1f}, "
                  f"feasibility={score.get('feasibility', 0):.1f}, "
                  f"revenue={score.get('revenue', 0):.1f})")
        print(f"  Type:    {opp.get('suggested_product_type', '?')}")
        if opp.get("duplication_warning"):
            dw = opp["duplication_warning"]
            print(f"  ⚠️  Duplication: {dw.get('product_id')} — {dw.get('title', '')}")
        if result.get("handoff"):
            print(f"  Handoff: {result['handoff'].get('handoff_path', '?')}")

    if status == "error" and result.get("error"):
        print(f"  Error: {result['error']}")
    print()


if __name__ == "__main__":
    sys.exit(main())
