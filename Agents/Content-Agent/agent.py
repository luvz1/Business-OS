#!/usr/bin/env python3
"""
Content Agent — Strategy Director for the Script Writing Layer.

Consumes PDE production_requirements.json, builds content briefs with strategic
enrichment, routes briefs to specialist writers via the Writer Registry, collects
completed scripts, validates them through the Script Quality Gate, and routes
validated scripts to production agents (Media-Agent / Video-Agent).

**Architecture:**
  - Input: Businesses/Digital-Products-Business/Marketing/PDE/output/<pde-file>.json (production_requirements)
  - Process: PDE → ContentBrief → validation → writer routing → script collection
            → validation → production routing
  - Output: Agents/<Writer>/output/<brief_id>.json (script_draft)
            Content-Agent/scripts/<brief_id>.json (validated copy for routing)

**Handoff Chain:**
  PDE → Content-Agent → Writer → Content-Agent (validate) → Media/Video Agent

Usage:
    python agent.py produce --pde Businesses/Digital-Products-Business/Marketing/PDE/output/requirements.json
    python agent.py produce --pde Businesses/Digital-Products-Business/Marketing/PDE/output/requirements.json --verbose
    python agent.py writer-status
    python agent.py validate --brief path/to/brief.json
    python agent.py validate --script path/to/script.json
"""

import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Optional

# ── Add parent to path for Shared module ──────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the Content Agent."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def load_json(path: Path) -> dict:
    """Load and return JSON from a file path."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with open(path) as f:
        return json.load(f)


def save_json(path: Path, data: dict) -> None:
    """Save a dict as pretty-printed JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def cmd_produce(args) -> None:
    """Full produce pipeline: PDE → Brief → Writer → Validate → Route."""
    logger = logging.getLogger("content-agent.produce")
    pde_path = Path(args.pde)
    research_dir = Path(args.research_dir) if args.research_dir else None

    # ── Load env ───────────────────────────────────────────────────────
    try:
        from Shared.env import load_env
        load_env("Content-Agent")
    except ImportError:
        logger.debug("Shared.env not available — relying on OS env vars")

    # ── Feature flag ───────────────────────────────────────────────────
    import os
    USE_LLM = os.environ.get("USE_LLM_GENERATION", "").lower() in ("true", "1", "yes")

    # ── 1. Load PDE ────────────────────────────────────────────────────
    logger.info("Loading PDE from %s", pde_path)
    try:
        pde = load_json(pde_path)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load PDE: %s", exc)
        sys.exit(1)

    # ── 2. Build ContentBrief ──────────────────────────────────────────
    from modules.content_brief_builder import build_brief, brief_to_dict
    from modules.strategy_builder import build_strategic_context

    # Load optional research enrichment
    research = None
    if research_dir:
        try:
            research = _load_research_for_pde(pde, research_dir)
        except Exception as exc:
            logger.warning("Research enrichment failed: %s", exc)

    brief_obj = build_brief(pde, research)

    # Strategic enrichment works with or without research
    strategy = build_strategic_context(pde, research)
    brief_obj.core_angle = strategy.core_angle
    brief_obj.key_points = strategy.key_points
    brief_obj.hook_direction = strategy.hook_direction
    brief_obj.visual_notes = strategy.visual_notes

    brief = brief_to_dict(brief_obj)
    logger.info("Built brief %s for %s / %s", brief["brief_id"], brief["platform"], brief["format"])

    # ── 3. Validate brief ──────────────────────────────────────────────
    from modules.output_validator import validate_content_brief

    brief_result = validate_content_brief(brief)
    if not brief_result.passed:
        logger.error("Content Brief validation FAILED:")
        for err in brief_result.errors:
            logger.error("  ✗ %s", err)
        sys.exit(1)

    logger.info("Content Brief validated successfully")

    # Save brief for audit
    briefs_dir = args.briefs_dir or (Path("Agents/Content-Agent/briefs"))
    brief_path = Path(briefs_dir) / f"{brief['brief_id']}.json"
    save_json(brief_path, brief)
    logger.info("Brief saved to %s", brief_path)

    # ── 4a. LLM Generation path (feature-gated) ────────────────────────
    if USE_LLM:
        from modules.llm_prompt_assembler import assemble_llm_prompt
        from modules.generator import generate_content

        prompt = assemble_llm_prompt(brief)
        metadata = {
            "content_type": brief["content_type"],
            "goal": brief["core_angle"],
            "pain": "",
            "desired_outcome": "",
            "objection": "",
        }

        master, packages = generate_content(
            prompt=prompt,
            topic=brief.get("topic", ""),
            platform=brief["platform"],
            metadata=metadata,
            output_dir=Path(f"Content/generated/{brief['brief_id']}") if args.output_dir else None,
        )

        if master:
            logger.info("LLM-generated content produced successfully for %s / %s",
                        brief["platform"], brief["format"])
            logger.info("=" * 60)
            logger.info("  LLM GENERATION COMPLETE")
            logger.info("  PDE:     %s", pde_path)
            logger.info("  Brief:   %s (%s)", brief["brief_id"], brief["format"])
            logger.info("  Packages: %d platform-specific variants", len(packages))
            logger.info("=" * 60)
            return
        else:
            logger.warning("LLM generation failed — falling back to template path")

    # ── 4b. Route to writer (template path / fallback) ──────────────────
    from modules.writer_registry import find_writers_by_format, route_brief_to_writer

    fmt = brief.get("format", "")
    writers = find_writers_by_format(fmt)

    if not writers:
        logger.error("No active writer found for format '%s'", fmt)
        sys.exit(1)

    writer = writers[0]  # best match (exact format + fastest cycle)
    logger.info("Routing brief to writer: %s (cycle: %.1f h)", writer.name,
                writer.capabilities[fmt].avg_cycle_hours)

    intake_path = route_brief_to_writer(brief, writer.name)
    if not intake_path:
        logger.error("Failed to route brief to %s", writer.name)
        sys.exit(1)

    logger.info("Brief routed to %s → %s", writer.name, intake_path)

    # ── 5. Collect script ──────────────────────────────────────────────
    from modules.writer_registry import collect_script

    timeout = args.timeout if args.timeout else 4
    logger.info("Waiting for script (timeout: %d h)...", timeout)

    script = collect_script(writer.name, brief["brief_id"], timeout_hours=timeout)
    if not script:
        logger.error("Script collection timed out for brief %s after %d h",
                      brief["brief_id"], timeout)
        sys.exit(1)

    logger.info("Script collected: %s (platform: %s, format: %s)",
                script.get("script_id"), script.get("platform"), script.get("format"))

    # ── 6. Validate script ─────────────────────────────────────────────
    from modules.output_validator import validate_script_draft, validate_for_production

    script_result = validate_script_draft(script, brief)
    if not script_result.passed:
        logger.error("Script Quality Gate FAILED:")
        for err in script_result.errors:
            logger.error("  ✗ %s", err)
        sys.exit(1)

    logger.info("Script passed Quality Gate")

    # ── 7. Validate for production target ──────────────────────────────
    prod_target = args.production_target or _infer_production_target(fmt)
    prod_result = validate_for_production(script, prod_target)
    if not prod_result.passed:
        logger.warning("Production validation for %s had warnings:", prod_target)
        for err in prod_result.errors:
            logger.warning("  ⚠ %s", err)

    # ── 8. Save validated script ───────────────────────────────────────
    scripts_dir = args.scripts_dir or (Path("Agents/Content-Agent/scripts"))
    script_save_path = Path(scripts_dir) / f"{script.get('script_id', brief['brief_id'])}.json"
    save_json(script_save_path, script)
    logger.info("Validated script saved to %s", script_save_path)

    # ── Summary ────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("  PRODUCTION PIPELINE COMPLETE")
    logger.info("  PDE:     %s", pde_path)
    logger.info("  Brief:   %s (%s)", brief["brief_id"], brief["format"])
    logger.info("  Writer:  %s", writer.name)
    logger.info("  Script:  %s", script.get("script_id"))
    logger.info("  Route:   %s", prod_target)
    logger.info("=" * 60)


