#!/usr/bin/env python3
"""Product Factory — end-to-end orchestrator for digital product production.

Chains all Design engines into a single pipeline:
  1. Load product definition
  2. Generate cover (Cover Engine)
  3. Generate interior layouts (Interior Layout Engine)
  4. Generate templates (Template Engine)
  5. Export all formats (Export Engine)
  6. Generate mockups (Mockup Engine)
  7. Quality gate
  8. Package & report

Usage:
    from product_factory import ProductFactory
    factory = ProductFactory()
    result = factory.run(product_id="PROD-2026-07-07-xxx")
"""

from __future__ import annotations

import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────

THIS_DIR = Path(__file__).resolve().parent
DESIGN_DIR = THIS_DIR.parent
BUSINESS_DIR = DESIGN_DIR.parent

PRODUCTS_DIR = BUSINESS_DIR / "Products"
ASSETS_DIR = PRODUCTS_DIR / "Assets"
OUTPUT_DIR = DESIGN_DIR / "output"

EXPORTS_DIR = OUTPUT_DIR / "exports"
INTERIORS_DIR = OUTPUT_DIR / "interiors"
MOCKUPS_DIR = OUTPUT_DIR / "mockups"
TEMPLATES_DIR = OUTPUT_DIR / "templates"
COVERS_DIR = OUTPUT_DIR / "images" / "covers"

