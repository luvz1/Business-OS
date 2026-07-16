#!/usr/bin/env python3
"""Product-Builder-Agent — Product content generation and management.

Wraps ProductFactory with opportunity brief parsing, cross-department
dispatch (via DispatchEngine), and the three standard workflows defined
in workflows.md:

  Workflow 1 — Product creation from opportunity brief
  Workflow 2 — Asset revision cycle
  Workflow 3 — Version and archive management

Usage:
    # Workflow 1: Create from opportunity brief
    python agent.py --brief path/to/brief.md

    # Workflow 1: Direct product creation
    python agent.py --create --product-type workbook --title "My Product" --topic "Calm"

    # Workflow 1: Create and dispatch to downstream departments
    python agent.py --brief path/to/brief.md --dispatch
    python agent.py --create --product-type journal --title "My Journal" --dispatch

    # Workflow 1: Batch process all pending briefs
    python agent.py --queue

    # Workflow 2: Revise existing product
    python agent.py --revision --product-id PROD-xxx --changes "Update description"

    # Workflow 3: Version and archive management
    python agent.py --archive

    # Info commands
    python agent.py --list-types
    python agent.py --stats
    python agent.py --list-products
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Fix Windows console encoding ─────────────────────────────────────────────
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Paths ────────────────────────────────────────────────────────────────────

AGENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = AGENT_DIR.parent.parent  # Business-OS root

# Ensure the project root is on sys.path so we can import Shared, Products, etc.
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ── Environment ──────────────────────────────────────────────────────────────

try:
    from Agents.Shared.env import load_env, status_banner
except ImportError:
    # Fallback: manual env loading
    def load_env(agent_name: str = "") -> dict[str, str]:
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


# ── Business Domain Imports ──────────────────────────────────────────────────

try:
    from Businesses.Digital_Products_Business.Products.Factory.product_factory import ProductFactory, PRODUCT_TYPES  # type: ignore
except ImportError:
    # Try alternate path with hyphens (flake8-friendly)
    import importlib.util
    _spec = importlib.util.spec_from_file_location(
        "product_factory",
        str(PROJECT_ROOT / "Businesses" / "Digital-Products-Business"
            / "Products" / "Factory" / "product_factory.py"),
    )
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    ProductFactory = _mod.ProductFactory
    PRODUCT_TYPES = _mod.PRODUCT_TYPES

try:
    from Businesses.Digital_Products_Business.Decision_Executive.dispatch_engine import DispatchEngine  # type: ignore
except ImportError:
    _spec2 = importlib.util.spec_from_file_location(
        "dispatch_engine",
        str(PROJECT_ROOT / "Businesses" / "Digital-Products-Business"
            / "Decision-Executive" / "dispatch_engine.py"),
    )
    _mod2 = importlib.util.module_from_spec(_spec2)
    _spec2.loader.exec_module(_mod2)
    DispatchEngine = _mod2.DispatchEngine

try:
    from Businesses.Digital_Products_Business.Creative.provider import call_llm_for_task  # type: ignore
except ImportError:
    _spec3 = importlib.util.spec_from_file_location(
        "provider",
        str(PROJECT_ROOT / "Businesses" / "Digital-Products-Business"
            / "Creative" / "provider.py"),
    )
    _mod3 = importlib.util.module_from_spec(_spec3)
    _spec3.loader.exec_module(_mod3)
    call_llm_for_task = _mod3.call_llm_for_task


# ── Constants ────────────────────────────────────────────────────────────────

AGENT_NAME = "Product-Builder-Agent"

RESEARCH_BRIEFS_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Research"
    / "Intelligence"
    / "routed"
)

DISPATCHES_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Decision-Executive"
    / "dispatches"
)

PRODUCT_OUTPUT_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Products"
    / "Factory"
    / "output"
)

VERSION_HISTORY_DIR = AGENT_DIR / "version-history"
ARCHIVE_DIR = AGENT_DIR / "archive"

for d in [VERSION_HISTORY_DIR, ARCHIVE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# Retention policies (Workflow 3)
ARCHIVE_AFTER_DAYS = 30
PRUNE_AFTER_DAYS = 60


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT BUILDER AGENT
# ═══════════════════════════════════════════════════════════════════════════════


class ProductBuilderAgent:
    """Autonomous agent for product content generation and management.

    Wraps ProductFactory for template-based generation and adds:
      - Opportunity brief parsing (Workflow 1)
      - Cross-department dispatch via DispatchEngine
      - Asset revision cycle (Workflow 2)
      - Version and archive management (Workflow 3)
      - LLM-enhanced content generation via provider bridge
    """

    def __init__(self, env: dict[str, str]):
        self.env = env
        self.factory = ProductFactory()
        self.dispatch_engine = DispatchEngine()
        self._today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self._now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 1: Product creation from opportunity brief
    # ──────────────────────────────────────────────────────────────────────────

    def from_brief(self, brief_path: str, dispatch: bool = False) -> dict:
        """Workflow 1 — Parse an opportunity brief and generate a product.

        Steps:
          1. Read and parse the brief markdown
          2. Extract product requirements, topic, and audience
          3. Determine the best product type from the brief content
          4. Generate product via ProductFactory
          5. Optionally dispatch to downstream departments
          6. Log completion to agent memory
        """
        brief_file = Path(brief_path)
        if not brief_file.exists():
            return {
                "status": "error",
                "error": f"Brief file not found: {brief_path}",
            }

        # ── Step 1-2: Parse brief ────────────────────────────────────────
        brief_text = brief_file.read_text(encoding="utf-8")
        parsed = self._parse_brief(brief_text)

        if not parsed.get("topic"):
            return {
                "status": "error",
                "error": f"Could not extract a topic from brief: {brief_path}",
                "parsed": parsed,
            }

        # ── Step 3: Determine product type ────────────────────────────────
        product_type = parsed.get("product_type") or self._infer_product_type(
            parsed["topic"], parsed.get("description", "")
        )

        # ── Step 4: Generate product ──────────────────────────────────────
        print(f"  Generating '{product_type}' product for topic: {parsed['topic']}")

        product = self.factory.generate(
            product_type=product_type,
            title=parsed.get("title", ""),
            topic=parsed["topic"],
            description=parsed.get("description", ""),
            price=parsed.get("price", 0.0),
            tags=parsed.get("tags"),
        )

        if not product or not product.get("product_id"):
            return {
                "status": "error",
                "error": f"ProductFactory failed for brief: {brief_path}",
                "parsed": parsed,
            }

        product["source_brief"] = brief_file.name
        product["source_brief_path"] = str(brief_file.resolve())

        # ── Step 5: Dispatch to downstream departments ────────────────────
        if dispatch:
            dispatch_result = self._dispatch_product(product)
            product["dispatch"] = dispatch_result

        # ── Step 6: Log to memory ────────────────────────────────────────
        self._log_creation(product)

        # ── Step 7: Return result ────────────────────────────────────────
        return {
            "status": "success",
            "workflow": "from_brief",
            "product": product,
            "product_id": product["product_id"],
            "brief": brief_file.name,
            "dispatched": dispatch,
        }

    def _parse_brief(self, brief_text: str) -> dict[str, Any]:
        """Extract structured fields from a Product Brief markdown document.

        Uses regex parsing for known sections and LLM fallback for fuzzy fields.
        """
        result: dict[str, Any] = {
            "topic": "",
            "title": "",
            "description": "",
            "product_type": "",
            "price": 0.0,
            "tags": [],
            "recommendations": [],
            "raw_sections": {},
        }

        # ── Extract topic from the H1 heading ────────────────────────────
        h1_match = re.search(r"^#\s+(.+)$", brief_text, re.MULTILINE)
        if h1_match:
            heading = h1_match.group(1).strip()
            # Remove suffix like " — Customer Insights & Gaps"
            topic = re.sub(r"\s*[—\-–]\s*.*$", "", heading).strip()
            topic = re.sub(r"^🔍\s*", "", topic).strip()
            # If the heading is generic ("Product Brief"), try deeper
            if topic.lower() in ("product brief", "brief", ""):
                topic = ""
            else:
                result["topic"] = topic

        # ── Extract sections by heading ──────────────────────────────────
        sections: dict[str, str] = {}
        current_heading = "preamble"
        current_lines: list[str] = []

        for line in brief_text.split("\n"):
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

        result["raw_sections"] = sections

        # ── Extract from Product Recommendations section ─────────────────
        recs_section = (
            sections.get("Product Recommendations")
            or sections.get("Recommendations")
            or ""
        )
        if recs_section:
            recs = re.findall(r"^\d+\.\s+(.+)$", recs_section, re.MULTILINE)
            result["recommendations"] = [r.strip() for r in recs]

            # Try to infer product type from recommendations
            recs_lower = recs_section.lower()
            type_map: dict[str, str] = {
                "lead magnet": "lead_magnet",
                "free pdf": "lead_magnet",
                "checklist": "checklist",
                "workbook": "workbook",
                "journal": "journal",
                "planner": "planner",
                "course": "course_outline",
                "toolkit": "digital_toolkit",
                "template": "canva_template",
                "notion template": "notion_template",
                "business template": "business_template",
                "cheat sheet": "cheat_sheet",
                "prompt": "prompt_pack",
                "guide": "mini_guide",
                "printable": "printable",
                "tracker": "tracker",
                "swipe": "swipe_file",
            }
            for keyword, ptype in type_map.items():
                if keyword in recs_lower:
                    result["product_type"] = ptype
                    break

        # ── Extract from Current Product State table ─────────────────────
        state_section = sections.get("Current Product State") or ""
        if state_section:
            # Extract product name from table
            prod_match = re.search(r"\|\s*Product\s*\|\s*(.+?)\s*\|", state_section, re.IGNORECASE)
            if prod_match:
                cand = prod_match.group(1).strip()
                if cand and cand.lower() not in ("", "value", "-"):
                    if not result["topic"]:
                        result["topic"] = cand

        # ── Use LLM to enhance parsing if topic is still missing ─────────
        if not result["topic"]:
            llm_result = self._llm_parse_brief(brief_text)
            if llm_result:
                result.update({k: v for k, v in llm_result.items() if v})
                if llm_result.get("topic"):
                    result["topic"] = llm_result["topic"]

        return result

    def _llm_parse_brief(self, brief_text: str) -> Optional[dict[str, Any]]:
        """Use LLM to extract structured fields from a brief when regex parsing
        is insufficient."""
        prompt = f"""Extract the following fields from this product brief markdown.
