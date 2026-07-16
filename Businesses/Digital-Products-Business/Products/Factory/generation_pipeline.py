"""Product Generation Pipeline — Autonomous multi-stage product generator.

Chains: Product Factory → Design Pipeline → Quality Gate → Marketing Campaign
→ Dispatch to produce fully-designed, quality-checked, marketed, and dispatched
products from a product queue or on-demand trigger.

Usage:
    from generation_pipeline import ProductGenerationPipeline

    pipeline = ProductGenerationPipeline()

    # Generate one product end-to-end
    result = pipeline.run(
        product_type="workbook",
        topic="Anxiety Management",
        title="The CBT Anxiety Relief Workbook",
    )

    # Run the daily generation queue
    results = pipeline.run_daily_queue()

    # Generate all pending product ideas
    results = pipeline.run_pending_queue()
"""

from __future__ import annotations

import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
FACTORY_DIR = BUSINESS_DIR / "Products" / "Factory"
DESIGN_DIR = BUSINESS_DIR / "Design"
QUEUE_DIR = BUSINESS_DIR / "Queue"
OUTPUT_DIR = FACTORY_DIR / "output"
PIPELINE_OUTPUT_DIR = OUTPUT_DIR / "pipeline"

for d in [PIPELINE_OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:8]


PRODUCT_TYPES = [
    "workbook", "planner", "checklist", "journal", "prompt_pack",
    "printable", "canva_template", "notion_template", "business_template",
    "tracker", "cheat_sheet", "mini_guide", "digital_toolkit",
    "swipe_file", "lead_magnet", "course_outline",
]

DEFAULT_TOPICS = {
    "workbook": "CBT for Anxiety Management",
    "planner": "Daily Wellness Planning",
    "checklist": "Daily Calm Routine",
    "journal": "Guided Anxiety Journaling",
    "prompt_pack": "Self-Reflection Prompts",
    "printable": "Wellness Tracking Printables",
    "canva_template": "Wellness Report Design",
    "notion_template": "Productivity Dashboard",
    "business_template": "Solo Creator Business Plan",
    "tracker": "Nervous System Regulation",
    "cheat_sheet": "Anxiety Management Techniques",
    "mini_guide": "5-Minute Anxiety Reset",
    "digital_toolkit": "Calm Mind Complete Toolkit",
    "swipe_file": "Wellness Content Copy",
    "lead_magnet": "Anxiety Relief Quick Start",
    "course_outline": "Stress to Calm Transformation",
}


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT GENERATION PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════