# Ensure output dirs exist
for d in [EXPORTS_DIR, INTERIORS_DIR, MOCKUPS_DIR, TEMPLATES_DIR, COVERS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Engine loaders (importlib by file path) ────────────────────────────────────

def _load_engine(module_path: str | Path, class_name: str):
    """Dynamically load an engine class from its file path."""
    import importlib.util
    path = Path(module_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Engine not found: {path}")
    name_part = "engine_loader_" + path.stem.replace("-", "_")
    spec = importlib.util.spec_from_file_location(name_part, str(path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load engine: {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    cls = getattr(mod, class_name, None)
    if cls is None:
        raise AttributeError(f"{class_name} not found in {path}")
    return cls()


# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80].strip("-")


CANONICAL_TYPE_MAP = {
    "workbook": "workbook",
    "journal": "journal",
    "planner": "planner",
    "ebook": "ebook",
    "guide": "guide",
    "checklist": "checklist",
    "tracker": "tracker",
    "cheatsheet": "cheatsheet",
    "template": "sop",
    "course": "guide",
    "toolkit": "guide",
    "bundle": "workbook",
    "planner_system": "planner",
    "progress_system": "tracker",
    "template_pack": "checklist",
    "quick_start": "guide",
    # Products/Factory 16-type coverage
    "prompt_pack": "guide",
    "printable": "checklist",
    "canva_template": "sop",
    "notion_template": "sop",
    "business_template": "sop",
    "cheat_sheet": "cheatsheet",
    "mini_guide": "guide",
    "digital_toolkit": "guide",
    "swipe_file": "checklist",
    "lead_magnet": "guide",
    "course_outline": "guide",
}


def _map_type(product_type: str) -> str:
    """Map any product type to the closest supported canonical type."""
    pt = product_type.lower().replace(" ", "_").replace("-", "_")
    return CANONICAL_TYPE_MAP.get(pt, "ebook")


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

class ProductFactory:
    """Orchestrates the full product production pipeline."""

    def __init__(self):
        self.generated_at = _now_iso()
        self._engines: dict[str, Any] = {}

    # ── Engine loading (lazy) ─────────────────────────────────────────────

    @property
    def cover(self):
        if "cover" not in self._engines:
            path = DESIGN_DIR / "Cover-Engine" / "cover_engine.py"
            self._engines["cover"] = _load_engine(path, "CoverEngine")
        return self._engines["cover"]

    @property
    def template(self):
        if "template" not in self._engines:
            path = DESIGN_DIR / "Template-Engine" / "template_engine.py"
            self._engines["template"] = _load_engine(path, "TemplateEngine")
        return self._engines["template"]

    @property
    def export(self):
        if "export" not in self._engines:
            path = DESIGN_DIR / "Export-Engine" / "export_engine.py"
            self._engines["export"] = _load_engine(path, "ExportEngine")
        return self._engines["export"]

    @property
    def mockup(self):
        if "mockup" not in self._engines:
            path = DESIGN_DIR / "Mockup-Engine" / "mockup_engine.py"
            self._engines["mockup"] = _load_engine(path, "MockupEngine")
        return self._engines["mockup"]

    @property
    def interior(self):
        if "interior" not in self._engines:
            path = DESIGN_DIR / "Interior-Layout-Engine" / "interior_engine.py"
            self._engines["interior"] = _load_engine(path, "InteriorLayoutEngine")
        return self._engines["interior"]

    # ── Product loading ───────────────────────────────────────────────────

    def load_product(self, product_id: str) -> dict:
        """Find and load a product definition by ID.

        Searches:
        1. Products/<slug>.json
        2. Products/Factory/output/<product_id>.json
        3. Products/*.json (by product_id field)
        """
        # Try exact ID match
        for pattern in [
            PRODUCTS_DIR / "Factory" / "output" / f"{product_id}.json",
            PRODUCTS_DIR / f"{product_id}.json",
        ]:
            if pattern.exists():
                data = json.loads(pattern.read_text(encoding="utf-8"))
                return self._normalize(data)

        # Scan for product_id field in all JSON files
        for jf in sorted(PRODUCTS_DIR.rglob("*.json")):
            # Skip subdirs that are not product definitions
            if "Gumroad" in jf.parts or "Factory" in jf.parts:
                continue
            try:
                data = json.loads(jf.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data.get("product_id") == product_id:
                    return self._normalize(data)
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue

        raise ValueError(f"Product not found: {product_id}")

    @staticmethod
    def _normalize(data: dict) -> dict:
        data.setdefault("title", data.get("title", "Untitled Product"))
        data.setdefault("type", data.get("type", "ebook"))
        data.setdefault("product_id", data.get("product_id", "PROD-UNKNOWN"))
        # Map to canonical type
        data["_canonical_type"] = _map_type(data["type"])
        # Content: join outline sections into markdown if no content field
        if "content" not in data or not data.get("content"):
            sections = data.get("outline", data.get("content_sections", []))
            md_lines = []
            for sec in sections:
                title = sec.get("title", "")
                md_lines.append(f"# {title}")
                desc = sec.get("description", "")
                if desc:
                    md_lines.append(desc)
                key_points = sec.get("key_points", [])
                for kp in key_points:
                    md_lines.append(f"- {kp}")
                md_lines.append("")
            data["content"] = "\n".join(md_lines)
        # Ensure at least title and type_label
        if "type_label" not in data:
            data["type_label"] = data["type"].replace("_", " ").title()
        return data

    # ── Core pipeline ─────────────────────────────────────────────────────

    def run(
        self,
        product_id: str,
        *,
        force: bool = False,
        skip: list[str] | None = None,
    ) -> dict:
        """Run the full product production pipeline.

        Args:
            product_id: Product ID to produce.
            force: Re-run even if files already exist.
            skip: List of engine names to skip.

        Returns:
            Dict with per-engine results.
        """
        skip = skip or []

        # 1. Load product
        product = self.load_product(product_id)
        title = product["title"]
        ptype = product["type"]
        canonical = product["_canonical_type"]
        content = product.get("content", "")
        interior_content = product.get("interior_content")  # Optional LLM-enriched blocks
        slug = _slugify(title)

        print(f"\n{'='*60}")
        print(f"  Product Factory — {title}")
        print(f"  ID: {product_id}  |  Type: {ptype}  |  Canonical: {canonical}")
        print(f"{'='*60}\n")

        result = {
            "product_id": product_id,
            "title": title,
            "type": ptype,
            "canonical_type": canonical,
            "started_at": _now_iso(),
            "engines": {},
        }

        # 2. Cover Engine
        if "cover" not in skip:
            result["engines"]["cover"] = self._run_cover(title, canonical, slug, product)
        else:
            result["engines"]["cover"] = {"status": "skipped"}

        # 3. Interior Layout Engine
        if "interior" not in skip and "interior" not in skip:
            result["engines"]["interior"] = self._run_interior(
                title, canonical, slug, content, product, interior_content,
            )
        else:
            result["engines"]["interior"] = {"status": "skipped"}

        # 4. Template Engine
        if "template" not in skip:
            result["engines"]["template"] = self._run_template(title, canonical, product)
        else:
            result["engines"]["template"] = {"status": "skipped"}

        # 5. Export Engine
        if "export" not in skip:
            cover_path = self._get_cover_path(result, slug)
            interior_path = self._get_interior_path(result, slug)
            result["engines"]["export"] = self._run_export(
                title, canonical, slug, content, product, cover_path, interior_path,
            )
        else:
            result["engines"]["export"] = {"status": "skipped"}

        # 6. Mockup Engine
        if "mockup" not in skip:
            cover_path = self._get_cover_path(result, slug)
            result["engines"]["mockup"] = self._run_mockup(title, canonical, slug, cover_path)
        else:
            result["engines"]["mockup"] = {"status": "skipped"}

        # 7. Quality gate
        result["quality_gate"] = self._quality_gate(result)
        result["completed_at"] = _now_iso()
        result["status"] = "passed" if all(
            e.get("status") in ("completed", "skipped")
            for e in result["engines"].values()
        ) else "partial_failure"

        # Print summary
        self._print_summary(result)
        return result

    # ── Per-engine runners ────────────────────────────────────────────────

    def _run_cover(self, title: str, canonical: str, slug: str, product: dict) -> dict:
        print(f"  [1/6] Cover Engine...", end=" ", flush=True)
        try:
            cover_result = self.cover.generate(
                title=title,
                product_type=canonical,
            )
            status = cover_result.get("status", "completed")
            print(f"[{status.upper()}]")
            return cover_result
        except Exception as e:
            print(f"[FAILED] {e}")
            return {"status": "failed", "error": str(e)}

    def _run_interior(
        self, title: str, canonical: str, slug: str,
        content: str, product: dict,
        interior_content: list[dict] | None = None,
    ) -> dict:
        print(f"  [2/6] Interior Layout Engine...", end=" ", flush=True)
        try:
            # Use LLM-enriched interior blocks if available, otherwise auto-generate
            interior_result = self.interior.generate(
                product_type=canonical,
                title=title,
                subtitle=product.get("topic", ""),
                author=product.get("author", "Calm Mind Blueprint"),
                content=interior_content,  # LLM-enriched content → rich PDFs
            )
            status = interior_result.get("status", "completed")
            print(f"[{status.upper()}]")
            return interior_result
        except Exception as e:
            print(f"[FAILED] {e}")
            return {"status": "failed", "error": str(e)}

    def _run_template(self, title: str, canonical: str, product: dict) -> dict:
        print(f"  [3/6] Template Engine...", end=" ", flush=True)
        try:
            # Map canonical type to template variant
            TEMPLATE_TYPE_MAP = {
                "checklist": "checklist",
                "tracker": "tracker",
                "cheatsheet": "cheatsheet",
                "sop": "sop",
                "planner": "tracker",
            }
            ttype = TEMPLATE_TYPE_MAP.get(canonical, "worksheet")

            # Build structured content appropriate for each template type
            title_words = title.split()[:4]
            structured_content = {}
            if ttype == "worksheet":
                structured_content = {
                    "sections": [
                        {"prompt": f"Key Insight from {title}", "instructions": "Write your main takeaway from this section.", "lines": 6},
                        {"prompt": "Action Step", "instructions": "What is one action you can take based on this?", "lines": 4},
                        {"prompt": "Challenge", "instructions": "What obstacle might you face?", "lines": 4},
                    ]
                }
            elif ttype == "checklist":
                structured_content = {
                    "categories": [
                        {"title": "Preparation", "items": ["Review product outline", "Gather reference materials", "Set up workspace"]},
                        {"title": "Execution", "items": ["Complete first section", "Review for consistency", "Apply brand styles"]},
                        {"title": "Review", "items": ["Proofread content", "Verify formatting", "Export final version"]},
                    ]
                }
            elif ttype == "tracker":
                structured_content = {
                    "title": title,
                    "columns": ["Day", "Status", "Notes"],
                    "rows": [
                        ["Day 1", "☐", ""],
                        ["Day 2", "☐", ""],
                        ["Day 3", "☐", ""],
                        ["Day 4", "☐", ""],
                        ["Day 5", "☐", ""],
                        ["Day 6", "☐", ""],
                        ["Day 7", "☐", ""],
                    ],
                }

            template_result = self.template.generate(
                template_type=ttype,
                title=title,
                content=structured_content,
            )
            status = template_result.get("status", "completed")
            print(f"[{status.upper()}]")
            return template_result
        except Exception as e:
            print(f"[FAILED] {e}")
            return {"status": "failed", "error": str(e)}

    def _run_export(
        self, title: str, canonical: str, slug: str,
        content: str, product: dict,
        cover_path: str | None, interior_path: str | None,
    ) -> dict:
        print(f"  [4/6] Export Engine...", end=" ", flush=True)
        try:
            # Export engine expects markdown_source as a file path.
            # Write content to temp markdown file.
            product_id = product.get("product_id", slug)
            md_dir = EXPORTS_DIR / product_id
            md_dir.mkdir(parents=True, exist_ok=True)
            md_path = md_dir / f"{slug}-source.md"
            md_path.write_text(content or "# Untitled\n\nNo content provided.", encoding="utf-8")

            export_result = self.export.package(
                product_id=product_id,
                title=title,
                markdown_source=str(md_path),
                cover_path=cover_path or "",
                product_type=canonical,
                author=product.get("author", "Blueprint Studios"),
            )
            status = export_result.get("status", "completed")
            print(f"[{status.upper()}]")
            return export_result
        except Exception as e:
            print(f"[FAILED] {e}")
            return {"status": "failed", "error": str(e)}

    def _run_mockup(self, title: str, canonical: str, slug: str, cover_path: str | None) -> dict:
        print(f"  [5/6] Mockup Engine...", end=" ", flush=True)
        try:
            mockup_result = self.mockup.generate(
                title=title,
                product_type=canonical,
                cover_path=cover_path or "",
                mockup_types=["device_frame", "social_preview", "display", "thumbnail_variants"],
            )
            status = mockup_result.get("status", "completed")
            print(f"[{status.upper()}]")
            return mockup_result
        except Exception as e:
            print(f"[FAILED] {e}")
            return {"status": "failed", "error": str(e)}

    # ── Helpers ───────────────────────────────────────────────────────────

    @staticmethod
    def _get_cover_path(result: dict, slug: str) -> str | None:
        """Extract cover PNG path from engine result."""
        cover = result.get("engines", {}).get("cover", {})
        # Cover Engine returns {formats: {digital_png: path, ...}}
        fmts = cover.get("formats", {})
        if isinstance(fmts, dict):
            path = fmts.get("digital_png") or fmts.get("thumbnail") or ""
            if path:
                return str(path)
        return None

    @staticmethod
    def _get_interior_path(result: dict, slug: str) -> str | None:
        interior = result.get("engines", {}).get("interior", {})
        if isinstance(interior, dict):
            pdf_path = interior.get("pdf", "")
            return str(pdf_path) if pdf_path else None
        return None

    def _quality_gate(self, result: dict) -> dict:
        """Run basic quality checks on engine outputs."""
        issues = []
        for engine_name, engine_result in result["engines"].items():
            if engine_result.get("status") == "failed":
                issues.append(f"{engine_name}: failed")
            elif engine_result.get("status") == "error":
                issues.append(f"{engine_name}: error")

        checks = {
            "all_engines_ran": len(issues) == 0,
            "issues": issues,
            "total_engines": len(result["engines"]),
            "failed_engines": len(issues),
        }
        checks["passed"] = checks["all_engines_ran"]
        return checks

    def _print_summary(self, result: dict):
        print(f"\n{'─'*60}")
        status_icon = "✅" if result["status"] == "passed" else "⚠️"
        print(f"  {status_icon} Product Factory — {result['status'].upper()}")
        print(f"  Title: {result['title']}")
        print(f"  Type:  {result['type']} → {result['canonical_type']}")
        print()
        for name, engine in result["engines"].items():
            icon = {"completed": "✅", "skipped": "⏭", "failed": "❌"}.get(engine.get("status", ""), "❓")
            print(f"    {icon} {name:12s} {engine.get('status', 'unknown')}")
        qg = result["quality_gate"]
        qg_icon = "✅" if qg["passed"] else "❌"
        print(f"    {qg_icon} quality_gate  {'passed' if qg['passed'] else f'{len(qg.get("issues", []))} issues'}")
        print(f"{'─'*60}\n")


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Product Factory — orchestrator")
    parser.add_argument("--product-id", required=True, help="Product ID to produce")
    parser.add_argument("--force", action="store_true", help="Re-run all engines")
    parser.add_argument("--skip", nargs="+", default=[], help="Engines to skip")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument(
        "--engines",
        nargs="+",
        choices=["cover", "interior", "template", "export", "mockup"],
        help="Run only specific engines (in order)",
    )
    args = parser.parse_args()

    factory = ProductFactory()

    try:
        if args.engines:
            result = factory.run(
                product_id=args.product_id,
                force=args.force,
                skip=[e for e in ["cover", "interior", "template", "export", "mockup"] if e not in args.engines],
            )
        else:
            result = factory.run(
                product_id=args.product_id,
                force=args.force,
                skip=args.skip,
            )
    except Exception as e:
        if args.json:
            result = {
                "status": "failed",
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
        else:
            print(f"\n❌ Product Factory FAILED: {e}")
            traceback.print_exc()
            return

    if args.json:
        # Make JSON-safe
        def _safe(obj):
            if isinstance(obj, dict):
                return {k: _safe(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [_safe(i) for i in obj]
            elif isinstance(obj, Path):
                return str(obj)
            return obj
        print(json.dumps(_safe(result), indent=2, default=str))
    else:
        print("Done.")


if __name__ == "__main__":
    main()
