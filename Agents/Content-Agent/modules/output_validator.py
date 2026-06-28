"""
Output Validator — Content Brief Validator + Script Quality Gate + platform rules.

Two validation gates:
  1. Content Brief Validator: validates content_brief.json before routing to writers
  2. Script Quality Gate: validates returned script_draft.json before production routing
"""

import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


# ── Validation Result ──────────────────────────────────────────────────────────

class ValidationResult:
    """Result of a validation check — pass/fail with structured errors."""

    def __init__(self, passed: bool, errors: Optional[list[str]] = None):
        self.passed = passed
        self.errors = errors or []

    def to_dict(self) -> dict:
        return {"passed": self.passed, "errors": self.errors}


# ── Content Brief Validator ────────────────────────────────────────────────────

REQUIRED_BRIEF_FIELDS = [
    "brief_id", "source_pde", "topic", "platform", "format", "content_type",
    "cta", "target_audience", "tone", "brand_voice", "core_angle",
    "key_points", "hook_direction", "visual_notes", "constraints",
]

MIN_KEY_POINTS = 3
MAX_KEY_POINTS = 7


def validate_content_brief(brief: dict) -> ValidationResult:
    """Validate a content_brief.json before routing to writers.

    Checks:
      - Schema completeness (all required fields present)
      - Core angle is clear and specific (not generic)
      - Key points are 3-5 specific items
      - Visual notes are actionable
      - Platform constraints respected
    """
    errors = []

    # 1. Schema completeness
    for field in REQUIRED_BRIEF_FIELDS:
        if field not in brief or brief[field] is None or brief[field] == "":
            errors.append(f"Missing required field: {field}")
        elif isinstance(brief[field], list) and len(brief[field]) == 0 and field != "references":
            errors.append(f"Field '{field}' is empty")

    if errors:
        return ValidationResult(False, errors)

    # 2. Topic validation
    topic = brief.get("topic", "")
    if not topic:
        errors.append("Topic is empty or missing")
    elif topic == "[TOPIC]":
        errors.append("Topic contains the placeholder '[TOPIC]' — real topic was not propagated")

    # 3. Angle clarity
    angle = brief.get("core_angle", "")
    if len(angle) < 20:
        errors.append("Core angle is too short — must be a complete, specific statement")
    if angle.endswith("."):
        pass  # complete sentence
    elif angle == "TO BE DETERMINED":
        errors.append("Core angle not yet determined")
    elif angle == "":
        errors.append("Core angle is empty")

    # 3. Key points
    key_points = brief.get("key_points", [])
    if len(key_points) < MIN_KEY_POINTS:
        errors.append(f"Need {MIN_KEY_POINTS} key points, got {len(key_points)}")
    if len(key_points) > MAX_KEY_POINTS:
        errors.append(f"Max {MAX_KEY_POINTS} key points, got {len(key_points)}")
    for i, kp in enumerate(key_points):
        if len(str(kp)) < 10:
            errors.append(f"Key point {i+1} is too vague: '{kp}'")

    # 4. Visual notes
    visual_notes = brief.get("visual_notes", "")
    if len(visual_notes) < 15:
        errors.append("Visual notes must be actionable — a producer could build from these")

    # 5. Platform constraints
    constraints = brief.get("constraints", {})
    if not constraints:
        errors.append("Missing platform constraints")
    else:
        fmt = brief.get("format", "")
        if "character_limit" not in constraints and fmt not in ("blog_post", "medium_article"):
            errors.append("Missing character_limit in constraints")

    return ValidationResult(len(errors) == 0, errors)


# ── Script Quality Gate ───────────────────────────────────────────────────────

REQUIRED_SCRIPT_FIELDS = [
    "script_id", "source_brief", "platform", "format",
    "script_body", "hook", "cta",
]

PLATFORM_CHAR_LIMITS = {
    "tiktok": 2200,
    "instagram": 2200,
    "x": 280,
    "bluesky": 300,
    "threads": 500,
    "linkedin": 3000,
    "reddit": 40000,
    "medium": 99999,
}


