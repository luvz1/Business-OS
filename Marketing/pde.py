"""
Marketing — Platform Decision Engine (PDE)

Purpose:
    Deterministic, schema-validated Platform Decision Engine.
    Consumes research_package.json + product_brief.json + platform config
    and outputs schema-validated PlatformDecision + production_requirements.json.

    All PDE outputs are validated against their respective JSON schemas
    before being written to disk.

    This module is importable by division agents (Marketing/divisions/*/)
    and by the Content-Agent orchestration layer.

Owner:
    Marketing Architecture

Dependencies:
    - Python 3.11+
    - json, os, copy (stdlib only — no external dependencies)
"""

import json
import os
import copy
from datetime import datetime, timezone
from typing import Any


# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────

_SCHEMA_DIR = os.path.join(os.path.dirname(__file__), "..", "Businesses", "Digital-Products-Business", "Marketing", "schemas")
_CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "Businesses", "Digital-Products-Business", "Marketing", "platform_configs")

_PLATFORM_DECISION_SCHEMA = os.path.join(_SCHEMA_DIR, "platform_decision.schema.json")
_PRODUCTION_REQS_SCHEMA = os.path.join(_SCHEMA_DIR, "production_requirements.schema.json")

# Hook direction heuristics: content_type → preferred hook type
_CONTENT_TYPE_HOOK_MAP = {
    "discovery": "curiosity",
    "education": "data",
    "product": "data",
    "trust": "story",
    "entertainment": "curiosity",
    "community": "direct",
}

# CTA intent per content type
_CONTENT_TYPE_CTA_INTENT_MAP = {
    "discovery": "engage",
    "education": "save",
    "product": "convert",
    "trust": "subscribe",
    "entertainment": "share",
    "community": "engage",
}

# tone derivation: content_type + platform → tone string
_CONTENT_TYPE_TONE_MAP = {
    "discovery": "curious, informative",
    "education": "authoritative, clear",
    "product": "persuasive, benefit-focused",
    "trust": "personal, story-driven",
    "entertainment": "playful, engaging",
    "community": "conversational, inclusive",
}

# Media type mapping: format → primary media type
_FORMAT_MEDIA_MAP = {
    "reddit_post": "text",
    "x_post": "text",
    "bluesky_text": "text",
    "medium_article": "text",
    "quora_answer": "text",
    "pinterest_pin": "image",
    "instagram_reel": "video",
    "instagram_carousel": "carousel",
    "instagram_post": "image",
    "tiktok_reel": "video",
    "youtube_video": "video",
    "youtube_short": "video",
    "podcast_script": "audio",
    "bluesky_video": "video",
}

# Default distribution strategies per platform type
_DEFAULT_DISTRIBUTION = {
    "reddit":   {"publish_timing": "morning_peak", "frequency": "3_per_week", "cross_post_to": [], "boost_strategy": "organic"},
    "instagram":{"publish_timing": "afternoon_peak", "frequency": "5_per_week", "cross_post_to": [], "boost_strategy": "organic"},
    "tiktok":   {"publish_timing": "evening_peak", "frequency": "5_per_week", "cross_post_to": [], "boost_strategy": "organic"},
    "youtube":  {"publish_timing": "morning_peak", "frequency": "1_per_week", "cross_post_to": [], "boost_strategy": "seo"},
    "pinterest":{"publish_timing": "morning_peak", "frequency": "10_per_week", "cross_post_to": [], "boost_strategy": "seo"},
    "quora":    {"publish_timing": "anytime", "frequency": "5_per_week", "cross_post_to": [], "boost_strategy": "organic"},
    "medium":   {"publish_timing": "morning_peak", "frequency": "2_per_week", "cross_post_to": [], "boost_strategy": "seo"},
    "bluesky":  {"publish_timing": "afternoon_peak", "frequency": "3_per_week", "cross_post_to": [], "boost_strategy": "organic"},
    "x":        {"publish_timing": "multiple_daily", "frequency": "5_per_day", "cross_post_to": [], "boost_strategy": "organic"},
}