class ProductGenerationPipeline:
    """Multi-stage product generation pipeline.

    Stages:
      1. PRODUCT_FACTORY — Generate product JSON via ProductFactory
      2. DESIGN — Generate cover design brief via DesignPipeline
      3. QUALITY — Verify product passes quality gate
      4. MARKETING — Generate full multi-platform campaign via CampaignEngine
      5. DISPATCH — Send completed product + campaign to downstream departments
    """

    STAGES = ["PRODUCT_FACTORY", "DESIGN", "QUALITY", "MARKETING", "DISPATCH"]

    def __init__(self):
        self.results: list[dict] = []

    def run(
        self,
        product_type: str,
        topic: str = "",
        title: str = "",
        manufacture: bool = False,
    ) -> dict:
        """Run the full pipeline for one product.

        Args:
            product_type: Type of product (workbook, journal, etc.)
            topic: Topic/subject matter.
            title: Product title (auto-generated if empty).
            manufacture: If True, dispatch to downstream departments.

        Returns:
            Pipeline result with stage-by-stage outcomes.
        """
        run_id = f"PIPE-{_today_str()}-{_short_id().upper()}"
        log = {
            "pipeline_run_id": run_id,
            "started_at": _now_iso(),
            "product_type": product_type,
            "topic": topic or DEFAULT_TOPICS.get(product_type, "Wellness"),
            "title": title,
            "stages": [],
            "status": "running",
            "product": None,
            "design_brief": None,
        }

        # ── Stage 1: Product Factory ──────────────────────────────────────
        try:
            stage1 = self._run_stage_product_factory(product_type, topic, title)
            log["stages"].append(stage1)
            log["product"] = stage1.get("product")
            if stage1["status"] == "failed":
                log["status"] = "failed_at_product_factory"
                log["error"] = stage1.get("error", "Unknown factory error")
                self._save_log(log)
                self.results.append(log)
                return log
        except Exception as exc:
            log["status"] = "failed_at_product_factory"
            log["error"] = str(exc)
            self._save_log(log)
            self.results.append(log)
            return log

        product = stage1["product"]
        product_title = product.get("title", title or "Untitled")
        log["title"] = product_title

        # ── Stage 2: Design Pipeline ──────────────────────────────────────
        try:
            stage2 = self._run_stage_design(product, product_title, product_type)
            log["stages"].append(stage2)
            log["design_brief"] = stage2.get("brief")
            if stage2["status"] == "failed":
                log["status"] = "completed_no_design"
                log["warning"] = stage2.get("error", "Design brief generation failed")
        except Exception as exc:
            log["stages"].append({
                "stage": "DESIGN",
                "status": "failed",
                "error": str(exc),
            })
            log["status"] = "completed_no_design"
            log["warning"] = str(exc)

        # ── Stage 3: Quality Verification ─────────────────────────────────
        try:
            # Quality gate already ran inside ProductFactory
            qg = product.get("quality_gate", {})
            stage3 = {
                "stage": "QUALITY",
                "status": "passed" if qg.get("status") == "pass" else "failed",
                "score": qg.get("score", 0),
                "checks_passed": qg.get("passed", 0),
                "checks_total": qg.get("total", 0),
                "failures": qg.get("failures", []),
            }
            log["stages"].append(stage3)
        except Exception as exc:
            log["stages"].append({
                "stage": "QUALITY",
                "status": "failed",
                "error": str(exc),
            })

        # ── Stage 4: Marketing Campaign ──────────────────────────────────────
        if manufacture:
            try:
                stage4 = self._run_stage_marketing(product)
                log["stages"].append(stage4)
                log["campaign"] = stage4.get("campaign")
            except Exception as exc:
                log["stages"].append({
                    "stage": "MARKETING",
                    "status": "failed",
                    "error": str(exc),
                })
        else:
            log["stages"].append({
                "stage": "MARKETING",
                "status": "skipped",
                "reason": "manufacture=False",
            })

        # ── Stage 5: Dispatch ────────────────────────────────────────────────
        if manufacture:
            try:
                campaign = log.get("campaign")
                stage5 = self._run_stage_dispatch(
                    product,
                    log.get("design_brief"),
                    campaign_data=campaign,
                )
                log["stages"].append(stage5)
            except Exception as exc:
                log["stages"].append({
                    "stage": "DISPATCH",
                    "status": "failed",
                    "error": str(exc),
                })
        else:
            log["stages"].append({
                "stage": "DISPATCH",
                "status": "skipped",
                "reason": "manufacture=False",
            })

        # Determine final status
        all_ok = all(
            s["status"] in ("completed", "passed", "skipped")
            for s in log["stages"]
        )
        log["status"] = "completed" if all_ok else "partial_failure"
        log["completed_at"] = _now_iso()

        self._save_log(log)
        self.results.append(log)
        return log

    def run_pending_queue(self) -> list[dict]:
        """Generate products for all 16 product types."""
        results = []
        for pt in PRODUCT_TYPES:
            topic = DEFAULT_TOPICS.get(pt, f"{pt.replace('_', ' ').title()} Design")
            result = self.run(product_type=pt, topic=topic)
            results.append(result)
            # Print progress
            status = result["status"]
            title = result.get("title", topic)[:50]
            print(f"  [{status.upper()}] {pt:<18} -> {title}")
        return results

    def run_daily_queue(self) -> list[dict]:
        """Process the daily product queue.

        Checks Queue/ for any day-queue product directives and
        generates products for them.
        """
        pending = []
        if QUEUE_DIR.exists():
            for f in sorted(QUEUE_DIR.glob("**/*product*")):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    if isinstance(data, list):
                        pending.extend(data)
                    else:
                        pending.append(data)
                except Exception:
                    continue

        if not pending:
            return [{"message": "No product directives found in Queue"}]

        results = []
        for item in pending:
            pt = item.get("product_type", item.get("type", "workbook"))
            topic = item.get("topic", item.get("description", ""))
            title = item.get("title", "")
            manufacture = item.get("manufacture", True)
            result = self.run(
                product_type=pt,
                topic=topic,
                title=title,
                manufacture=manufacture,
            )
            status = result.get("status", "?")
            t = result.get("title", f"{pt}:{topic}")[:50]
            print(f"\r  [{status.upper()}] {pt:<18} -> {t}")
            results.append(result)
        print()
        return results

    # ── Stage Implementations ──────────────────────────────────────────────

    def _run_stage_product_factory(self, product_type: str, topic: str, title: str) -> dict:
        """Stage 1: Generate product using ProductFactory."""
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "product_factory",
                str(FACTORY_DIR / "product_factory.py"),
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            factory = mod.ProductFactory()
        except Exception as exc:
            return {
                "stage": "PRODUCT_FACTORY",
                "status": "failed",
                "error": f"ProductFactory import failed: {exc}",
            }

        try:
            product = factory.generate(
                product_type=product_type,
                topic=topic or DEFAULT_TOPICS.get(product_type, ""),
                title=title,
            )
            return {
                "stage": "PRODUCT_FACTORY",
                "status": "completed",
                "product_id": product.get("product_id", ""),
                "product_type": product_type,
                "product": product,
            }
        except Exception as exc:
            return {
                "stage": "PRODUCT_FACTORY",
                "status": "failed",
                "error": str(exc),
            }

    def _run_stage_design(self, product: dict, title: str, product_type: str) -> dict:
        """Stage 2: Generate design brief using DesignPipeline."""
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "design_pipeline",
                str(DESIGN_DIR / "design_pipeline.py"),
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            pipeline = mod.DesignPipeline()
        except Exception as exc:
            return {
                "stage": "DESIGN",
                "status": "failed",
                "error": f"DesignPipeline import failed: {exc}",
            }

        try:
            brief = pipeline.generate_cover_brief(
                title=title,
                subtitle=product.get("description", "")[:80],
                product_type=product_type,
            )
            return {
                "stage": "DESIGN",
                "status": "completed",
                "brief_id": brief.get("brief_id", ""),
                "brief": brief,
            }
        except Exception as exc:
            return {
                "stage": "DESIGN",
                "status": "failed",
                "error": str(exc),
                "brief": None,
            }

    def _run_stage_marketing(self, product: dict) -> dict:
        """Stage 4: Generate complete marketing campaign via CampaignEngine."""
        try:
            import importlib.util
            campaign_path = BUSINESS_DIR / "Marketing" / "Campaign-Engine" / "campaign_generator.py"
            spec = importlib.util.spec_from_file_location(
                "campaign_generator",
                str(campaign_path),
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            engine = mod.MarketingCampaignEngine()
        except Exception as exc:
            return {
                "stage": "MARKETING",
                "status": "failed",
                "error": f"MarketingCampaignEngine import failed: {exc}",
            }

        try:
            campaign = engine.run(product)
            post_count = campaign.get("summary", {}).get("total_posts", 0)
            platform_count = len(campaign.get("posts", {}))
            return {
                "stage": "MARKETING",
                "status": "completed",
                "campaign_id": campaign.get("campaign_id", ""),
                "total_posts": post_count,
                "platforms": platform_count,
                "campaign": campaign,
            }
        except Exception as exc:
            return {
                "stage": "MARKETING",
                "status": "failed",
                "error": str(exc),
                "traceback": traceback.format_exc(),
            }

    def _run_stage_dispatch(
        self,
        product: dict,
        design_brief: Optional[dict],
        campaign_data: Optional[dict] = None,
    ) -> dict:
        """Stage 5: Dispatch product + design + campaign to downstream departments."""
        dispatched = []

        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location(
                "dispatch_engine",
                str(BUSINESS_DIR / "Decision-Executive" / "dispatch_engine.py"),
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            engine = mod.DispatchEngine()
        except Exception as exc:
            return {
                "stage": "DISPATCH",
                "status": "failed",
                "error": f"DispatchEngine import failed: {exc}",
            }

        product_id = product.get("product_id", "unknown")
        product_title = product.get("title", "Unknown")
        product_type = product.get("type", "unknown")

        # Write campaign to Queue/ if campaign data exists
        if campaign_data:
            try:
                import importlib.util
                writer_spec = importlib.util.spec_from_file_location(
                    "campaign_writer",
                    str(BUSINESS_DIR / "Marketing" / "Campaign-Engine" / "campaign_writer.py"),
                )
                writer_mod = importlib.util.module_from_spec(writer_spec)
                writer_spec.loader.exec_module(writer_mod)
                writer = writer_mod.CampaignWriter()
                write_result = writer.write(campaign_data)
            except Exception as exc:
                write_result = {"error": str(exc), "success": False}

        # Build the product_create decision
        decision = {
            "decision_id": f"PIPE-{product_id}",
            "decision_type": "product_create",
            "product_name": product_title,
            "topic": product_title,
            "decision": f"Pipeline generated {product_type} product '{product_title}' (ID: {product_id}). "
                       f"Quality score: {product.get('quality_gate', {}).get('score', 'N/A')}/10. "
                       f"Dispatch to all departments for review and publishing.",
            "decision_maker": "ProductGenerationPipeline",
            "reasoning": (
                f"Product '{product_title}' ({product_type}) completed full pipeline. "
                "Routing to department chain for review, listing, and publishing."
            ),
            "evidence_sources": [
                str(OUTPUT_DIR / f"{product_id}.json"),
            ],
        }

        if design_brief:
            decision["evidence_sources"].append(
                str(DESIGN_DIR / "output" / "briefs" / f"{design_brief['brief_id']}.json")
            )

        try:
            result = engine.dispatch(decision)
            dispatched.append({
                "department": "full_chain",
                "dispatch_id": result.get("dispatch_id", ""),
                "status": result.get("status", "unknown"),
            })
        except Exception as exc:
            return {
                "stage": "DISPATCH",
                "status": "failed",
                "error": str(exc),
                "dispatched": dispatched,
            }

        response = {
            "stage": "DISPATCH",
            "status": "completed",
            "dispatch_id": result.get("dispatch_id", ""),
            "chain": result.get("chain", []),
            "dispatched": dispatched,
        }

        if campaign_data:
            response["campaign_id"] = campaign_data.get("campaign_id", "")
            campaign_summary = campaign_data.get("summary", {})
            response["total_posts"] = campaign_summary.get("total_posts", 0)
            if write_result and write_result.get("success"):
                response["queue_dir"] = write_result.get("queue_dir", "")
                response["queue_name"] = write_result.get("queue_name", "")
            elif write_result:
                response["queue_write_error"] = write_result.get("error", "unknown")

        return response

    # ── Persistence ────────────────────────────────────────────────────────

    def _save_log(self, log: dict):
        path = PIPELINE_OUTPUT_DIR / f"{log['pipeline_run_id']}.json"
        path.write_text(
            json.dumps(log, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

    def list_runs(self, limit: int = 10) -> list[dict]:
        """List recent pipeline runs."""
        runs = []
        for f in sorted(PIPELINE_OUTPUT_DIR.glob("*.json"), reverse=True)[:limit]:
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                runs.append({
                    "run_id": data.get("pipeline_run_id", ""),
                    "status": data.get("status", ""),
                    "title": data.get("title", "")[:50],
                    "product_type": data.get("product_type", ""),
                    "stages": len(data.get("stages", [])),
                    "started_at": data.get("started_at", ""),
                })
            except Exception:
                continue
        return runs


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Product Generation Pipeline — Autonomous multi-stage product generator"
    )
    parser.add_argument("--mode", choices=["run", "daily", "pending", "list", "stats"],
                        default="run", help="Operation mode")
    parser.add_argument("--product-type", type=str, default="",
                        choices=PRODUCT_TYPES,
                        help="Product type to generate")
    parser.add_argument("--topic", type=str, default="",
                        help="Topic/subject matter")
    parser.add_argument("--title", type=str, default="",
                        help="Product title")
    parser.add_argument("--manufacture", action="store_true",
                        help="Dispatch to departments after generation")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    pipeline = ProductGenerationPipeline()

    if args.mode == "list":
        runs = pipeline.list_runs()
        if args.json:
            print(json.dumps(runs, indent=2))
        else:
            print(f"\nPipeline Runs ({len(runs)}):")
            for r in runs:
                print(f"  [{r['status'].upper()}] {r['product_type']:<18} {r['title'][:45]:<45} {r['run_id']}")
            if not runs:
                print("  (no runs yet)")

    elif args.mode == "stats":
        runs = pipeline.list_runs(limit=100)
        statuses = {}
        types = {}
        for r in runs:
            statuses[r["status"]] = statuses.get(r["status"], 0) + 1
            types[r["product_type"]] = types.get(r["product_type"], 0) + 1
        if args.json:
            print(json.dumps({"total_runs": len(runs), "by_status": statuses, "by_type": types}, indent=2))
        else:
            print(f"\n[STATS] Pipeline Statistics")
            print(f"  Total runs: {len(runs)}")
            print(f"  By status: {statuses}")
            print(f"  By type: {types}")

    elif args.mode == "daily":
        results = pipeline.run_daily_queue()
        if args.json:
            print(json.dumps([{
                "status": r.get("status"),
                "title": r.get("title", "")[:40],
                "product_type": r.get("product_type"),
            } for r in results], indent=2))
        else:
            print(f"\nProcessed {len(results)} product(s) from daily queue:")
            for r in results:
                print(f"  [{r.get('status', '?').upper()}] {r.get('title', '?')[:50]}")

    elif args.mode == "pending":
        if args.json:
            print(json.dumps([{
                "status": r.get("status"),
                "title": r.get("title", "")[:40],
                "product_type": r.get("product_type"),
            } for r in pipeline.run_pending_queue()], indent=2))
        else:
            print(f"\nGenerating all 16 product types...")
            results = pipeline.run_pending_queue()
            summary = {"completed": 0, "failed": 0, "partial_failure": 0}
            for r in results:
                s = r.get("status", "unknown")
                if s in summary:
                    summary[s] += 1
            print(f"  Completed: {summary['completed']}  Failed: {summary['failed']}  "
                  f"Partial: {summary['partial_failure']}")
            print(f"  Total: {len(results)}")

    else:  # run
        if not args.product_type:
            parser.error("--product-type is required for run mode")
        result = pipeline.run(
            product_type=args.product_type,
            topic=args.topic,
            title=args.title,
            manufacture=args.manufacture,
        )
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            status = result["status"]
            ptype = result["product_type"]
            title = result.get("title", args.topic or ptype)
            print(f"\n[{status.upper()}] Pipeline: {title}")
            print(f"  Run ID: {result['pipeline_run_id']}")
            print(f"  Type: {ptype}")
            print(f"  Stages: {len(result['stages'])}")
            for s in result["stages"]:
                s_status = s["status"]
                s_name = s["stage"]
                detail = ""
                if "score" in s:
                    detail = f" (score: {s['score']}/10)"
                elif "brief_id" in s:
                    detail = f" (brief: {s['brief_id']})"
                elif "campaign_id" in s:
                    detail = f" (campaign: {s['campaign_id']}, {s.get('total_posts', 0)} posts)"
                elif "dispatch_id" in s:
                    detail = f" (dispatch: {s.get('dispatch_id', '')}"
                    if s.get("queue_name"):
                        detail += f", queue: {s['queue_name']}"
                    detail += ")"
                print(f"    [{s_status.upper()}] {s_name}{detail}")
            print(f"  Overall: {status}")
