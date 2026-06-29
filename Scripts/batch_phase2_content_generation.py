#!/usr/bin/env python3
"""
Phase 2: Batch Content Generation — Template Pipeline

Processes 38 PDE files across 7 platforms through the template-based
writer agents (NO API calls required). Each PDE contains the full
content brief fields (core_angle, key_points, hook_direction, etc.),
so the batch script routes directly to the correct writer's
generate_script() function, validates output, and saves organized
results for downstream publishing.

Usage:
    python Scripts/batch_phase2_content_generation.py

Output:
    Content/generated/phase2-batch-2026-06-28/
        ├── tiktok/          (6 scripts)
        ├── instagram/        (6 scripts)
        ├── pinterest/        (6 scripts)
        ├── reddit/           (6 scripts)
        ├── bluesky/          (6 scripts)
        ├── medium/           (3 scripts)
        └── quora/            (5 scripts)
        └── summary.json      (aggregate results)
"""

import importlib.util
import json
import logging
import os
import sys
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("phase2-batch")

# ── Paths ──────────────────────────────────────────────────────────────────
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "Agents"))

PDE_DIR = (
    BASE
    / "Businesses"
    / "Digital-Products-Business"
    / "Queue"
    / "DAY-001-2026-06-27"
    / "pde"
)
OUTPUT_BASE = BASE / "Content" / "generated" / "phase2-batch-2026-06-28"

# ── Writer Registry ────────────────────────────────────────────────────────
# Maps format-name → (module-path, function, writer-label)

WriterEntry = dict[str, Any]  # { "module": str, "func": Callable, "validate": Callable, "label": str }