def _load_research_for_pde(pde: dict, research_dir: Path) -> Optional[dict]:
    """Attempt to load relevant research data for PDE enrichment."""
    platform = pde.get("platform", "unknown")
    content_type = pde.get("content_type", "education")
    topic = pde.get("topic", "")

    # Try topic-specific research first
    if topic:
        topic_file = research_dir / f"{topic.replace(' ', '_').lower()}.json"
        if topic_file.exists():
            return load_json(topic_file)

    # Fall back to platform research
    platform_file = research_dir / f"{platform}.json"
    if platform_file.exists():
        return load_json(platform_file)

    return None


def _infer_production_target(fmt: str) -> str:
    """Infer which production agent should receive the script."""
    video_formats = ["reel", "short", "video", "webinar", "podcast"]
    if any(vf in fmt for vf in video_formats):
        return "Video-Agent"
    return "Media-Agent"


def cmd_brief(args) -> None:
    """Build and validate a content brief from PDE without routing to a writer."""
    logger = logging.getLogger("content-agent.brief")
    pde_path = Path(args.pde)

    try:
        pde = load_json(pde_path)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logger.error("Failed to load PDE: %s", exc)
        sys.exit(1)

    from modules.content_brief_builder import build_brief, brief_to_dict
    from modules.strategy_builder import build_strategic_context
    from modules.output_validator import validate_content_brief

    research = None
    if args.research_dir:
        research = _load_research_for_pde(pde, Path(args.research_dir))

    brief_obj = build_brief(pde, research)

    strategy = build_strategic_context(pde, research)
    brief_obj.core_angle = strategy.core_angle
    brief_obj.key_points = strategy.key_points
    brief_obj.hook_direction = strategy.hook_direction
    brief_obj.visual_notes = strategy.visual_notes

    brief = brief_to_dict(brief_obj)

    result = validate_content_brief(brief)
    if result.passed:
        logger.info("Content Brief VALID — %s / %s", brief["platform"], brief["format"])
    else:
        logger.error("Content Brief INVALID:")
        for err in result.errors:
            logger.error("  ✗ %s", err)

    # Print brief to stdout
    print(json.dumps(brief, indent=2))

    if not result.passed:
        sys.exit(1)