Return a JSON object with these keys:
- topic (str): The main product topic/subject
- title (str, optional): A suggested product title
- description (str, optional): Short product description (1-2 sentences)
- product_type (str, optional): Best-matching type from: workbook, planner, checklist, journal, prompt_pack, printable, canva_template, notion_template, business_template, tracker, cheat_sheet, mini_guide, digital_toolkit, swipe_file, lead_magnet, course_outline
- price (float, optional): Suggested price in USD
- tags (list[str], optional): 3-7 relevant tags

If a field cannot be determined, omit it from the JSON.

BRIEF:
{brief_text[:3000]}
"""
        try:
            raw = call_llm_for_task(prompt, task="research")
            if raw:
                # Extract JSON from response
                json_match = re.search(r"\{.*\}", raw, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group(0))
        except Exception:
            pass
        return None

    def _infer_product_type(self, topic: str, description: str = "") -> str:
        """Use LLM to infer the best product type for a topic when not specified
        in the brief. Falls back to 'workbook' if LLM is unavailable."""
        text = f"{topic} {description}"[:500]
        prompt = f"""Based on the topic below, recommend the single best digital product type.
Pick exactly one from: workbook, planner, checklist, journal, prompt_pack, printable, canva_template, notion_template, business_template, tracker, cheat_sheet, mini_guide, digital_toolkit, swipe_file, lead_magnet, course_outline