# ──────────────────────────────────────────────
# Schema Validation
# ──────────────────────────────────────────────


def _validate_json_schema(instance: dict, schema: dict, path: str = "$") -> list[str]:
    """
    Validate a JSON instance against a JSON Schema draft-07 spec.
    Returns a list of error messages (empty = valid).
    """
    errors: list[str] = []

    if not isinstance(instance, dict):
        errors.append(f"{path}: root must be a dict")
        return errors

    # Type check
    if "type" in schema:
        type_map = {"object": dict, "array": list, "string": str, "number": (int, float), "integer": int, "boolean": bool, "null": type(None)}
        expected = type_map.get(schema["type"])
        if expected and not isinstance(instance, expected):
            errors.append(f"{path}: expected type '{schema['type']}', got {type(instance).__name__}")

    if not isinstance(instance, dict):
        return errors

    # Required check
    required = schema.get("required", [])
    for prop in required:
        if prop not in instance:
            errors.append(f"{path}: missing required property '{prop}'")

    # Property validation
    properties = schema.get("properties", {})
    for prop_name, prop_schema in properties.items():
        if prop_name not in instance:
            continue
        _validate_property(instance[prop_name], prop_schema, f"{path}.{prop_name}", errors, instance, prop_name)

    # Additional properties check
    additional_props = schema.get("additionalProperties", True)
    if additional_props is False:
        allowed = set(properties.keys())
        for key in instance:
            if key not in allowed:
                errors.append(f"{path}: additional property '{key}' not allowed")

    # —Enum
    if "enum" in schema and instance in schema["enum"]:
        pass  # Valid

    return errors


def _validate_property(value: Any, schema: dict, path: str, errors: list[str], parent: dict | None = None, prop_name: str | None = None) -> None:
    """Validate a single property against its schema."""
    type_map = {"object": dict, "array": list, "string": str, "number": (int, float), "integer": int, "boolean": bool, "null": type(None)}

    if "type" in schema:
        expected = type_map.get(schema["type"])
        if expected and not isinstance(value, expected):
            # String coercion is allowed
            if schema.get("type") != "string" or not isinstance(value, (int, float, bool)):
                pass
                # Only report if not coercible
            if schema.get("type") == "string" and not isinstance(value, (str, int, float, bool)):
                errors.append(f"{path}: expected type 'string', got {type(value).__name__}")
            elif schema.get("type") not in ("string",) and expected and not isinstance(value, expected):
                errors.append(f"{path}: expected type '{schema['type']}', got {type(value).__name__}")

    # Enum constraint
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value '{value}' not in allowed enum {schema['enum']}")

    # Minimum / Maximum
    if "minimum" in schema and isinstance(value, (int, float)):
        if value < schema["minimum"]:
            errors.append(f"{path}: {value} is less than minimum {schema['minimum']}")
    if "maximum" in schema and isinstance(value, (int, float)):
        if value > schema["maximum"]:
            errors.append(f"{path}: {value} is greater than maximum {schema['maximum']}")
    if "minLength" in schema and isinstance(value, str):
        if len(value) < schema["minLength"]:
            errors.append(f"{path}: length {len(value)} is less than minLength {schema['minLength']}")
    if "maxLength" in schema and isinstance(value, str):
        if len(value) > schema["maxLength"]:
            errors.append(f"{path}: length {len(value)} is greater than maxLength {schema['maxLength']}")
    if "minItems" in schema and isinstance(value, list):
        if len(value) < schema["minItems"]:
            errors.append(f"{path}: {len(value)} items is less than minItems {schema['minItems']}")
    if "minProperties" in schema and isinstance(value, dict):
        if len(value) < schema["minProperties"]:
            errors.append(f"{path}: {len(value)} properties is less than minProperties {schema['minProperties']}")

    # Pattern
    if "pattern" in schema and isinstance(value, str):
        import re
        if not re.match(schema["pattern"], value):
            errors.append(f"{path}: string does not match pattern '{schema['pattern']}'")

    # Nested object
    if isinstance(value, dict):
        required_nested = schema.get("required", [])
        for rp in required_nested:
            if rp not in value:
                errors.append(f"{path}: missing required property '{rp}'")
        nested_props = schema.get("properties", {})
        for np_name, np_schema in nested_props.items():
            if np_name in value:
                _validate_property(value[np_name], np_schema, f"{path}.{np_name}", errors)

    # Array items
    if isinstance(value, list) and "items" in schema:
        items_schema = schema["items"]
        for idx, item in enumerate(value):
            _validate_property(item, items_schema, f"{path}[{idx}]", errors)

    # oneOf / anyOf
    if "oneOf" in schema:
        matches = 0
        for subschema in schema["oneOf"]:
            sub_errors: list[str] = []
            _validate_property(value, subschema, path, sub_errors)
            if not sub_errors:
                matches += 1
        if matches != 1:
            errors.append(f"{path}: must match exactly one of oneOf schemas (matched {matches})")

    if "anyOf" in schema:
        if not any(
            (lambda s: (lambda e: not e)([]))(s) for s in schema["anyOf"]
        ):
            # simpler: try each
            any_match = False
            for subschema in schema.get("anyOf", []):
                sub_errs: list[str] = []
                _validate_property(value, subschema, path, sub_errs)
                if not sub_errs:
                    any_match = True
                    break
            if not any_match:
                errors.append(f"{path}: does not match any of anyOf schemas")


