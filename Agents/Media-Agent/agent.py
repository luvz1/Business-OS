#!/usr/bin/env python3
"""
Media Agent — plan, generate, and upload platform-ready media assets.

Consumes PlatformPackage bundles from the Content Agent and produces
platform-ready media assets (images, videos) via AI generation (Flux,
Seedream, Kling, Veo3) with a graceful fallback chain.

**Architecture:**
  - plan:   PlatformPackages → media-plan.json  (extract requirements)
  - generate: media-plan.json → media-assets.json + files (AI dispatch)
  - upload: media-assets → media-ids.json (WoopSocial upload)
  - all:    plan + generate + upload in sequence

Usage:
    python agent.py --action plan --master-content <path> --output <path>
    python agent.py --action generate --media-plan <path> --output-dir <path>
    python agent.py --action upload --media-dir <path> --output <path>
    python agent.py --action all --master-content <path> --output-dir <path>
"""

import argparse
import logging
import sys
from pathlib import Path

# ── Add parent to path for Shared module ──────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for the Media Agent."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Media Agent — plan, generate, upload platform-ready assets",
    )
    parser.add_argument(
        "--action", "-a",
        required=True,
        choices=["plan", "generate", "upload", "all"],
        help="Action to perform: plan, generate, upload, or all",
    )
    parser.add_argument(
        "--master-content", "-m",
        default="",
        help="Path to MasterContent directory (for 'plan' or 'all')",
    )
    parser.add_argument(
        "--media-plan", "-p",
        default="",
        help="Path to media-plan.json (for 'generate')",
    )
    parser.add_argument(
        "--media-dir", "-d",
        default="",
        help="Directory containing generated media (for 'upload')",
    )
    parser.add_argument(
        "--output", "-o",
        default="",
        help="Output file path for plan/upload results",
    )
    parser.add_argument(
        "--output-dir", "-od",
        default="",
        help="Output directory for generated files",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug logging",
    )
    parser.add_argument(
        "--cache-dir",
        default="",
        help="Media cache directory",
    )
    parser.add_argument(
        "--project-id",
        default="",
        help="WoopSocial project ID for media uploads",
    )
    args = parser.parse_args()

    setup_logging(args.verbose)
    logger = logging.getLogger("media-agent")

    # ── Load env (optional) ────────────────────────────────────────────
    try:
        from Shared.env import load_env
        load_env("Media-Agent")
    except ImportError:
        logger.debug("Shared.env not available — relying on OS env vars")

    # ── Resolve paths ──────────────────────────────────────────────────
    if args.action in ("plan", "all") and args.master_content:
        master_path = Path(args.master_content)
    else:
        master_path = Path(args.master_content) if args.master_content else Path()

    if args.action in ("generate",) and args.media_plan:
        plan_path = Path(args.media_plan)
    else:
        plan_path = Path(args.media_plan) if args.media_plan else Path()

    if args.action in ("upload",) and args.media_dir:
        media_dir = Path(args.media_dir)
    else:
        media_dir = Path(args.media_dir) if args.media_dir else Path()

    cache_dir = Path(args.cache_dir) if args.cache_dir else None
    output_dir = Path(args.output_dir) if args.output_dir else Path()

    # ── Import modules ─────────────────────────────────────────────────
    from modules.media_planner import (
        build_media_plan,
        write_media_plan,
        read_media_plan,
    )
    from modules.generator import (
        generate_assets,
        write_asset_manifest,
        read_asset_manifest,
    )
    from modules.uploader import (
        upload_assets,
        write_upload_manifest,
    )

    # ── Execute action ─────────────────────────────────────────────────

    if args.action in ("plan", "all"):
        _do_plan(master_path, output_dir, cache_dir, logger, args)

    if args.action == "generate":
        _do_generate(plan_path, output_dir, cache_dir, logger, args)

    if args.action in ("upload", "all"):
        if args.action == "all":
            # In 'all' mode, read assets from default manifest path
            manifest_path = output_dir / "media-assets.json"
            if manifest_path.exists():
                assets = read_asset_manifest(manifest_path)
            else:
                logger.warning("No media-assets.json found — running generate first")
                plan_p = output_dir / "media-plan.json"
                _do_generate(plan_p, output_dir, cache_dir, logger, args)
                assets = read_asset_manifest(manifest_path)
        else:
            # In 'upload' mode, read from media-dir's manifest
            manifest_path = media_dir / "media-assets.json"
            if manifest_path.exists():
                assets = read_asset_manifest(manifest_path)
            else:
                # Try reading bundle files directly from media-dir
                assets = []
                for f in sorted(media_dir.glob("*.json")):
                    if f.name == "media-assets.json":
                        continue
                    import json
                    try:
                        with open(f, encoding="utf-8") as fh:
                            assets.append(json.load(fh))
                    except (json.JSONDecodeError, OSError):
                        pass
                if not assets:
                    logger.error("No assets found to upload in %s", media_dir)
                    sys.exit(1)

        _do_upload(assets, output_dir, logger, args)

    # ── Summary ────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info("  MEDIA AGENT COMPLETE")
    logger.info("  Action: %s", args.action)
    logger.info("=" * 60)


