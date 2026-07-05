"""
Orchestrator — Step 8 of the content pipeline.

Chains all 7 prior steps into a single executable pipeline, tracked
by PipelineContext with per-step status, output paths, and failure
recovery. This is the top-level entry point for content production.

Pipeline flow:
  Research (step 1-2) → Validate → Content Brief (step 3) → Validate →
  Writer (step 4-5) → Validate → Media (step 7) → Output

Each step logs its duration, stores its output path in the context,
and marks itself completed or failed. The orchestrator can resume
from the last successful step on failure.
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import (
    ContentBrief,
    MediaGenerationResult,
    PipelineContext,
    PipelineStep,
    ResearchBrief,
    ValidationResult,
)

logger = logging.getLogger("content_pipeline.orchestrator")

# ── Paths ─────────────────────────────────────────────────────────────

CONTENT_POOL_DIR = Path(__file__).resolve().parent.parent / "content_pool"
CONTENT_POOL_DIR.mkdir(parents=True, exist_ok=True)


def run_pipeline(
    topic: str,
    platforms: Optional[list[str]] = None,
    output_dir: Optional[Path] = None,
    use_llm: Optional[bool] = None,
    use_ai_media: Optional[bool] = None,
    skip_validation: bool = False,
    resume_from: Optional[PipelineStep] = None,
) -> PipelineContext:
    """Execute the full content pipeline end-to-end.

    Args:
        topic: Content topic (e.g., "Physiological Sigh Technique").
        platforms: Target platforms. None = auto-detect from research.
        output_dir: Output directory. Defaults to content_pool/.
        use_llm: Use LLM for content generation. None = auto (API key check).
        use_ai_media: Use AI for media generation. None = auto.
        skip_validation: Skip validation gates (for testing).
        resume_from: Resume from this step (skip prior steps).

    Returns:
        PipelineContext with all step statuses, outputs, and timing.
    """
    if output_dir is None:
        output_dir = CONTENT_POOL_DIR

    output_dir.mkdir(parents=True, exist_ok=True)

    ctx = PipelineContext(
        topic=topic,
        started_at=datetime.utcnow().isoformat() + "Z",
        output_dir=str(output_dir),
    )

    # ── Step 1: Research Brief ───────────────────────────────────────
    if resume_from is None or PipelineStep.index_of(resume_from) <= PipelineStep.index_of(PipelineStep.RESEARCH):
        _run_step(ctx, PipelineStep.RESEARCH, "Build Research Brief", _do_research, topic)
    else:
        logger.info("Skipping RESEARCH (resuming from %s)", resume_from.value)

    # ── Validate Research Brief ──────────────────────────────────────
    if not skip_validation and ctx.research_brief:
        _run_step(ctx, PipelineStep.RESEARCH_VALIDATION, "Validate Research Brief",
                  _do_validate_research, ctx, ctx.research_brief)

    # ── Step 2: Content Brief ────────────────────────────────────────
    if resume_from is None or PipelineStep.index_of(resume_from) <= PipelineStep.index_of(PipelineStep.CONTENT_BRIEF):
        _run_step(ctx, PipelineStep.CONTENT_BRIEF, "Build Content Brief",
                  _do_content_brief, topic, platforms)
    else:
        logger.info("Skipping CONTENT_BRIEF (resuming from %s)", resume_from.value)

    # ── Validate Content Brief ───────────────────────────────────────
    if not skip_validation and ctx.content_brief_path:
        _run_step(ctx, PipelineStep.CONTENT_BRIEF_VALIDATION, "Validate Content Brief",
                  _do_validate_content_brief, ctx, ctx.content_brief)

    # ── Step 3: Writer (Platform Content) ────────────────────────────
    if resume_from is None or PipelineStep.index_of(resume_from) <= PipelineStep.index_of(PipelineStep.WRITER):
        _run_step(ctx, PipelineStep.WRITER, "Generate Platform Content",
                  _do_writer, topic, use_llm)
    else:
        logger.info("Skipping WRITER (resuming from %s)", resume_from.value)

    # ── Validate Master Content ──────────────────────────────────────
    if not skip_validation and ctx.master_content:
        _run_step(ctx, PipelineStep.MASTER_VALIDATION, "Validate Master Content",
                  _do_validate_master, ctx, ctx.master_content)

    # ── Step 4: Media Generation ─────────────────────────────────────
    if resume_from is None or PipelineStep.index_of(resume_from) <= PipelineStep.index_of(PipelineStep.MEDIA):
        _run_step(ctx, PipelineStep.MEDIA, "Generate Media Assets",
                  _do_media, topic, use_ai_media)
    else:
        logger.info("Skipping MEDIA (resuming from %s)", resume_from.value)

    # ── Step 5: Publish ──────────────────────────────────────────────
    if resume_from is None or PipelineStep.index_of(resume_from) <= PipelineStep.index_of(PipelineStep.PUBLISHER):
        _run_step(ctx, PipelineStep.PUBLISHER, "Publish to Social Platforms",
                  _do_publish, topic)
    else:
        logger.info("Skipping PUBLISHER (resuming from %s)", resume_from.value)

    # ── Done ─────────────────────────────────────────────────────────
    ctx.completed_at = datetime.utcnow().isoformat() + "Z"
    ctx.all_completed = (
        ctx.steps.get(PipelineStep.RESEARCH.value, {}).get("status") == "completed"
        and ctx.steps.get(PipelineStep.CONTENT_BRIEF.value, {}).get("status") == "completed"
        and ctx.steps.get(PipelineStep.WRITER.value, {}).get("status") == "completed"
        and ctx.steps.get(PipelineStep.MEDIA.value, {}).get("status") in ("completed", "skipped")
        and ctx.steps.get(PipelineStep.PUBLISHER.value, {}).get("status") in ("completed", "skipped")
    )

    _save_context(ctx, output_dir)

    return ctx


# ── Step Implementations ──────────────────────────────────────────────


def _do_research(topic: str) -> tuple[ResearchBrief, str]:
    """Step 1: Build research brief from all available data."""
    from content_pipeline.research_brief_builder import build_research_brief

    rb = build_research_brief(topic)
    path = str(CONTENT_POOL_DIR / f"research-brief-{_slugify(topic)}.json")
    Path(path).write_text(rb.to_json(indent=2), encoding="utf-8")
    logger.info("ResearchBrief saved to %s", path)
    return rb, path


def _do_validate_research(ctx: PipelineContext, rb: ResearchBrief) -> None:
    """Validate research brief output."""
    from content_pipeline.validator import validate_research_brief, has_critical_errors

    result = validate_research_brief(rb)
    _record_validation(ctx, PipelineStep.RESEARCH_VALIDATION.value, result)
    if has_critical_errors(result):
        logger.error("Research validation FAILED: %s", "; ".join(result.errors))
        ctx.add_error(PipelineStep.RESEARCH_VALIDATION, result.to_dict())
    else:
        logger.info("Research validation passed (warnings: %d)", len(result.warnings))
        ctx.steps[PipelineStep.RESEARCH_VALIDATION.value]["status"] = "completed"


def _do_content_brief(topic: str, platforms: Optional[list[str]]) -> tuple[ContentBrief, str]:
    """Step 2: Build content brief from research + brand."""
    from content_pipeline.content_agent import build_content_brief

    # Load the research brief
    rb = _load_research_brief(topic)
    cb = build_content_brief(rb, topic, platforms=platforms)
    path = str(CONTENT_POOL_DIR / f"content-brief-{_slugify(topic)}.json")
    Path(path).write_text(cb.to_json(indent=2), encoding="utf-8")
    logger.info("ContentBrief saved to %s", path)
    return cb, path


def _do_validate_content_brief(ctx: PipelineContext, cb: ContentBrief) -> None:
    """Validate content brief output."""
    from content_pipeline.validator import validate_content_brief, has_critical_errors

    result = validate_content_brief(cb)
    _record_validation(ctx, PipelineStep.CONTENT_BRIEF_VALIDATION.value, result)
    if has_critical_errors(result):
        logger.error("Content brief validation FAILED: %s", "; ".join(result.errors))
        ctx.add_error(PipelineStep.CONTENT_BRIEF_VALIDATION, result.to_dict())
    else:
        logger.info("Content brief validation passed (warnings: %d)", len(result.warnings))
        ctx.steps[PipelineStep.CONTENT_BRIEF_VALIDATION.value]["status"] = "completed"


def _do_writer(topic: str, use_llm: Optional[bool]) -> tuple[dict[str, Any], str]:
    """Step 3: Generate platform-specific content."""
    from content_pipeline.writer_agent import generate_platform_content, save_master_content

    cb = _load_content_brief(topic)
    master = generate_platform_content(cb, use_llm=use_llm)
    path = str(save_master_content(master, CONTENT_POOL_DIR))
    logger.info("MasterContent saved to %s", path)
    return master, path


def _do_validate_master(ctx: PipelineContext, master: dict[str, Any]) -> None:
    """Validate master content output."""
    from content_pipeline.validator import validate_master_content, has_critical_errors

    brand = _load_brand_style()
    result = validate_master_content(master, brand=brand)
    _record_validation(ctx, PipelineStep.MASTER_VALIDATION.value, result)
    if has_critical_errors(result):
        logger.error("Master content validation FAILED: %s", "; ".join(result.errors))
        ctx.add_error(PipelineStep.MASTER_VALIDATION, result.to_dict())
    else:
        logger.info("Master content validation passed (warnings: %d)", len(result.warnings))
        ctx.steps[PipelineStep.MASTER_VALIDATION.value]["status"] = "completed"


def _do_media(topic: str, use_ai: Optional[bool]) -> tuple[dict[str, list[MediaGenerationResult]], str]:
    """Step 4: Generate media assets."""
    from content_pipeline.media_agent import generate_media, save_media_results

    master = _load_master_content(topic)
    if not master:
        logger.error("No master content found for topic '%s'", topic)
        return {}, str(CONTENT_POOL_DIR / "media-results-empty.json")

    brand = _load_brand_style()
    results = generate_media(master, use_ai=use_ai, brand=brand)

    media_dir = CONTENT_POOL_DIR / "media"
    path = save_media_results(results, media_dir)
    logger.info("Media results saved to %s", path)
    return results, path


def _do_publish(topic: str) -> tuple[dict[str, Any], str]:
    """Step 5: Publish platform content via content_package Publisher.

    Bridges content_pipeline dict-based output to content_package typed
    system: loads MasterContent → ContentEngine.derive_all() →
    Publisher.publish_all().
    """
    from content_pipeline.validator import validate_master_content, has_critical_errors

    master = _load_master_content(topic)
    if not master:
        logger.warning("No master content found for topic '%s' — skipping publish", topic)
        return {"status": "skipped", "reason": "no_master_content"}, ""

    brand = _load_brand_style()

    # Validate before publishing
    result = validate_master_content(master, brand=brand)
    if has_critical_errors(result):
        logger.error("Master content validation FAILED — not publishing: %s",
                     "; ".join(result.errors))
        return {"status": "skipped", "reason": "validation_failed", "errors": result.errors}, ""

    try:
        from content_package import MasterContent as PackageMasterContent
        from content_package import ContentEngine, Publisher, PublishResult

        # Bridge: convert dict MasterContent → content_package MasterContent
        # writer_agent produces: platforms={"tiktok": {"hook":..., "body":..., "cta":..., ...}}
        # PackageMasterContent expects: hooks={"tiktok": "..."}, body_copy={"tiktok": "..."}, etc.
        platforms = master.get("platforms", {})
        package_master = PackageMasterContent(
            topic=master.get("topic", topic),
            core_message=master.get("core_message", ""),
            target_emotion="calm",
            hooks={p: d.get("hook", "") for p, d in platforms.items()},
            body_copy={p: d.get("body", "") for p, d in platforms.items()},
            cta={p: d.get("cta", "") for p, d in platforms.items()},
            seo_title=next(iter(platforms.values()), {}).get("seo_title", ""),
            hashtags=list({
                t for d in platforms.values() for t in d.get("hashtags", [])
            }),
            created_at=master.get("generated_at", ""),
            generated_by="ContentPipeline",
        )

        # Derive platform packages
        engine = ContentEngine()
        packages = engine.derive_all(package_master)
        logger.info("ContentEngine derived %d platform packages", len(packages))

        # Publish via Publisher (uses adapters: Console, WoopSocial, etc.)
        publisher = Publisher()
        results: list[PublishResult] = publisher.publish_all(packages)

        # Summarize
        published = [r for r in results if r.status in ("success", "mock")]
        failed = [r for r in results if r.status == "failed"]
        summary = {
            "status": "completed",
            "total_packages": len(packages),
            "published": len(published),
            "failed": len(failed),
            "results": [r.to_dict() for r in results],
        }
        logger.info("Published %d / %d packages", len(published), len(packages))
        if failed:
            logger.warning("Failed publishes: %s", "; ".join(
                f"{r.platform}: {r.error}" for r in failed))

        return summary, str(CONTENT_POOL_DIR / "publish-summary.json")

    except ImportError as exc:
        logger.error("content_package not available: %s", exc)
        return {"status": "skipped", "reason": f"content_package_import_error: {exc}"}, ""
    except Exception as exc:
        logger.error("Publish failed: %s", exc)
        return {"status": "failed", "reason": str(exc)}, ""


# ── Helpers ───────────────────────────────────────────────────────────


def _run_step(
    ctx: PipelineContext,
    step: PipelineStep,
    label: str,
    fn: callable,
    *args,
) -> None:
    """Execute a pipeline step with timing and error handling."""
    step_key = step.value
    start = time.time()
    logger.info("=== Step: %s ===", label)

    step_record = {
        "label": label,
        "step": step_key,
        "status": "running",
        "started_at": datetime.utcnow().isoformat() + "Z",
    }
    ctx.steps[step_key] = step_record

    try:
        result = fn(*args)

        # Unpack tuple returns (value, path) or single value
        if isinstance(result, tuple) and len(result) == 2:
            value, output_path = result
            step_record["output_path"] = output_path
            ctx.output_paths[step_key] = output_path

            # Store in context based on step type
            _store_in_ctx(ctx, step_key, value, output_path)
        else:
            value = result
            _store_in_ctx(ctx, step_key, value, None)

        elapsed = time.time() - start
        step_record["status"] = "completed"
        step_record["elapsed_seconds"] = round(elapsed, 2)
        logger.info("✓ %s completed in %.2fs", label, elapsed)

    except Exception as exc:
        elapsed = time.time() - start
        step_record["status"] = "failed"
        step_record["error"] = str(exc)
        step_record["elapsed_seconds"] = round(elapsed, 2)
        ctx.errors[step_key] = str(exc)
        logger.error("✗ %s FAILED after %.2fs: %s", label, elapsed, exc)


def _store_in_ctx(
    ctx: PipelineContext,
    step_key: str,
    value: Any,
    output_path: Optional[str],
) -> None:
    """Store step output in the PipelineContext by step type."""
    if step_key == PipelineStep.RESEARCH.value and isinstance(value, ResearchBrief):
        ctx.research_brief = value
        ctx.research_path = output_path
    elif step_key == PipelineStep.CONTENT_BRIEF.value and isinstance(value, ContentBrief):
        ctx.content_brief = value
        ctx.content_brief_path = output_path
    elif step_key == PipelineStep.WRITER.value and isinstance(value, dict):
        ctx.master_content = value
        ctx.master_content_path = output_path
    elif step_key == PipelineStep.MEDIA.value and isinstance(value, dict):
        ctx.media_results = value
        ctx.media_results_path = output_path
    elif step_key == PipelineStep.PUBLISHER.value and isinstance(value, dict):
        ctx.publish_results = value
        ctx.packages_count = value.get("total_packages", 0)
        ctx.published_count = value.get("published", 0)
        ctx.failed_count = value.get("failed", 0)


def _record_validation(ctx: PipelineContext, step_key: str, result: ValidationResult) -> None:
    """Record validation result in context."""
    ctx.validation_results[step_key] = result.to_dict()
    if result.warnings:
        ctx.steps[step_key]["warnings"] = result.warnings
    if result.errors:
        ctx.steps[step_key]["errors"] = result.errors


def _load_research_brief(topic: str) -> ResearchBrief:
    """Load existing ResearchBrief from content_pool or build fresh."""
    fname = CONTENT_POOL_DIR / f"research-brief-{_slugify(topic)}.json"
    if fname.exists():
        from content_pipeline.schema import ResearchBrief
        return ResearchBrief.from_json(fname)
    from content_pipeline.research_brief_builder import build_research_brief
    return build_research_brief(topic)


def _load_content_brief(topic: str) -> ContentBrief:
    """Load existing ContentBrief from content_pool or build fresh."""
    fname = CONTENT_POOL_DIR / f"content-brief-{_slugify(topic)}.json"
    if fname.exists():
        from content_pipeline.schema import ContentBrief
        return ContentBrief.from_json(fname)
    from content_pipeline.content_agent import build_content_brief
    rb = _load_research_brief(topic)
    return build_content_brief(rb, topic)


def _load_master_content(topic: str) -> Optional[dict[str, Any]]:
    """Load existing MasterContent from content_pool."""
    fname = CONTENT_POOL_DIR / f"master-content-{_slugify(topic)}.json"
    if fname.exists():
        return json.loads(fname.read_text(encoding="utf-8"))
    # Also try the writer's naming pattern
    for f in CONTENT_POOL_DIR.glob(f"master-content-{_slugify(topic)[:40]}*.json"):
        return json.loads(f.read_text(encoding="utf-8"))
    return None


def _load_brand_style() -> dict[str, Any]:
    """Load brand_style.json safely."""
    path = Path(__file__).resolve().parent.parent / "brand_style.json"
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _slugify(text: str) -> str:
    """Convert text to a filesystem-safe slug."""
    return text.lower().replace(" ", "-").replace("/", "-")[:50]


def _save_context(ctx: PipelineContext, output_dir: Path) -> None:
    """Save the pipeline context as a run report."""
    ctx_path = output_dir / "pipeline-run-report.json"
    try:
        report = {
            "topic": ctx.topic,
            "started_at": ctx.started_at,
            "completed_at": ctx.completed_at,
            "all_completed": ctx.all_completed,
            "output_dir": ctx.output_dir,
            "steps": ctx.steps,
            "output_paths": ctx.output_paths,
            "errors": ctx.errors,
            "validation_results": ctx.validation_results,
        }
        ctx_path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        logger.info("Pipeline run report saved to %s", ctx_path)
    except Exception as exc:
        logger.warning("Failed to save pipeline report: %s", exc)


def print_summary(ctx: PipelineContext) -> None:
    """Print a human-readable pipeline summary."""
    passed = 0
    failed = 0
    skipped = 0

    print(f"\n{'='*60}")
    print(f"PIPELINE RUN SUMMARY")
    print(f"{'='*60}")
    print(f"Topic:        {ctx.topic}")
    print(f"Started:      {ctx.started_at}")
    print(f"Completed:    {ctx.completed_at or 'N/A'}")
    print(f"All done:     {'✅' if ctx.all_completed else '❌'}")
    print(f"\nSteps:")

    for step_key, record in sorted(ctx.steps.items(), key=lambda x: x[0]):
        status = record.get("status", "unknown")
        label = record.get("label", step_key)
        elapsed = record.get("elapsed_seconds")
        time_str = f" ({elapsed:.2f}s)" if elapsed else ""
        errors = record.get("errors", [])

        if status == "completed":
            print(f"  ✅ {label}{time_str}")
            passed += 1
        elif status == "failed":
            print(f"  ❌ {label}{time_str}")
            if record.get("error"):
                print(f"     Error: {record['error']}")
            failed += 1
        else:
            print(f"  ⏭️  {label}")
            skipped += 1

    if ctx.errors:
        print(f"\nErrors ({len(ctx.errors)}):")
        for step_key, error in ctx.errors.items():
            print(f"  [{step_key}] {error[:200]}")

    print(f"\n{'='*60}")
    print(f"Passed: {passed}  |  Failed: {failed}  |  Skipped: {skipped}")
    print(f"{'='*60}")


# ── CLI Entry Point ───────────────────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    import argparse

    parser = argparse.ArgumentParser(description="Content Pipeline Orchestrator")
    parser.add_argument("topic", nargs="?", default="Physiological Sigh Technique",
                        help="Content topic")
    parser.add_argument("--platforms", nargs="*", default=None,
                        help="Target platforms (default: auto-detect)")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="Output directory (default: content_pool/)")
    parser.add_argument("--use-llm", action="store_true", default=None,
                        help="Use LLM for content generation")
    parser.add_argument("--no-llm", action="store_false", dest="use_llm",
                        help="Skip LLM, use template fallback")
    parser.add_argument("--use-ai-media", action="store_true", default=None,
                        help="Use AI for media generation")
    parser.add_argument("--skip-validation", action="store_true",
                        help="Skip validation gates")
    parser.add_argument("--resume-from", type=str, default=None,
                        help="Resume from step (research, content_brief, writer, media)")

    args = parser.parse_args()

    # Resolve resume step
    resume_step = None
    if args.resume_from:
        step_map = {
            "research": PipelineStep.RESEARCH,
            "content_brief": PipelineStep.CONTENT_BRIEF,
            "writer": PipelineStep.WRITER,
            "media": PipelineStep.MEDIA,
            "publisher": PipelineStep.PUBLISHER,
        }
        resume_step = step_map.get(args.resume_from.lower())

    ctx = run_pipeline(
        topic=args.topic,
        platforms=args.platforms,
        output_dir=args.output_dir,
        use_llm=args.use_llm,
        use_ai_media=args.use_ai_media,
        skip_validation=args.skip_validation,
        resume_from=resume_step,
    )

    print_summary(ctx)