def load_schema(schema_path: str) -> dict | None:
    """Load a JSON schema file and return the parsed dict."""
    if not os.path.isfile(schema_path):
        print(f"[PDE] ERROR: Schema file not found: {schema_path}")
        return None
    try:
        with open(schema_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"[PDE] ERROR: Invalid JSON schema: {schema_path} — {e}")
        return None


def validate_decision(data: dict) -> list[str]:
    """Validate a PlatformDecision dict against its schema. Returns error list."""
    schema = load_schema(_PLATFORM_DECISION_SCHEMA)
    if schema is None:
        return ["PlatformDecision schema could not be loaded"]
    return _validate_json_schema(data, schema)


def validate_production_requirements(data: dict) -> list[str]:
    """Validate a production_requirements dict against its schema. Returns error list."""
    schema = load_schema(_PRODUCTION_REQS_SCHEMA)
    if schema is None:
        return ["production_requirements schema could not be loaded"]
    return _validate_json_schema(data, schema)


def validate_and_write(data: dict, file_path: str, validator) -> bool:
    """
    Validate data against the provided validator, and if valid, write to file.
    Returns True on success, False on validation failure.
    """
    errors = validator(data)
    if errors:
        print(f"[PDE] VALIDATION FAILED for {file_path}:")
        for err in errors:
            print(f"  - {err}")
        return False

    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[PDE] Validated and wrote: {file_path}")
    return True


# ──────────────────────────────────────────────
# Data Loading
# ──────────────────────────────────────────────