def _do_plan(
    master_path: Path,
    output_path: Path,
    cache_dir: Path | None,
    logger: logging.Logger,
    args: argparse.Namespace,
) -> None:
    """Execute the plan phase: read bundles, produce media-plan.json."""
    # Determine bundles directory
    bundles_dir = master_path / "bundles" if master_path.exists() else master_path
    if not bundles_dir.exists():
        logger.error("Bundles directory not found: %s", bundles_dir)
        sys.exit(1)

    logger.info("Planning media from %s", bundles_dir)

    requests = build_media_plan(bundles_dir, cache_dir)

    if not requests:
        logger.warning("No media requests generated — no platforms need media")
        # Still write an empty plan
        plan_file = output_path if output_path.suffix == ".json" else master_path / "media-plan.json"
        write_media_plan([], plan_file)
        return

    # Determine output path
    plan_file = output_path if output_path.suffix == ".json" else master_path / "media-plan.json"
    write_media_plan(requests, plan_file)

    logger.info("Plan: %d requests across %d platforms",
                len(requests), len({r.platform for r in requests}))


def _do_generate(
    plan_path: Path,
    output_dir: Path,
    cache_dir: Path | None,
    logger: logging.Logger,
    args: argparse.Namespace,
) -> None:
    """Execute the generate phase: read media-plan, dispatch to AI."""
    if not plan_path.exists():
        logger.error("Media plan not found: %s", plan_path)
        sys.exit(1)

    logger.info("Generating media from plan: %s", plan_path)

    requests = read_media_plan(plan_path)
    if not requests:
        logger.warning("Media plan is empty — nothing to generate")
        manifest_path = output_dir / "media-assets.json"
        output_dir.mkdir(parents=True, exist_ok=True)
        write_asset_manifest([], manifest_path)
        return

    assets = generate_assets(requests, output_dir)

    manifest_path = output_dir / "media-assets.json"
    write_asset_manifest(assets, manifest_path)

    generated = sum(1 for a in assets if a.status == "generated")
    pending = sum(1 for a in assets if a.status == "pending")
    skipped = sum(1 for a in assets if a.status == "skipped")
    logger.info("Generated: %d generated, %d pending (MCP dispatch), %d skipped",
                generated, pending, skipped)


def _do_upload(
    assets: list[dict],
    output_dir: Path,
    logger: logging.Logger,
    args: argparse.Namespace,
) -> None:
    """Execute the upload phase: upload assets to WoopSocial."""
    if not assets:
        logger.warning("No assets to upload")
        upload_file = output_dir / "media-ids.json" if output_dir else Path("media-ids.json")
        output_dir.mkdir(parents=True, exist_ok=True)
        write_upload_manifest([], upload_file)
        return

    logger.info("Uploading %d assets", len(assets))

    records = upload_assets(assets, output_dir, project_id=args.project_id)

    upload_file = output_dir / "media-ids.json"
    write_upload_manifest(records, upload_file)

    uploaded = sum(1 for r in records if r.status == "uploaded")
    pending = sum(1 for r in records if r.status == "pending")
    failed = sum(1 for r in records if r.status == "failed")
    skipped = sum(1 for r in records if r.status == "skipped")
    logger.info("Upload: %d uploaded, %d pending, %d failed, %d skipped",
                uploaded, pending, failed, skipped)


if __name__ == "__main__":
    main()