Reply with ONLY the type name, no explanation.

Topic: {text}"""
        try:
            raw = call_llm_for_task(prompt, task="hooks")
            if raw:
                raw = raw.strip().lower()
                valid_types = [
                    "workbook", "planner", "checklist", "journal", "prompt_pack",
                    "printable", "canva_template", "notion_template", "business_template",
                    "tracker", "cheat_sheet", "mini_guide", "digital_toolkit",
                    "swipe_file", "lead_magnet", "course_outline",
                ]
                for vt in valid_types:
                    if vt in raw:
                        return vt
        except Exception:
            pass
        return "workbook"

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 1: Direct creation (--create)
    # ──────────────────────────────────────────────────────────────────────────

    def create_product(
        self,
        product_type: str,
        title: str = "",
        topic: str = "",
        description: str = "",
        price: float = 0.0,
        tags: Optional[list[str]] = None,
        dispatch: bool = False,
    ) -> dict:
        """Direct product creation with explicit parameters."""
        if not topic:
            topic = title if title else "General"

        product = self.factory.generate(
            product_type=product_type,
            title=title,
            topic=topic,
            description=description,
            price=price,
            tags=tags,
        )

        if not product or not product.get("product_id"):
            return {
                "status": "error",
                "error": f"ProductFactory failed for type={product_type}, topic={topic}",
            }

        if dispatch:
            dispatch_result = self._dispatch_product(product)
            product["dispatch"] = dispatch_result

        self._log_creation(product)

        return {
            "status": "success",
            "workflow": "create",
            "product": product,
            "product_id": product["product_id"],
            "dispatched": dispatch,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 1: Queue processing (--queue)
    # ──────────────────────────────────────────────────────────────────────────

    def process_queue(self, dispatch: bool = False) -> list[dict]:
        """Scan the routed briefs directory and process every brief that has
        not yet been fulfilled (no corresponding product exists)."""
        results: list[dict] = []

        if not RESEARCH_BRIEFS_DIR.exists():
            return [{"status": "error", "error": f"Briefs dir not found: {RESEARCH_BRIEFS_DIR}"}]

        # Gather all brief markdowns, sorted by date (newest first)
        briefs = sorted(
            RESEARCH_BRIEFS_DIR.glob("product-brief-*.md"),
            reverse=True,
        )

        if not briefs:
            return [{"status": "info", "message": "No briefs found in queue."}]

        # Check which briefs already have products
        existing_ids = self._get_existing_product_ids()

        processed = 0
        skipped = 0
        for brief_path in briefs:
            # Skip if we already have a product for this brief date
            brief_stem = brief_path.stem  # e.g. product-brief-2026-07-12
            if brief_stem in existing_ids:
                skipped += 1
                continue

            print(f"\n  [{processed+1}] Processing: {brief_path.name}")
            result = self.from_brief(str(brief_path), dispatch=dispatch)
            results.append(result)

            if result.get("status") == "success":
                processed += 1
            else:
                print(f"  ⚠️  Failed: {result.get('error', 'unknown error')}")

        # Summary
        summary = {
            "status": "success",
            "workflow": "queue",
            "total_briefs": len(briefs),
            "processed": processed,
            "skipped": skipped,
            "results": results,
        }
        return summary

    def _get_existing_product_ids(self) -> set[str]:
        """Return set of brief stems that already have a product."""
        existing: set[str] = set()
        if PRODUCT_OUTPUT_DIR.exists():
            for f in PRODUCT_OUTPUT_DIR.glob("*.json"):
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    source = data.get("source_brief", "")
                    if source:
                        existing.add(Path(source).stem)
                except (json.JSONDecodeError, OSError):
                    pass
        return existing

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 2: Asset revision cycle
    # ──────────────────────────────────────────────────────────────────────────

    def revise_product(self, product_id: str, changes: str) -> dict:
        """Workflow 2 — Apply revisions to an existing product.

        Steps:
          1. Load existing product JSON
          2. Apply changes per specification
          3. Increment revision number
          4. Run quality check
          5. Save updated file + archive previous version
          6. Log revision to memory
        """
        # ── Step 1: Load existing product ─────────────────────────────────
        product_path = PRODUCT_OUTPUT_DIR / f"{product_id}.json"
        if not product_path.exists():
            return {"status": "error", "error": f"Product not found: {product_id}"}

        try:
            product = json.loads(product_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return {"status": "error", "error": f"Invalid JSON: {exc}"}

        # ── Step 2: Archive previous version ─────────────────────────────
        revision = product.get("revision", 0)
        archive_name = f"{product_id}-rev{revision:03d}-{self._today}.json"
        archive_path = VERSION_HISTORY_DIR / archive_name
        shutil.copy2(str(product_path), str(archive_path))

        # ── Step 3: Apply revision ───────────────────────────────────────
        product["revision"] = revision + 1
        product["last_revised"] = self._now_iso
        product["revision_log"] = product.get("revision_log", [])
        product["revision_log"].append({
            "revision": revision + 1,
            "date": self._today,
            "changes": changes,
        })

        # Apply specific change types if they match known patterns
        if changes.lower().startswith("title:"):
            product["title"] = changes.split(":", 1)[1].strip()
        elif changes.lower().startswith("description:"):
            product["description"] = changes.split(":", 1)[1].strip()
        elif changes.lower().startswith("price:"):
            try:
                product["price"] = float(changes.split(":", 1)[1].strip())
            except ValueError:
                pass
        elif changes.lower().startswith("tags:"):
            tag_str = changes.split(":", 1)[1].strip()
            product["tags"] = [t.strip() for t in tag_str.split(",") if t.strip()]
        elif changes.lower().startswith("type:"):
            new_type = changes.split(":", 1)[1].strip()
            if new_type in PRODUCT_TYPES:
                product["type"] = new_type
                type_info = PRODUCT_TYPES[new_type]
                product["type_label"] = type_info.get("label", new_type)
                product["format"] = type_info.get("format", product.get("format"))
                product["page_range"] = type_info.get("page_range", product.get("page_range"))

        # ── Step 4: Re-run quality check ─────────────────────────────────
        quality = self.factory._quality_check(product)
        product["quality_gate"] = quality

        # ── Step 5: Save updated product ─────────────────────────────────
        product_path.write_text(
            json.dumps(product, indent=2, ensure_ascii=False), encoding="utf-8"
        )

        # ── Step 6: Log revision ─────────────────────────────────────────
        self._log_revision(product_id, revision + 1, changes)

        return {
            "status": "success",
            "workflow": "revision",
            "product_id": product_id,
            "new_revision": revision + 1,
            "quality_score": quality.get("score", 0),
            "archived_path": str(archive_path),
            "product": product,
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Workflow 3: Version and archive management
    # ──────────────────────────────────────────────────────────────────────────

    def run_archive(self) -> dict:
        """Workflow 3 — Version and archive management.

        Steps:
          1. Scan product output directory for new/changed files
          2. Compare against version history
          3. Tag new versions
          4. Archive files older than 30 days
          5. Prune working copies older than 60 days
          6. Update product file inventory
          7. Report stats
        """
        results = {
            "status": "success",
            "workflow": "archive",
            "date": self._today,
            "scanned": 0,
            "archived": 0,
            "pruned": 0,
            "versioned": 0,
            "details": [],
        }

        # ── Step 1: Scan product output directory ────────────────────────
        if not PRODUCT_OUTPUT_DIR.exists():
            return {"status": "error", "error": f"Output dir not found: {PRODUCT_OUTPUT_DIR}"}

        now = datetime.now(timezone.utc)
        product_files = list(PRODUCT_OUTPUT_DIR.glob("*.json"))

        for fpath in product_files:
            results["scanned"] += 1
            fpath = Path(fpath)
            # Get file modification time
            mtime = datetime.fromtimestamp(fpath.stat().st_mtime, tz=timezone.utc)
            age_days = (now - mtime).days

            # ── Step 2-3: Tag new versions ───────────────────────────────
            # Check if this file already has a version history entry
            version_tag = f"{fpath.stem}-v{mtime.strftime('%Y%m%d')}.json"
            version_path = VERSION_HISTORY_DIR / version_tag

            if not version_path.exists():
                shutil.copy2(str(fpath), str(version_path))
                results["versioned"] += 1
                results["details"].append({
                    "file": fpath.name,
                    "action": "versioned",
                    "version_path": str(version_path),
                    "age_days": age_days,
                })

            # ── Step 4: Archive files older than 30 days ─────────────────
            if age_days >= ARCHIVE_AFTER_DAYS:
                archive_tag = f"{fpath.stem}-archived-{self._today}.json"
                archive_path = ARCHIVE_DIR / archive_tag
                if not archive_path.exists():
                    shutil.copy2(str(fpath), str(archive_path))
                    results["archived"] += 1
                    results["details"].append({
                        "file": fpath.name,
                        "action": "archived",
                        "archive_path": str(archive_path),
                        "age_days": age_days,
                    })

        # ── Step 5: Prune version history older than 60 days ─────────────
        for hist_dir in [VERSION_HISTORY_DIR]:
            if not hist_dir.exists():
                continue
            for hf in hist_dir.glob("*.json"):
                hmtime = datetime.fromtimestamp(hf.stat().st_mtime, tz=timezone.utc)
                if (now - hmtime).days >= PRUNE_AFTER_DAYS:
                    hf.unlink()
                    results["pruned"] += 1
                    results["details"].append({
                        "file": hf.name,
                        "action": "pruned",
                        "age_days": (now - hmtime).days,
                    })

        # ── Step 6: Update inventory file in memory ──────────────────────
        inventory = self._build_inventory()
        inventory_path = AGENT_DIR / "product-inventory.json"
        inventory_path.write_text(
            json.dumps(inventory, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        results["inventory_path"] = str(inventory_path)
        results["inventory"] = inventory

        return results

    def _build_inventory(self) -> dict:
        """Build current product file inventory."""
        inventory: dict[str, Any] = {
            "updated_at": self._now_iso,
            "total_products": 0,
            "products": [],
            "version_history_count": 0,
            "archive_count": 0,
        }

        # Scan product output
        if PRODUCT_OUTPUT_DIR.exists():
            for fpath in sorted(PRODUCT_OUTPUT_DIR.glob("*.json")):
                try:
                    data = json.loads(fpath.read_text(encoding="utf-8"))
                    inventory["products"].append({
                        "product_id": data.get("product_id", fpath.stem),
                        "title": data.get("title", ""),
                        "type": data.get("type", ""),
                        "price": data.get("price", 0),
                        "quality_score": data.get("quality_gate", {}).get("score", 0),
                        "revision": data.get("revision", 0),
                        "created_at": data.get("created_at", ""),
                        "last_revised": data.get("last_revised", ""),
                    })
                except (json.JSONDecodeError, OSError):
                    pass

        inventory["total_products"] = len(inventory["products"])

        # Version history count
        if VERSION_HISTORY_DIR.exists():
            inventory["version_history_count"] = len(list(VERSION_HISTORY_DIR.glob("*.json")))

        # Archive count
        if ARCHIVE_DIR.exists():
            inventory["archive_count"] = len(list(ARCHIVE_DIR.glob("*.json")))

        return inventory

    # ──────────────────────────────────────────────────────────────────────────
    # Dispatch integration
    # ──────────────────────────────────────────────────────────────────────────

    def _dispatch_product(self, product: dict) -> dict:
        """Dispatch a product creation decision through the department chain.

        Builds a decision record and sends it via DispatchEngine.
        """
        product_id = product.get("product_id", "unknown")
        product_title = product.get("title", "Untitled Product")
        product_type = product.get("type", "unknown")

        decision = {
            "decision_id": f"DEC-{self._today}-{uuid.uuid4().hex[:4].upper()}",
            "date": self._today,
            "decision_type": "product_create",
            "decision": f"Create and publish new {product_type}: {product_title}",
            "rationale": (
                f"Product-Builder-Agent generated '{product_title}' "
                f"({product_type}) from opportunity brief. "
                f"Quality score: {product.get('quality_gate', {}).get('score', 'N/A')}/10. "
                "Dispatch triggers Design, Content-Factory, Sales, and Publishing chains."
            ),
            "evidence": [{
                "source": "Product-Builder-Agent",
                "finding": f"Product generated: {product_id} - {product_title}",
                "product_id": product_id,
                "quality_score": product.get("quality_gate", {}).get("score"),
            }],
            "decision_maker": "Product-Builder-Agent",
            "priority": "high",
            "product_name": product_title,
            "product_type": product_type,
            "product_id": product_id,
        }

        result = self.dispatch_engine.dispatch(decision)
        return {
            "dispatch_id": result.get("dispatch_id", ""),
            "status": result.get("status", "error"),
            "chain": result.get("chain", []),
            "n_departments": result.get("n_departments", 0),
        }

    # ──────────────────────────────────────────────────────────────────────────
    # Info commands
    # ──────────────────────────────────────────────────────────────────────────

    def list_types(self) -> list[dict]:
        """Return all 16 product types with metadata."""
        types = []
        for ptype, info in PRODUCT_TYPES.items():
            types.append({
                "type": ptype,
                "label": info.get("label", ptype),
                "description": info.get("description", ""),
                "suggested_price": info.get("suggested_price", 0),
                "formats": info.get("formats", []),
                "page_range": info.get("page_range", ""),
                "est_production_hours": info.get("est_production_hours", 0),
            })
        return types

    def get_stats(self) -> dict:
        """Return aggregate statistics."""
        return self.factory.get_stats()

    def list_products(self, verbose: bool = False) -> list[dict]:
        """List all products with metadata."""
        products = self.factory.list_products()

        if not verbose:
            # Return simplified view
            return [
                {
                    "product_id": p.get("product_id", ""),
                    "title": p.get("title", ""),
                    "type": p.get("type", ""),
                    "price": p.get("price", 0),
                    "quality_score": p.get("quality_gate", {}).get("score", 0),
                    "created_at": p.get("created_at", ""),
                    "revision": p.get("revision", 0),
                }
                for p in products
            ]
        return products

    # ──────────────────────────────────────────────────────────────────────────
    # Memory logging
    # ──────────────────────────────────────────────────────────────────────────

    def _log_creation(self, product: dict) -> None:
        """Append a creation record to the agent's memory file."""
        memory_path = AGENT_DIR / "memory.md"
        entry = (
            f"\n| {self._today} | {product.get('product_id', '?')} "
            f"| {product.get('title', '?')} | {product.get('type', '?')} "
            f"| ${product.get('price', 0):.0f} "
            f"| Score: {product.get('quality_gate', {}).get('score', 'N/A')}/10 |"
        )

        try:
            if memory_path.exists():
                text = memory_path.read_text(encoding="utf-8")
                # Find the product table and append
                marker = "## Product Creation Log\n"
                if marker in text:
                    # Find the table body (line after header separator)
                    lines = text.split("\n")
                    insert_idx = None
                    for i, line in enumerate(lines):
                        if line.startswith("|---"):
                            insert_idx = i + 1
                            break
                    if insert_idx:
                        lines.insert(insert_idx, entry)
                        memory_path.write_text("\n".join(lines), encoding="utf-8")
                        return

            # Append to end if table not found
            with open(memory_path, "a", encoding="utf-8") as f:
                f.write(
                    f"\n## Product Creation Log\n\n"
                    f"| Date | ID | Title | Type | Price | Quality |\n"
                    f"|---|-----|-------|------|-------|--------|\n"
                    f"{entry}\n"
                )
        except OSError:
            pass  # Non-critical — don't fail on memory write

    def _log_revision(self, product_id: str, revision: int, changes: str) -> None:
        """Append a revision record to the agent's memory file."""
        memory_path = AGENT_DIR / "memory.md"
        entry = (
            f"\n| {self._today} | {product_id} | r{revision} | {changes[:60]} |"
        )

        try:
            marker = "## Revision Log\n"
            if memory_path.exists():
                text = memory_path.read_text(encoding="utf-8")
                if marker in text:
                    lines = text.split("\n")
                    for i, line in enumerate(lines):
                        if line.startswith("|---") and "Date" in lines[i - 1] if i > 0 else False:
                            lines.insert(i + 1, entry)
                            memory_path.write_text("\n".join(lines), encoding="utf-8")
                            return

            with open(memory_path, "a", encoding="utf-8") as f:
                f.write(
                    f"\n## Revision Log\n\n"
                    f"| Date | Product ID | Revision | Changes |\n"
                    f"|---|-----------|----------|--------|\n"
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
        description=f"{AGENT_NAME} — Product content generation and management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # Workflow 1: Create modes
    create_group = parser.add_argument_group("Workflow 1 — Product Creation")
    create_group.add_argument(
        "--brief", type=str, default="",
        help="Path to an opportunity brief markdown file to parse and generate from",
    )
    create_group.add_argument(
        "--create", action="store_true",
        help="Direct product creation (requires --product-type, --topic)",
    )
    create_group.add_argument(
        "--queue", action="store_true",
        help="Batch process all pending briefs in the Research/Intelligence/routed/ directory",
    )
    create_group.add_argument(
        "--product-type", type=str, default="",
        choices=[
            "workbook", "planner", "checklist", "journal", "prompt_pack",
            "printable", "canva_template", "notion_template", "business_template",
            "tracker", "cheat_sheet", "mini_guide", "digital_toolkit",
            "swipe_file", "lead_magnet", "course_outline",
        ],
        help="Digital product type (use with --create)",
    )
    create_group.add_argument("--title", type=str, default="", help="Product title")
    create_group.add_argument("--topic", type=str, default="", help="Product topic/subject")
    create_group.add_argument("--description", type=str, default="", help="Product description")
    create_group.add_argument("--price", type=float, default=0.0, help="Product price in USD")
    create_group.add_argument("--tags", type=str, default="", help="Comma-separated tags")
    create_group.add_argument(
        "--dispatch", action="store_true",
        help="Dispatch the product through department chains after creation",
    )

    # Workflow 2: Revision
    revision_group = parser.add_argument_group("Workflow 2 — Asset Revision")
    revision_group.add_argument(
        "--revision", action="store_true",
        help="Revise an existing product (requires --product-id, --changes)",
    )
    revision_group.add_argument(
        "--product-id", type=str, default="",
        help="Product ID to revise",
    )
    revision_group.add_argument(
        "--changes", type=str, default="",
        help="Description of changes to apply. Prefix with 'title:', 'description:', "
             "'price:', 'tags:', or 'type:' for structured updates",
    )

    # Workflow 3: Archive
    archive_group = parser.add_argument_group("Workflow 3 — Version & Archive")
    archive_group.add_argument(
        "--archive", action="store_true",
        help="Run version and archive management scan",
    )

    # Info commands
    info_group = parser.add_argument_group("Info Commands")
    info_group.add_argument(
        "--list-types", action="store_true",
        help="List all 16 product types with metadata",
    )
    info_group.add_argument(
        "--stats", action="store_true",
        help="Show product generation statistics",
    )
    info_group.add_argument(
        "--list-products", action="store_true",
        help="List all generated products",
    )
    info_group.add_argument(
        "--verbose", action="store_true",
        help="Verbose output for --list-products",
    )
    info_group.add_argument(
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

    # Ensure we have API key access
    if not keys.get("openai") and not keys.get("nvidia") and not keys.get("anthropic"):
        print("⚠️  No API keys found. Product generation may fail without LLM access.")
        print("   Set OPENAI_API_KEY, NVIDIA_API_KEY, or ANTHROPIC_API_KEY in .env\n")

    agent = ProductBuilderAgent(keys)

    # ── Info commands (no product generation) ─────────────────────────────

    if args.list_types:
        types = agent.list_types()
        if args.json_output:
            print(json.dumps(types, indent=2))
        else:
            sep = "=" * 60
            dash_line = "  " + "─" * 22 + " " + "─" * 18 + "  " + "─" * 6 + "  " + "─" * 12
            print(f"\n{sep}")
            print("  Available Product Types")
            print(f"{sep}")
            print(f"  {'Type':<22s} {'Label':<18s} {'Price':>6s}  {'Pages':<12s}")
            print(dash_line)
            for t in types:
                label = t["label"][:18]
                price = f"${t['suggested_price']:.0f}"
                pages = t["page_range"][:12]
                print(f"  {t['type']:<22s} {label:<18s} {price:>6s}  {pages:<12s}")
            print()
        return 0

    if args.stats:
        stats = agent.get_stats()
        if args.json_output:
            print(json.dumps(stats, indent=2, default=str))
        else:
            print(f"\n{'='*60}")
            print("  Product Factory Statistics")
            print(f"{'='*60}")
            print(f"  Total products:    {stats.get('total_products', 0)}")
            print(f"  Product types:     {stats.get('product_types', 0)}")
            print(f"  By type:           {stats.get('by_type', {})}")
            print(f"  Avg quality score: {stats.get('avg_quality_score', 'N/A')}")
            if stats.get("by_type"):
                print(f"\n  Products by Type:")
                for ptype, count in sorted(stats["by_type"].items()):
                    print(f"    {ptype}: {count}")
            print()
        return 0

    if args.list_products:
        products = agent.list_products(verbose=args.verbose)
        if args.json_output:
            print(json.dumps(products, indent=2, default=str))
        else:
            print(f"\n{'='*60}")
            print(f"  Products ({len(products)} total)")
            print(f"{'='*60}")
            if not products:
                print("  (no products generated yet)")
            else:
                for p in products:
                    score = p.get("quality_score", 0)
                    icon = "🟢" if (isinstance(score, (int, float)) and score >= 8) else "🟡"
                    print(f"  {icon} {p.get('product_id', '?'):<30s} | "
                          f"{p.get('title', ''):<35s} | "
                          f"{p.get('type', ''):<14s} | "
                          f"${p.get('price', 0):>5.0f} | "
                          f"Score: {score}")
            print()
        return 0

    # ── Workflow 1: from-brief ───────────────────────────────────────────

    if args.brief:
        result = agent.from_brief(args.brief, dispatch=args.dispatch)
        _print_result(result, args.json_output)
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 1: direct create ────────────────────────────────────────

    if args.create:
        if not args.product_type:
            print("⚠️  --product-type is required with --create")
            print("   Use --list-types to see available types")
            return 1
        if not args.topic and not args.title:
            print("⚠️  Either --topic or --title is required with --create")
            return 1

        tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else None

        result = agent.create_product(
            product_type=args.product_type,
            title=args.title,
            topic=args.topic,
            description=args.description,
            price=args.price,
            tags=tags,
            dispatch=args.dispatch,
        )
        _print_result(result, args.json_output)
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 1: queue ────────────────────────────────────────────────

    if args.queue:
        result = agent.process_queue(dispatch=args.dispatch)
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            total = result.get("total_briefs", 0)
            processed = result.get("processed", 0)
            skipped = result.get("skipped", 0)
            print(f"\n{'='*60}")
            print("  Queue Processing Complete")
            print(f"{'='*60}")
            print(f"  Total briefs:  {total}")
            print(f"  Processed:     {processed}")
            print(f"  Skipped:       {skipped} (already fulfilled)")
            print(f"  Failed:        {total - processed - skipped}")
            if result.get("results"):
                for r in result["results"]:
                    icon = "✅" if r.get("status") == "success" else "❌"
                    pid = r.get("product_id", "?")
                    brief = r.get("brief", "?")
                    print(f"  {icon} {pid:<30s} | {brief}")
            print()
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 2: revision ─────────────────────────────────────────────

    if args.revision:
        if not args.product_id or not args.changes:
            print("⚠️  --product-id and --changes are required with --revision")
            return 1

        result = agent.revise_product(args.product_id, args.changes)
        _print_result(result, args.json_output)
        return 0 if result.get("status") == "success" else 1

    # ── Workflow 3: archive ──────────────────────────────────────────────

    if args.archive:
        result = agent.run_archive()
        if args.json_output:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n{'='*60}")
            print("  Archive Management Complete")
            print(f"{'='*60}")
            print(f"  Files scanned:   {result.get('scanned', 0)}")
            print(f"  New versions:    {result.get('versioned', 0)}")
            print(f"  Archived:        {result.get('archived', 0)}")
            print(f"  Pruned:          {result.get('pruned', 0)}")
            print(f"  Inventory:       {result.get('inventory_path', 'N/A')}")
            if result.get("details"):
                print(f"\n  Details:")
                for d in result["details"][:10]:  # Show first 10
                    print(f"    [{d['action']}] {d['file']} ({d['age_days']} days)")
                if len(result["details"]) > 10:
                    print(f"    ... and {len(result['details']) - 10} more")
            print()
        return 0 if result.get("status") == "success" else 1

    # ── No action specified ──────────────────────────────────────────────

    parser.print_help()
    return 0


def _print_result(result: dict, json_output: bool = False) -> None:
    """Pretty-print a workflow result."""
    if json_output:
        print(json.dumps(result, indent=2, default=str))
        return

    status = result.get("status", "unknown")
    workflow = result.get("workflow", "?")

    if status == "success":
        icon = "✅"
    elif status == "error":
        icon = "❌"
    else:
        icon = "ℹ️"

    print(f"\n{icon}  [{workflow.upper()}] {status.upper()}")

    if status == "success":
        if result.get("product_id"):
            print(f"  Product ID: {result['product_id']}")
        if result.get("product"):
            p = result["product"]
            print(f"  Title:   {p.get('title', '?')}")
            print(f"  Type:    {p.get('type', '?')}")
            print(f"  Price:   ${p.get('price', 0):.2f}")
            qs = p.get("quality_gate", {}).get("score", "N/A")
            print(f"  Quality: {qs}/10")
            print(f"  Path:    {PRODUCT_OUTPUT_DIR / (p.get('product_id', '?') + '.json')}")
        if result.get("dispatch"):
            d = result["dispatch"]
            print(f"  Dispatch ID: {d.get('dispatch_id', 'N/A')} [{d.get('status', '?')}]")
            print(f"  Chain: {' → '.join(d.get('chain', []))}")

        if workflow == "revision" and result.get("new_revision"):
            print(f"  New revision: r{result['new_revision']}")
            print(f"  Quality score: {result.get('quality_score', 'N/A')}/10")

    elif status == "error":
        print(f"  Error: {result.get('error', 'Unknown error')}")

    print()


if __name__ == "__main__":
    sys.exit(main())