def cmd_validate(args) -> None:
    """Validate a content brief or script draft in isolation."""
    logger = logging.getLogger("content-agent.validate")

    from modules.output_validator import validate_content_brief, validate_script_draft

    brief_path = args.brief
    script_path = args.script

    if brief_path:
        try:
            brief = load_json(Path(brief_path))
        except (FileNotFoundError, json.JSONDecodeError) as exc:
            logger.error("Failed to load brief: %s", exc)
            sys.exit(1)

        result = validate_content_brief(brief)
        _print_validation(result, f"Content Brief ({brief_path})")
        if not result.passed:
            sys.exit(1)

    if script_path:
        try:
            script = load_json(Path(script_path))
        except (FileNotFoundError, json.JSONDecodeError) as exc:
            logger.error("Failed to load script: %s", exc)
            sys.exit(1)

        brief = None
        if args.brief_for_script:
            try:
                brief = load_json(Path(args.brief_for_script))
            except (FileNotFoundError, json.JSONDecodeError):
                logger.warning("Could not load reference brief for CTA check")

        result = validate_script_draft(script, brief)
        _print_validation(result, f"Script Draft ({script_path})")
        if not result.passed:
            sys.exit(1)


def cmd_writer_status(args) -> None:
    """Display status of all registered writers."""
    from modules.writer_registry import get_writer_status

    status = get_writer_status()
    print(f"{'Writer':<30} {'Status':<10} {'Formats':<50} {'Intake':<40} {'Output':<40}")
    print("-" * 170)
    for name, info in sorted(status.items()):
        fmt_list = ", ".join(info["formats"])
        print(f"{name:<30} {info['status']:<10} {fmt_list:<50} {info['intake']:<40} {info['output']:<40}")


def _print_validation(result, label: str) -> None:
    """Print validation result to stdout."""
    status = "✅ PASS" if result.passed else "❌ FAIL"
    print(f"\n{status} — {label}")
    if result.errors:
        for err in result.errors:
            print(f"  ✗ {err}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Content Agent — Strategy Director for the Script Writing Layer",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable debug logging")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # ── produce ─────────────────────────────────────────────────────────
    produce = subparsers.add_parser("produce", help="Full pipeline: PDE → validated script")
    produce.add_argument("--pde", required=True, help="Path to PDE production_requirements.json")
    produce.add_argument("--research-dir", default="", help="Research data directory for enrichment")
    produce.add_argument("--briefs-dir", default="", help="Brief output directory")
    produce.add_argument("--scripts-dir", default="", help="Validated script output directory")
    produce.add_argument("--production-target", default="", help="Override production agent target")
    produce.add_argument("--timeout", type=int, default=4, help="Writer timeout in hours (default: 4)")
    produce.add_argument("--output-dir", default="", help="Output directory for LLM-generated content")

    # ── brief ───────────────────────────────────────────────────────────
    brief_cmd = subparsers.add_parser("brief", help="Build and validate a content brief only")
    brief_cmd.add_argument("--pde", required=True, help="Path to PDE production_requirements.json")
    brief_cmd.add_argument("--research-dir", default="", help="Research data directory")
    brief_cmd.add_argument("--output", default="", help="Save brief to file path")

    # ── validate ────────────────────────────────────────────────────────
    validate = subparsers.add_parser("validate", help="Validate a brief or script in isolation")
    validate.add_argument("--brief", default="", help="Path to brief JSON to validate")
    validate.add_argument("--script", default="", help="Path to script JSON to validate")
    validate.add_argument("--brief-for-script", default="", help="Reference brief for CTA checking")

    # ── writer-status ───────────────────────────────────────────────────
    subparsers.add_parser("writer-status", help="Show registered writer status")

    args = parser.parse_args()
    setup_logging(args.verbose)

    if args.command == "produce":
        cmd_produce(args)
    elif args.command == "brief":
        cmd_brief(args)
    elif args.command == "validate":
        cmd_validate(args)
    elif args.command == "writer-status":
        cmd_writer_status()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