def _import_writer(mod_path: str) -> Any:
    """Dynamically import and return a writer agent module."""
    spec = importlib.util.spec_from_file_location("writer", mod_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_writers() -> dict[str, WriterEntry]:
    """Build the format → writer map by importing each agent module once."""
    agents_dir = BASE / "Agents"

    # All four template-based writer agents
    writers: dict[str, tuple[str, str, str, str]] = {
        # format → (rel_agent_path, generate_func, validate_func, label)
        "tiktok_reel":         ("Short-Form-Video-Writer/agent.py", "generate_script", "validate_script", "Short-Form-Video-Writer"),
        "instagram_reel":      ("Short-Form-Video-Writer/agent.py", "generate_script", "validate_script", "Short-Form-Video-Writer"),
        "youtube_short":       ("Short-Form-Video-Writer/agent.py", "generate_script", "validate_script", "Short-Form-Video-Writer"),
        "bluesky_video":       ("Short-Form-Video-Writer/agent.py", "generate_script", "validate_script", "Short-Form-Video-Writer"),
        "instagram_carousel":  ("Carousel-Copy-Writer/agent.py",    "generate_script", "validate_script", "Carousel-Copy-Writer"),
        "linkedin_carousel":   ("Carousel-Copy-Writer/agent.py",    "generate_script", "validate_script", "Carousel-Copy-Writer"),
        "reddit_post":         ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "x_post":              ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "bluesky_text":        ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "threads_post":        ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "linkedin_post":       ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "pinterest_pin":       ("Social-Copy-Writer/agent.py",      "generate_script", "validate_script", "Social-Copy-Writer"),
        "medium_article":      ("Article-Writer/agent.py",          "generate_script", "validate_script", "Article-Writer"),
        "blog_post":           ("Article-Writer/agent.py",          "generate_script", "validate_script", "Article-Writer"),
        "quora_answer":        ("Article-Writer/agent.py",          "generate_script", "validate_script", "Article-Writer"),
    }

    # Cache: import each module file only once
    mod_cache: dict[str, Any] = {}

    result: dict[str, WriterEntry] = {}
    for fmt, (rel_path, gen_name, val_name, label) in writers.items():
        abs_path = str((agents_dir / rel_path).resolve())
        if abs_path not in mod_cache:
            logger.info("Importing %s from %s", label, rel_path)
            mod_cache[abs_path] = _import_writer(abs_path)
        module = mod_cache[abs_path]
        result[fmt] = {
            "module": rel_path,
            "func": getattr(module, gen_name),
            "validate": getattr(module, val_name),
            "label": label,
        }
    return result


# ── PDE Loading ────────────────────────────────────────────────────────────

def load_pde(filepath: Path) -> dict:
    """Load a single PDE JSON file."""
    with open(filepath, encoding="utf-8") as f:
        pde = json.load(f)
    return pde


def ensure_brief_fields(pde: dict) -> dict:
    """Add a brief_id if missing so writers have something to reference."""
    if "brief_id" not in pde or not pde["brief_id"]:
        pde["brief_id"] = str(uuid.uuid4())[:8]
    # Add fields a writer's generate_script() may look for by name
    pde.setdefault("cta_text", pde.get("cta", ""))
    pde.setdefault("references", pde.get("references", []))
    return pde


# ── Writer Dispatch ────────────────────────────────────────────────────────

def generate_for_format(writers: dict[str, WriterEntry],
                         pde: dict, fmt: str) -> dict | None:
    """Route a PDE to the correct writer and return the generated script."""
    entry = writers.get(fmt)
    if not entry:
        logger.error("No writer registered for format '%s'", fmt)
        return None

    try:
        script = entry["func"](pde)
        # Ensure source_brief is set for validator compatibility
        script.setdefault("source_brief", pde.get("brief_id", ""))
        script.setdefault("format", fmt)
        return script
    except Exception as e:
        logger.error("Writer '%s' failed on %s: %s", entry["label"], pde.get("_source"), e)
        return None


def validate_script(writers: dict[str, WriterEntry],
                    script: dict, fmt: str) -> list[str]:
    """Validate a generated script using the writer's own validator."""
    entry = writers.get(fmt)
    if not entry:
        return ["No writer entry for validation"]
    try:
        issues = entry["validate"](script)
        return issues or []
    except Exception as e:
        return [f"Validator error: {e}"]


# ── Saving ─────────────────────────────────────────────────────────────────

def save_script(script: dict, fmt: str, output_dir: Path) -> Path:
    """Save a single script to the platform-organized output directory."""
    platform = script.get("platform", fmt)
    plat_dir = output_dir / platform
    plat_dir.mkdir(parents=True, exist_ok=True)

    brief_id = script.get("brief_id", "unknown")
    content_type = script.get("content_type", "unknown")
    fname = f"{platform}-{content_type}-{brief_id[:8]}.json"
    fpath = plat_dir / fname

    with open(fpath, "w", encoding="utf-8") as f:
        json.dump(script, f, indent=2, default=str)
    return fpath


# ── Summary & Sample ───────────────────────────────────────────────────────

def sample_text(script: dict, max_chars: int = 150) -> str:
    """Return a short excerpt from a script for display."""
    body = script.get("script_body") or script.get("hook") or ""
    if isinstance(body, str) and body:
        return body[:max_chars].replace("\n", " ") + ("..." if len(body) > max_chars else "")
    # Carousel scripts store content in slides
    slides = script.get("slides", [])
    if slides:
        first = slides[0].get("text", "")
        return first[:max_chars].replace("\n", " ") + ("..." if len(first) > max_chars else "")
    return "(no body text)"


# ── Main ───────────────────────────────────────────────────────────────────

def main():
    start_ts = datetime.now(timezone.utc)

    logger.info("=" * 64)
    logger.info("Phase 2 Batch Content Generation")
    logger.info("Source PDEs : %s", PDE_DIR)
    logger.info("Output dir  : %s", OUTPUT_BASE)
    logger.info("=" * 64)

    # 1. Load all PDE files
    if not PDE_DIR.is_dir():
        logger.error("PDE directory not found: %s", PDE_DIR)
        sys.exit(1)

    pde_files = sorted(PDE_DIR.glob("*.json"))
    logger.info("Found %d PDE files", len(pde_files))

    if not pde_files:
        logger.error("No PDE files found in %s", PDE_DIR)
        sys.exit(1)

    # 2. Import writers
    logger.info("Importing writer agents...")
    writers = _load_writers()
    logger.info("Imported %d writer entries covering %d formats",
                len(set(v["label"] for v in writers.values())), len(writers))

    # 3. Process each PDE
    results = defaultdict(list)      # platform → list of result dicts
    total_ok = 0
    total_fail = 0
    total_issues = 0

    for pde_path in pde_files:
        pde = load_pde(pde_path)
        pde = ensure_brief_fields(pde)

        fmt = pde.get("format", "unknown")
        platform = pde.get("platform", "unknown")
        content_type = pde.get("content_type", "unknown")
        topic = pde.get("topic", "(no topic)")
        source = pde.get("_source", pde_path.name)

        logger.info("[%s] %s → %s  (topic: %s)", source, platform, fmt, topic)

        # 4. Route to writer
        script = generate_for_format(writers, pde, fmt)

        if script is None:
            results[platform].append({
                "file": pde_path.name,
                "format": fmt,
                "status": "error",
                "error": "Writer failed to generate script",
            })
            total_fail += 1
            continue

        # 5. Validate
        issues = validate_script(writers, script, fmt)
        if issues:
            script["validation_issues"] = issues
            total_issues += len(issues)
            logger.warning("  ⚠  %d validation issue(s):", len(issues))
            for iss in issues:
                logger.warning("      - %s", iss)

        # 6. Save
        out_path = save_script(script, fmt, OUTPUT_BASE)
        logger.info("  ✓  Saved → %s", out_path)

        results[platform].append({
            "file": pde_path.name,
            "format": fmt,
            "content_type": content_type,
            "status": "ok" if not issues else "ok_with_issues",
            "issues": len(issues),
            "output_path": str(out_path),
            "script_id": script.get("script_id", "unknown"),
            "sample": sample_text(script),
        })
        total_ok += 1

    # 7. Aggregate summary
    elapsed = (datetime.now(timezone.utc) - start_ts).total_seconds()
    summary = {
        "batch_id": f"phase2-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(elapsed, 2),
        "total_pde_files": len(pde_files),
        "total_generated": total_ok,
        "total_failed": total_fail,
        "total_validation_issues": total_issues,
        "platforms": {},
    }

    print("\n" + "=" * 64)
    print(f"  Phase 2 Batch Complete - {total_ok} generated, {total_fail} failed, "
          f"{total_issues} issues in {elapsed:.1f}s")
    print("=" * 64)

    for platform in sorted(results.keys()):
        entries = results[platform]
        ok_count = sum(1 for e in entries if e["status"].startswith("ok"))
        fail_count = sum(1 for e in entries if e["status"] == "error")
        issue_count = sum(e.get("issues", 0) for e in entries)

        summary["platforms"][platform] = {
            "total": len(entries),
            "success": ok_count,
            "failed": fail_count,
            "validation_issues": issue_count,
        }

        print(f"\n  -- {platform.upper()} ({len(entries)} files) --")
        for e in entries:
            marker = "+" if e["status"].startswith("ok") else "-"
            warnings = f" !{e['issues']}" if e.get("issues") else ""
            print(f"    {marker} {e['file']}{warnings}")
            if e.get("sample"):
                print(f"         -> {e['sample'][:100]}...")

    # 8. Save summary
    summary_path = OUTPUT_BASE / "summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)
    print(f"\n  Summary saved: {summary_path}")

    # 9. Print downstream consumption guide
    print()
    print("  -- Downstream Consumption --")
    print(f"  Generated scripts -> {OUTPUT_BASE}")
    print(f"  Summary file      -> {summary_path}")
    print("  Next (Phase 3): Video generation pipeline renders MP4s from")
    print("    tiktok/ and instagram/ scripts using Media-Agent or KIE tools.")
    print("  Next (Phase 4): Publishing routes connect outputs to WoopSocial")
    print("    for scheduled posting on all 7 platforms.\n")

    return summary


if __name__ == "__main__":
    main()