def validate_script_draft(script: dict, brief: Optional[dict] = None) -> ValidationResult:
    """Validate a completed script_draft.json through the Script Quality Gate.

    Checks:
      - Schema compliance (all required fields)
      - Platform constraints (character count, media spec)
      - Visual producibility
      - Claim grounding
      - Hook presence
      - CTA match with brief
      - Format-specific rules
    """
    errors = []

    # 1. Schema compliance
    for field in REQUIRED_SCRIPT_FIELDS:
        if field not in script or script[field] is None or script[field] == "":
            errors.append(f"Missing required field: {field}")

    if errors:
        return ValidationResult(False, errors)

    # 2. Platform constraints
    platform = script.get("platform", "")
    body = script.get("script_body", "")
    char_limit = PLATFORM_CHAR_LIMITS.get(platform, 2200)
    char_count = len(body)
    if char_count > char_limit:
        errors.append(f"Character count {char_count} exceeds platform limit {char_limit}")

    # 3. Visual producibility — only required for visual formats (video, carousel)
    visual_cues = script.get("visual_cues", [])
    fmt = script.get("format", "")
    requires_visual = any(v in fmt for v in ["video", "reel", "short", "carousel"])
    if requires_visual and not visual_cues:
        errors.append("Missing visual_cues — Media/Video agent cannot produce without direction")
    elif requires_visual:
        for i, cue in enumerate(visual_cues):
            desc = cue.get("description", "") if isinstance(cue, dict) else str(cue)
            if len(desc) < 10:
                errors.append(f"Visual cue {i+1} is too vague: '{desc}'")

    # 4. Claim grounding
    references = script.get("references", [])
    claims_without_sources = _detect_unreferenced_claims(body, references)
    if claims_without_sources:
        errors.append(f"Unreferenced claims detected: {claims_without_sources}")

    # 5. Placeholder sentinel check
    for field_name in ("script_body", "hook", "cta"):
        field_val = script.get(field_name, "")
        if "[TOPIC]" in field_val:
            errors.append(f"Field '{field_name}' contains placeholder '[TOPIC]' — topic was not propagated to script")

    # 6. Hook presence
    hook = script.get("hook", "")
    if len(hook) < 15:
        errors.append(f"Hook is too short or missing: '{hook}'")

    # 7. CTA match with brief
    if brief:
        brief_cta = brief.get("cta_text") or brief.get("cta", "")
        script_cta = script.get("cta", "")
        if brief_cta and script_cta and brief_cta.lower() != script_cta.lower():
            errors.append(f"CTA mismatch: brief says '{brief_cta}', script says '{script_cta}'")

    # 8. Estimated duration sanity
    duration = script.get("estimated_duration_seconds", 0)
    fmt = script.get("format", "")
    if "short" in fmt or "reel" in fmt:
        if duration > 60:
            errors.append(f"Short-form video estimated at {duration}s — max 60s")
    elif "youtube_video" in fmt:
        if duration < 60:
            errors.append(f"Long-form video estimated at {duration}s — min 60s")

    return ValidationResult(len(errors) == 0, errors)


def _detect_unreferenced_claims(body: str, references: list) -> list[str]:
    """Simple heuristic detection of claims that lack source references.

    Looks for patterns like "studies show", "research indicates", "X% of people"
    and checks if any reference exists.
    """
    if not references:
        claim_markers = ["according to", "studies show", "research", "percent", "statistics"]
        found = [m for m in claim_markers if m.lower() in body.lower()]
        if found:
            return [f"Claims detected without source references: {', '.join(found)}"]
    return []


def validate_for_production(script: dict, target: str) -> ValidationResult:
    """Validate a script is ready for a specific production agent."""
    errors = []
    fmt = script.get("format", "")

    if target == "Video-Agent":
        if not any(vid in fmt for vid in ["reel", "short", "video", "webinar", "podcast"]):
            errors.append(f"Format '{fmt}' does not appear to be video")
        cues = script.get("visual_cues", [])
        if not cues:
            errors.append("Video scripts require visual_cues for production")

    elif target == "Media-Agent":
        body = script.get("script_body", "")
        if not body:
            errors.append("Media scripts require script_body content")

    return ValidationResult(len(errors) == 0, errors)
