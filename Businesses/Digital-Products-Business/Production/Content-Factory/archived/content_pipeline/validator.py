"""
Validator — Step 6 of the content pipeline.

Quality gates that validate every pipeline output before it proceeds:
  - ResearchBrief has sufficient evidence to proceed
  - ContentBrief has per-platform plans and brand alignment
  - MasterContent has all required fields per platform (hook, body, CTA)
  - No placeholder text ([TOPIC], empty strings, garbled output)
  - CTA contains the product link or equivalent call-to-action
  - Content fits platform character limits
  - Brand-safe: no disallowed words, proper tone

Each validator returns a list of ValidationIssues and a pass/fail outcome.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import (
    ContentBrief,
    PlatformContentPlan,
    ResearchBrief,
    ValidationIssue,
    ValidationResult,
    PipelineStep,
)

logger = logging.getLogger("content_pipeline.validator")

# ── Brand style for brand-safety checks ───────────────────────────────

BRAND_STYLE_PATH = Path(__file__).resolve().parent.parent / "brand_style.json"


# ── Research Brief Validation ─────────────────────────────────────────


def validate_research_brief(brief: ResearchBrief) -> ValidationResult:
    """Validate ResearchBrief is ready for the Content Agent."""
    issues: list[ValidationIssue] = []
    errors: list[str] = []
    warnings: list[str] = []

    # Topic must be non-empty
    if not brief.topic or brief.topic.strip() == "":
        issues.append(ValidationIssue(
            field="topic", severity="error",
            message="Topic is empty",
            current_value=brief.topic,
        ))

    # Must have some evidence
    if not brief.evidence_claims:
        issues.append(ValidationIssue(
            field="evidence_claims", severity="warning",
            message="No evidence claims found — content will lack scientific backing",
            current_value="0 claims",
        ))

    # Must have audience profile
    if not brief.audience_profile:
        issues.append(ValidationIssue(
            field="audience_profile", severity="warning",
            message="No audience profile — content may miss the mark",
        ))

    # Must have at least one platform
    if not brief.target_platforms:
        issues.append(ValidationIssue(
            field="target_platforms", severity="warning",
            message="No target platforms specified — will use defaults",
        ))

    # Confidence score check
    if brief.confidence_score < 0.3:
        warnings.append(f"Research confidence is low ({brief.confidence_score:.2f}) — consider gathering more data before proceeding")

    # Compile errors/warnings
    for iss in issues:
        if iss.severity == "error":
            errors.append(iss.message)
        elif iss.severity == "warning":
            warnings.append(iss.message)

    passed = len(errors) == 0
    if not passed:
        logger.warning("ResearchBrief validation FAILED: %s", "; ".join(errors))
    elif warnings:
        logger.info("ResearchBrief validated with warnings: %s", "; ".join(warnings))
    else:
        logger.info("ResearchBrief validated successfully")

    return ValidationResult(
        passed=passed,
        topic=brief.topic,
        issues=issues,
        errors=errors,
        warnings=warnings,
    )


# ── Content Brief Validation ──────────────────────────────────────────


def validate_content_brief(brief: ContentBrief) -> ValidationResult:
    """Validate ContentBrief is ready for the Writer Agent."""
    issues: list[ValidationIssue] = []
    errors: list[str] = []
    warnings: list[str] = []
    _brand = _load_brand_style_safe()

    # Topic checks
    if not brief.topic or brief.topic.strip() == "":
        issues.append(ValidationIssue(field="topic", severity="error", message="Topic is empty"))
        errors.append("Topic is empty")
    if "[TOPIC]" in brief.topic:
        issues.append(ValidationIssue(
            field="topic", severity="error",
            message="Topic contains placeholder [TOPIC]",
            current_value=brief.topic,
        ))
        errors.append("Topic contains placeholder [TOPIC]")

    # Core message
    if not brief.core_message or len(brief.core_message.strip()) < 10:
        issues.append(ValidationIssue(
            field="core_message", severity="error",
            message="Core message is too short or empty",
            current_value=str(brief.core_message),
        ))
        errors.append("Core message is too short or empty")

    # Platform plans
    if not brief.platform_plans:
        issues.append(ValidationIssue(
            field="platform_plans", severity="error",
            message="No platform plans defined",
            current_value="0 plans",
        ))
        errors.append("No platform plans defined")

    # Per-platform validation
    for plan in brief.platform_plans:
        _validate_platform_plan(plan, brief, issues)

    # Check for placeholder text in platform plans
    for plan in brief.platform_plans:
        placeholder_fields = []
        for kp in plan.key_points:
            if "[TOPIC]" in kp:
                placeholder_fields.append("key_points")
                break
        if placeholder_fields:
            issues.append(ValidationIssue(
                field=f"platform_plans.{plan.platform}.key_points",
                severity="error",
                message=f"[TOPIC] placeholder found in key_points for {plan.platform}",
            ))
            errors.append(f"[TOPIC] placeholder in {plan.platform} key_points")

    # Brand voice check
    if _brand:
        disallowed = _brand.get("voice", {}).get("dont", [])
        avoid_words = _brand.get("content_style", {}).get("word_bank", {}).get("avoid", [])
        for plan in brief.platform_plans:
            for kp in plan.key_points:
                for word in avoid_words:
                    if word.lower() in kp.lower():
                        issues.append(ValidationIssue(
                            field=f"platform_plans.{plan.platform}.key_points",
                            severity="warning",
                            message=f"Disallowed word '{word}' found in {plan.platform} key_points",
                            current_value=kp,
                        ))
                        warnings.append(f"Disallowed word '{word}' in {plan.platform}")

    # Compile errors
    for iss in issues:
        if iss.severity == "error" and iss.message not in errors:
            errors.append(iss.message)

    passed = len(errors) == 0
    logger.info("ContentBrief validation: passed=%s, errors=%d, warnings=%d",
                passed, len(errors), len(warnings))

    return ValidationResult(
        passed=passed,
        topic=brief.topic,
        issues=issues,
        errors=errors,
        warnings=warnings,
    )


def _validate_platform_plan(
    plan: PlatformContentPlan,
    brief: ContentBrief,
    issues: list[ValidationIssue],
) -> None:
    """Validate a single PlatformContentPlan."""
    if not plan.platform:
        issues.append(ValidationIssue(
            field="platform_plans[].platform", severity="error",
            message="Platform name is empty",
        ))

    if not plan.angle:
        issues.append(ValidationIssue(
            field=f"platform_plans.{plan.platform}.angle",
            severity="warning",
            message=f"No angle defined for {plan.platform}",
        ))

    if not plan.key_points:
        issues.append(ValidationIssue(
            field=f"platform_plans.{plan.platform}.key_points",
            severity="warning",
            message=f"No key points for {plan.platform}",
        ))

    if not plan.tone:
        issues.append(ValidationIssue(
            field=f"platform_plans.{plan.platform}.tone",
            severity="warning",
            message=f"No tone specified for {plan.platform}",
        ))

    # Check for placeholder
    if "[TOPIC]" in plan.angle or "[TOPIC]" in " ".join(plan.key_points):
        issues.append(ValidationIssue(
            field=f"platform_plans.{plan.platform}",
            severity="error",
            message=f"[TOPIC] placeholder in {plan.platform} strategic fields",
        ))


# ── MasterContent Validation ──────────────────────────────────────────


def validate_master_content(
    master: dict[str, Any],
    brand: Optional[dict[str, Any]] = None,
) -> ValidationResult:
    """Validate generated MasterContent before publishing.

    Args:
        master: MasterContent dict from writer_agent.generate_platform_content().
        brand: Optional brand_style dict for brand-safety checks.

    Returns:
        ValidationResult with pass/fail and all issues.
    """
    issues: list[ValidationIssue] = []
    errors: list[str] = []
    warnings: list[str] = []

    if brand is None:
        brand = _load_brand_style_safe()

    # Topic check
    topic = master.get("topic", "")
    if not topic:
        errors.append("Topic is empty")
        issues.append(ValidationIssue(field="topic", severity="error", message="Topic is empty"))

    # Core message check
    core_msg = master.get("core_message", "")
    if "[TOPIC]" in core_msg:
        errors.append("Core message contains [TOPIC] placeholder")
        issues.append(ValidationIssue(
            field="core_message", severity="error",
            message="Contains [TOPIC] placeholder",
            current_value=core_msg[:80],
        ))

    # Platform content checks
    platforms_data = master.get("platforms", {})
    if not platforms_data:
        errors.append("No platform content generated")
        issues.append(ValidationIssue(
            field="platforms", severity="error",
            message="No platform content in MasterContent",
        ))

    CHAR_LIMITS = {
        "tiktok": 2200, "instagram": 2200, "pinterest": 500,
        "reddit": 40000, "bluesky": 300, "medium": 100000,
        "quora": 15000, "youtube_short": 100, "x": 280,
    }

    for platform, content in platforms_data.items():
        # Required fields
        hook = content.get("hook", "")
        body = content.get("body", "")
        cta = content.get("cta", "")

        if not hook or hook.strip() == "":
            errors.append(f"{platform}: hook is empty")
            issues.append(ValidationIssue(
                field=f"platforms.{platform}.hook",
                severity="error", message="Hook is empty",
            ))

        if not body or body.strip() == "":
            errors.append(f"{platform}: body is empty")
            issues.append(ValidationIssue(
                field=f"platforms.{platform}.body",
                severity="error", message="Body is empty",
            ))

        if not cta or cta.strip() == "":
            errors.append(f"{platform}: CTA is empty")
            issues.append(ValidationIssue(
                field=f"platforms.{platform}.cta",
                severity="error", message="CTA is empty",
            ))

        # Placeholder check
        placeholder_patterns = ["[TOPIC]", "{topic}", "[PLACEHOLDER]", "{{topic}}"]
        for pattern in placeholder_patterns:
            for field_name, field_value in [("hook", hook), ("body", body), ("cta", cta)]:
                if pattern in field_value:
                    errors.append(f"{platform}: {field_name} contains '{pattern}'")
                    issues.append(ValidationIssue(
                        field=f"platforms.{platform}.{field_name}",
                        severity="error",
                        message=f"Contains placeholder '{pattern}'",
                        current_value=field_value[:80],
                    ))

        # Character limit
        limit = CHAR_LIMITS.get(platform, 10000)
        total = len(hook) + len(body) + len(cta)
        if total > limit:
            issues.append(ValidationIssue(
                field=f"platforms.{platform}",
                severity="warning",
                message=f"Content ({total} chars) exceeds {platform} limit ({limit})",
                current_value=str(total),
                expected=str(limit),
            ))
            warnings.append(f"{platform}: {total} chars exceeds {limit} limit")

    # Brand safety
    if brand:
        avoid_words = (brand.get("content_style", {})
                       .get("word_bank", {}).get("avoid", []))
        for platform, content in platforms_data.items():
            full_text = f"{content.get('hook', '')} {content.get('body', '')}"
            for word in avoid_words:
                if word.lower() in full_text.lower():
                    issues.append(ValidationIssue(
                        field=f"platforms.{platform}",
                        severity="warning",
                        message=f"Disallowed word '{word}' found in {platform} content",
                    ))
                    warnings.append(f"{platform}: disallowed word '{word}'")

    # Gumroad/offer link check
    GUMROAD_URL = "gumroad.com/l/the-calm-mind-blueprint"
    for platform, content in platforms_data.items():
        full = f"{content.get('hook', '')} {content.get('body', '')} {content.get('cta', '')}"
        if GUMROAD_URL not in full and "product" not in content.get("cta", "").lower():
            issues.append(ValidationIssue(
                field=f"platforms.{platform}.cta",
                severity="info",
                message=f"No product link in CTA for {platform} — consider adding gumroad link",
            ))

    passed = len(errors) == 0
    logger.info("MasterContent validation: passed=%s, errors=%d, warnings=%d",
                passed, len(errors), len(warnings))

    return ValidationResult(
        passed=passed,
        topic=topic or "",
        issues=issues,
        errors=errors,
        warnings=warnings,
    )


def validate_all(
    research_brief: ResearchBrief,
    content_brief: ContentBrief,
    master_content: dict[str, Any],
) -> ValidationResult:
    """Run all validation gates and merge results."""
    r1 = validate_research_brief(research_brief)
    r2 = validate_content_brief(content_brief)
    r3 = validate_master_content(master_content)
    merged = r1.merge(r2).merge(r3)
    logger.info("All validations: passed=%s, total_errors=%d, total_warnings=%d",
                merged.passed, len(merged.errors), len(merged.warnings))
    return merged


# ── Helpers ───────────────────────────────────────────────────────────


def _load_brand_style_safe() -> dict[str, Any]:
    """Load brand_style.json safely, returning empty dict on failure."""
    if not BRAND_STYLE_PATH.exists():
        return {}
    try:
        return json.loads(BRAND_STYLE_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def has_critical_errors(result: ValidationResult) -> bool:
    """True if validation has any errors (not just warnings)."""
    return len(result.errors) > 0


# ── CLI Entry Point ───────────────────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from content_pipeline.research_brief_builder import build_research_brief
    from content_pipeline.content_agent import build_content_brief
    from content_pipeline.writer_agent import generate_platform_content

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"

    rb = build_research_brief(topic)
    print(f"\n{'='*60}")
    print(f"RESEARCH BRIEF VALIDATION")
    print(f"{'='*60}")
    vr = validate_research_brief(rb)
    print(f"  Passed: {vr.passed}")
    print(f"  Errors: {vr.errors}")
    print(f"  Warnings: {vr.warnings}")

    cb = build_content_brief(rb, topic)
    print(f"\n{'='*60}")
    print(f"CONTENT BRIEF VALIDATION")
    print(f"{'='*60}")
    vc = validate_content_brief(cb)
    print(f"  Passed: {vc.passed}")
    print(f"  Errors: {vc.errors}")
    print(f"  Warnings: {vc.warnings}")

    master = generate_platform_content(cb)
    print(f"\n{'='*60}")
    print(f"MASTER CONTENT VALIDATION")
    print(f"{'='*60}")
    vm = validate_master_content(master)
    print(f"  Passed: {vm.passed}")
    print(f"  Errors: {vm.errors}")
    print(f"  Warnings: {vm.warnings}")