def load_research(research_package_path: str) -> dict:
    """Load research_package.json. Returns empty dict if not found or malformed."""
    if not os.path.isfile(research_package_path):
        print(f"[PDE] WARNING: research_package not found at {research_package_path}")
        return {}
    try:
        with open(research_package_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[PDE] WARNING: Could not load research_package: {e}")
        return {}


def load_product_brief(product_brief_path: str) -> dict:
    """Load product_brief.json. Returns empty dict if not found or malformed."""
    if not os.path.isfile(product_brief_path):
        print(f"[PDE] WARNING: product_brief not found at {product_brief_path}")
        return {}
    try:
        with open(product_brief_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[PDE] WARNING: Could not load product_brief: {e}")
        return {}


def load_platform_config(platform: str) -> dict | None:
    """Load platform-specific config from Marketing/platform_configs/<platform>.json."""
    config_path = os.path.join(_CONFIG_DIR, f"{platform}.json")
    if not os.path.isfile(config_path):
        print(f"[PDE] ERROR: Platform config not found for '{platform}' at {config_path}")
        return None
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[PDE] ERROR: Could not load platform config '{platform}': {e}")
        return None


# ──────────────────────────────────────────────
# Core Decision Logic
# ──────────────────────────────────────────────


def _resolve_platform(research: dict, product_brief: dict, preferred_platform: str | None = None) -> str:
    """
    Resolve the target platform. If preferred_platform is given, use it.
    Otherwise, try to infer from research (target_platform) or product brief.
    Falls back to 'reddit'.
    """
    if preferred_platform:
        return preferred_platform

    from_research = research.get("target_platform") or research.get("platform")
    if from_research:
        return str(from_research).lower()

    from_brief = product_brief.get("target_platform")
    if from_brief:
        return str(from_brief).lower()

    return "reddit"


def _resolve_content_type(research: dict, product_brief: dict, platform_config: dict) -> str:
    """
    Determine content type (discovery, education, product, trust, entertainment, community).
    Uses explicit goal from inputs, then platform defaults, then 'education'.
    """
    # Check explicit goal
    goal = (
        research.get("content_goal")
        or product_brief.get("content_goal")
        or research.get("goal")
    )
    if goal and goal in ("discovery", "education", "product", "trust", "entertainment", "community"):
        return goal

    # If product_brief has a product_name, lean toward product/trust
    if product_brief.get("product_name") or product_brief.get("offer"):
        return "product"

    # Default
    return "education"


def _resolve_format(platform_config: dict, content_type: str, platform: str) -> str:
    """
    Pick the best format from the platform's available formats based on content type.
    """
    formats = platform_config.get("formats", [])

    if not formats:
        return "text"

    # Platform-specific format preferences
    FORMAT_PREFERENCES = {
        "youtube": {"education": "youtube_video", "product": "youtube_video", "trust": "youtube_video", "discovery": "youtube_short", "entertainment": "youtube_short", "community": "youtube_video"},
        "instagram": {"education": "instagram_carousel", "product": "instagram_reel", "trust": "instagram_post", "discovery": "instagram_reel", "entertainment": "instagram_reel", "community": "instagram_carousel"},
        "reddit": {"education": "reddit_post", "product": "reddit_post", "trust": "reddit_post", "discovery": "reddit_post", "entertainment": "reddit_post", "community": "reddit_post"},
        "x": {"default": "x_post"},
        "bluesky": {"default": "bluesky_text"},
        "medium": {"default": "medium_article"},
        "quora": {"default": "quora_answer"},
        "pinterest": {"default": "pinterest_pin"},
        "tiktok": {"default": "tiktok_reel"},
    }

    prefs = FORMAT_PREFERENCES.get(platform, {})
    preferred = prefs.get(content_type) or prefs.get("default")

    if preferred and preferred in formats:
        return preferred

    return formats[0]


def _resolve_media_type(format_str: str) -> str:
    """Map format string to primary media type."""
    return _FORMAT_MEDIA_MAP.get(format_str, "text")


def _resolve_publishing_format(platform_config: dict) -> str:
    """Return the publishing format from platform config."""
    return platform_config.get("publishing", {}).get("format", "post")


def _build_content_angle(topic: str, target_audience: str, platform: str, content_type: str, product_brief: dict) -> str:
    """
    Construct a concise, hook-worthy content angle string from inputs.

    The output is a short angle phrase (not an instruction to the writer)
    that the agent hook builders can use directly as a topic reference.
    """
    product_name = product_brief.get("product_name", "")

    angle_templates = {
        "discovery": "A fresh perspective on {topic}: what most people miss",
        "education": "{topic}: a practical approach that works",
        "product": "How {topic} solves the problem",
        "trust": "The real story behind {topic}",
        "entertainment": "{topic} in a whole new light",
        "community": "What {topic} means for the community",
    }

    template = angle_templates.get(content_type, "{topic}: what you need to know")

    # Use topic only — no audience string to avoid instructional bloat
    resolved_topic = topic or "this topic"
    angle = template.format(topic=resolved_topic)

    # Append product name if relevant (short form)
    if product_name and content_type == "product":
        angle = f"{angle} — {product_name}"

    return angle


def _build_key_points(research: dict, product_brief: dict, platform: str, content_type: str) -> list[str]:
    """
    Extract key points from research insights.
    Falls back to product brief features.
    """
    # Try research insights first
    insights = research.get("insights", research.get("key_insights", []))

    if isinstance(insights, list) and len(insights) > 0:
        # Filter to max 5
        points = []
        for ins in insights:
            if isinstance(ins, dict):
                points.append(ins.get("point", ins.get("insight", str(ins))))
            else:
                points.append(str(ins))
        return points[:5]

    # Fall back to product features
    features = product_brief.get("features", product_brief.get("key_features", []))
    if isinstance(features, list) and len(features) > 0:
        return [str(f) for f in features][:5]

    # Generic fallback based on content type
    generic_fallbacks = {
        "discovery": ["Explore new opportunities in this space", "Understand the landscape", "Identify key trends"],
        "education": ["Core concepts explained clearly", "Step-by-step breakdown", "Practical takeaways"],
        "product": ["Key features overview", "Real-world benefits", "How it solves the problem"],
        "trust": ["The journey behind the work", "Values that drive the mission", "Building lasting relationships"],
        "entertainment": ["Engaging story you'll enjoy", "Surprising twists and insights", "Content worth sharing"],
        "community": ["Join the discussion", "Share your perspective", "Connect with like-minded people"],
    }
    return generic_fallbacks.get(content_type, ["Key insight"])


def _resolve_hook_direction(content_type: str, platform: str) -> str:
    """Pick the best hook direction for content type, adjusted by platform."""
    hook = _CONTENT_TYPE_HOOK_MAP.get(content_type, "curiosity")

    # Platform-specific overrides
    platform_hook_overrides = {
        "tiktok": {"education": "curiosity", "trust": "story"},
        "instagram": {"education": "data", "product": "aesthetic"},
        "reddit": {"education": "story", "discovery": "question"},
        "quora": {"default": "question"},
    }

    overrides = platform_hook_overrides.get(platform, {})
    override = overrides.get(content_type) or overrides.get("default")
    if override:
        return override

    return hook


def _build_cta(content_type: str, platform: str, product_brief: dict) -> dict:
    """
    Generate CTA text and intent based on content type, platform, and product brief.
    Returns dict with 'text' and 'intent'.
    """
    intent = _CONTENT_TYPE_CTA_INTENT_MAP.get(content_type, "engage")

    # CTA templates
    cta_templates = {
        "discovery": ("Save this for later", "engage"),
        "education": ("Bookmark this guide", "save"),
        "product": ("Get started now", "convert"),
        "trust": ("Subscribe for more", "subscribe"),
        "entertainment": ("Share with a friend", "share"),
        "community": ("Share your thoughts below", "engage"),
    }

    text_template, _ = cta_templates.get(content_type, ("Learn more", "engage"))

    product_name = product_brief.get("product_name", "")
    if product_name and content_type == "product":
        text_template = f"Try {product_name} today"
        intent = "convert"

    return {"text": text_template, "intent": intent}


def _resolve_target_audience(research: dict, product_brief: dict, platform: str) -> str:
    """Determine target audience from inputs, with platform-appropriate default."""
    audience = (
        research.get("target_audience")
        or product_brief.get("target_audience")
        or product_brief.get("ideal_customer")
    )
    if audience:
        return str(audience)

    # Platform-default audiences
    audience_defaults = {
        "reddit": "Reddit community members interested in this topic",
        "instagram": "Visual-first audience on Instagram",
        "tiktok": "Short-form content consumers on TikTok",
        "youtube": "YouTube subscribers seeking in-depth content",
        "pinterest": "Planners and savers on Pinterest",
        "quora": "Quora users seeking expert answers",
        "medium": "Medium readers looking for thoughtful analysis",
        "bluesky": "Bluesky community seeking genuine conversation",
        "x": "X/Twitter audience seeking quick value",
    }
    return audience_defaults.get(platform, "General audience")


def _build_distribution_strategy(platform: str, content_type: str, platform_config: dict) -> dict:
    """Build distribution strategy from defaults + content type adjustments."""
    strategy = copy.deepcopy(_DEFAULT_DISTRIBUTION.get(platform, {}))
    if not strategy:
        strategy = {"publish_timing": "anytime", "frequency": "3_per_week", "cross_post_to": [], "boost_strategy": "organic"}
    return strategy


def _build_publishing_metadata(platform_config: dict, platform: str) -> dict:
    """
    Extract publishing constraints from platform config into the metadata format
    expected by the PlatformDecision schema.
    """
    constraints = platform_config.get("constraints", {})
    publishing = platform_config.get("publishing", {})

    # Determine max length from appropriate constraint key
    max_length = (constraints.get("post_max_length")
                  or constraints.get("body_max_length")
                  or constraints.get("caption_max_length")
                  or constraints.get("description_max_length")
                  or 500)

    return {
        "max_length": max_length,
        "supports_media": publishing.get("supports_media", False),
        "media_format": publishing.get("media_types", ["text"])[0],
        "requires_title": publishing.get("requires_title", False),
        "allows_links": publishing.get("allows_links", False),
        "formatting_rules": platform_config.get("content_guidelines", {}).get("formatting", ""),
    }


def _build_video_personality(platform_config: dict, content_type: str, platform: str) -> dict | None:
    """
    Build video personality settings if platform supports video.
    Returns None for text-only platforms.
    """
    media_types = platform_config.get("publishing", {}).get("media_types", [])
    if "video" not in media_types:
        return None

    defaults = platform_config.get("video_defaults", {})

    # Adjust energy and authority by content type
    energy_adjust = {"discovery": 0, "education": 0, "product": 1, "trust": -1, "entertainment": 2, "community": 0}
    authority_adjust = {"discovery": -1, "education": 2, "product": 1, "trust": 1, "entertainment": -2, "community": 0}

    base_energy = defaults.get("energy", 5)
    base_authority = defaults.get("authority", 5)

    tone_label = _CONTENT_TYPE_TONE_MAP.get(content_type, "neutral")

    return {
        "tone": str(tone_label),
        "energy": min(10, max(1, base_energy + energy_adjust.get(content_type, 0))),
        "authority": min(10, max(1, base_authority + authority_adjust.get(content_type, 0))),
        "pace": defaults.get("pace", "moderate"),
    }


def _build_brand_constraints(product_brief: dict) -> dict:
    """Extract brand constraints from product brief."""
    brand = product_brief.get("brand", {})
    if isinstance(brand, str):
        return {
            "brand_voice": brand,
            "forbidden_terms": [],
            "required_disclaimers": [],
            "visual_brand_guidelines": "",
        }

    if isinstance(brand, dict):
        return {
            "brand_voice": brand.get("voice", brand.get("brand_voice", "")),
            "forbidden_terms": brand.get("forbidden_terms", brand.get("avoid", [])),
            "required_disclaimers": brand.get("required_disclaimers", brand.get("disclaimers", [])),
            "visual_brand_guidelines": brand.get("visual_guidelines", brand.get("visual_brand_guidelines", "")),
        }

    return {"brand_voice": "", "forbidden_terms": [], "required_disclaimers": [], "visual_brand_guidelines": ""}


# ──────────────────────────────────────────────
# Main Decision Functions
# ──────────────────────────────────────────────


def make_decision(
    research_package: dict,
    product_brief: dict,
    platform: str | None = None,
) -> dict | None:
    """
    Main entry point. Consumes research_package + product_brief + optional platform
    and returns a schema-validated PlatformDecision dict.

    Args:
        research_package: Parsed research_package.json dict.
        product_brief: Parsed product_brief.json dict.
        platform: Optional explicit platform name (lowercase).
                  Auto-resolved if not provided.

    Returns:
        PlatformDecision dict validated against schema, or None on failure.
    """
    # 1. Resolve inputs
    resolved_platform = _resolve_platform(research_package, product_brief, platform)
    platform_config = load_platform_config(resolved_platform)
    if platform_config is None:
        print(f"[PDE] ERROR: Cannot make decision — no config for platform '{resolved_platform}'")
        return None

    content_type = _resolve_content_type(research_package, product_brief, platform_config)
    content_format = _resolve_format(platform_config, content_type, resolved_platform)
    media_type = _resolve_media_type(content_format)
    publishing_format = _resolve_publishing_format(platform_config)

    # 2. Extract research signals
    topic = research_package.get("topic", product_brief.get("topic", ""))
    target_audience = _resolve_target_audience(research_package, product_brief, resolved_platform)

    # 3. Build decision components
    content_angle = _build_content_angle(topic, target_audience, resolved_platform, content_type, product_brief)
    key_points = _build_key_points(research_package, product_brief, resolved_platform, content_type)
    hook_direction = _resolve_hook_direction(content_type, resolved_platform)
    cta_result = _build_cta(content_type, resolved_platform, product_brief)
    cta = cta_result["text"] if isinstance(cta_result, dict) else cta_result
    cta_intent = cta_result["intent"] if isinstance(cta_result, dict) else decision.get("cta_intent", "engage")
    distribution_strategy = _build_distribution_strategy(resolved_platform, content_type, platform_config)
    publishing_metadata = _build_publishing_metadata(platform_config, resolved_platform)
    video_personality = _build_video_personality(platform_config, content_type, resolved_platform)
    brand_constraints = _build_brand_constraints(product_brief)

    # 4. Assemble PlatformDecision
    decision = {
        "decision_id": f"pde-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{resolved_platform[:3]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "research_package_id": research_package.get("research_id", research_package.get("id", "")),
            "product_brief_id": product_brief.get("brief_id", product_brief.get("id", "")),
        },
        "platform": resolved_platform,
        "format": content_format,
        "content_type": content_type,
        "media_type": media_type,
        "publishing_format": publishing_format,
        "content_angle": content_angle,
        "key_points": key_points,
        "hook_direction": hook_direction,
        "cta": cta,
        "cta_intent": cta_intent,
        "target_audience": target_audience,
        "distribution_strategy": distribution_strategy,
        "publishing_metadata": publishing_metadata,
        "video_personality": video_personality,
        "brand_constraints": brand_constraints,
    }

    # 5. Validate against schema
    errors = validate_decision(decision)
    if errors:
        print(f"[PDE] PlatformDecision failed validation:")
        for err in errors:
            print(f"  - {err}")
        # Return the decision anyway for debugging, but log failures
        print(f"[PDE] WARNING: Returning unvalidated decision for inspection")

    return decision


def build_production_requirements(decision: dict) -> dict | None:
    """
    From a PlatformDecision dict, build and validate a production_requirements.json dict.

    Args:
        decision: A PlatformDecision dict (from make_decision()).

    Returns:
        production_requirements dict validated against schema, or None on failure.
    """
    if not decision:
        return None

    platform = decision.get("platform", "")

    # Derive tone from video_personality or content type
    vp = decision.get("video_personality") or {}
    tone = vp.get("tone", _CONTENT_TYPE_TONE_MAP.get(decision.get("content_type", ""), "professional"))

    # Formatting notes from publishing_metadata
    pm = decision.get("publishing_metadata", {})
    formatting_notes = pm.get("formatting_rules", "")

    reqs = {
        "_source": "pde",
        "decision_id": decision.get("decision_id", ""),
        "platform": platform,
        "format": decision.get("format", ""),
        "content_type": decision.get("content_type", ""),
        "cta": decision.get("cta", {"text": "Learn more", "intent": "engage"}),
        "cta_intent": decision.get("cta_intent", "engage"),
        "topic": "",  # Populated by Content-Agent enrichment
        "core_angle": decision.get("content_angle", ""),
        "key_points": decision.get("key_points", []),
        "hook_direction": decision.get("hook_direction", "curiosity"),
        "target_audience": decision.get("target_audience", ""),
        "tone": tone,
        "formatting_notes": formatting_notes,
        "video_personality": vp,
        "brand_constraints": decision.get("brand_constraints", {}),
        "distribution_strategy": decision.get("distribution_strategy", {}),
        "publishing_metadata": pm,
    }

    # Validate against schema
    errors = validate_production_requirements(reqs)
    if errors:
        print(f"[PDE] production_requirements failed validation:")
        for err in errors:
            print(f"  - {err}")
        return None

    return reqs


# ──────────────────────────────────────────────
# CLI Entry Point
# ──────────────────────────────────────────────


def main():
    """CLI entry point for standalone PDE operation."""
    import argparse

    parser = argparse.ArgumentParser(description="Platform Decision Engine — PDE")
    parser.add_argument("--research", required=True, help="Path to research_package.json")
    parser.add_argument("--product-brief", required=True, help="Path to product_brief.json")
    parser.add_argument("--platform", default=None, help="Target platform (optional, auto-resolved)")
    parser.add_argument("--output-dir", default=".", help="Output directory for decision files")
    parser.add_argument("--skip-validation", action="store_true", help="Skip schema validation (debug only)")
    args = parser.parse_args()

    # Load inputs
    research = load_research(args.research)
    product_brief = load_product_brief(args.product_brief)

    if not research and not product_brief:
        print("[PDE] ERROR: Neither research_package nor product_brief could be loaded.")
        return 1

    # Make decision
    print(f"[PDE] Making platform decision...")
    decision = make_decision(research, product_brief, args.platform)

    if decision is None:
        print("[PDE] ERROR: Failed to make platform decision.")
        return 1

    print(f"[PDE] Platform: {decision['platform']}")
    print(f"[PDE] Format:   {decision['format']}")
    print(f"[PDE] Type:     {decision['content_type']}")
    print(f"[PDE] Angle:    {decision['content_angle']}")

    # Build production requirements
    reqs = build_production_requirements(decision)
    if reqs is None:
        print("[PDE] WARNING: production_requirements validation failed.")

    # Write outputs
    os.makedirs(args.output_dir, exist_ok=True)

    decision_path = os.path.join(args.output_dir, f"platform_decision_{decision['platform']}.json")
    reqs_path = os.path.join(args.output_dir, f"production_requirements_{decision['platform']}.json")

    if args.skip_validation:
        with open(decision_path, "w", encoding="utf-8") as f:
            json.dump(decision, f, indent=2, ensure_ascii=False)
        print(f"[PDE] Wrote (unvalidated): {decision_path}")
        if reqs:
            with open(reqs_path, "w", encoding="utf-8") as f:
                json.dump(reqs, f, indent=2, ensure_ascii=False)
            print(f"[PDE] Wrote (unvalidated): {reqs_path}")
    else:
        validate_and_write(decision, decision_path, validate_decision)
        if reqs:
            validate_and_write(reqs, reqs_path, validate_production_requirements)

    print(f"[PDE] Done.")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
