"""
Prompt Assembler — Build brief-based prompts for writer consumption.

Takes a validated ContentBrief and assembles the full prompt that a specialist
writer consumes to produce a script_draft.json. Supports per-format platform
prompt overrides from the platform_prompts/ directory.
"""

import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

PLATFORM_PROMPTS_DIR = Path(__file__).resolve().parent.parent / "platform_prompts"


def assemble_writer_prompt(brief: dict, writer_name: str) -> str:
    """Assemble a complete writer prompt from the content brief + platform rules.

    Args:
        brief: ContentBrief dict with platform, format, angle, etc.
        writer_name: Target writer (e.g., Short-Form-Video-Writer)

    Returns:
        Complete prompt string for the writer to produce a script_draft.json
    """
    platform = brief.get("platform", "unknown")
    fmt = brief.get("format", "")
    content_type = brief.get("content_type", "education")

    # Load platform-specific prompt if available
    platform_prompt = _load_platform_prompt(platform)

    # Build the prompt
    sections = []

    # 1. Role definition
    sections.append(f"# Role: {writer_name}")
    sections.append(f"You are a specialist {platform} content writer.")
    sections.append(f"Your task is to produce a complete `script_draft.json` for a {fmt} piece.\n")

    # 2. Platform/format context
    sections.append("## Platform & Format Context")
    sections.append(f"- **Platform:** {platform}")
    sections.append(f"- **Format:** {fmt}")
    sections.append(f"- **Content Type:** {content_type}")
    sections.append(f"- **Target Audience:** {brief.get('target_audience', 'General audience')}")
    sections.append(f"- **Tone:** {brief.get('tone', 'conversational')}")
    sections.append(f"- **Brand Voice:** {brief.get('brand_voice', 'professional')}")
    if platform_prompt:
        sections.append(f"\n**Platform Guidelines:**\n{platform_prompt}")
    sections.append("")

    # 3. Strategic direction (from brief)
    sections.append("## Strategic Direction")
    sections.append(f"**Core Angle:** {brief.get('core_angle', 'No angle specified.')}")
    sections.append(f"\n**Key Points to Cover:**")
    for i, point in enumerate(brief.get("key_points", []), 1):
        sections.append(f"  {i}. {point}")

    sections.append(f"\n**Hook Direction:** {brief.get('hook_direction', 'curiosity')}")
    sections.append(f"Start the piece with a {brief.get('hook_direction', 'curiosity')}-based hook.")
    sections.append("")

    # 4. Production requirements
    sections.append("## Production Requirements")
    sections.append(f"**Visual Notes:** {brief.get('visual_notes', 'Standard format production')}")
    sections.append(f"**CTA:** {brief.get('cta_text', brief.get('cta', ''))}")
    constraints = brief.get("constraints", {})
    if constraints:
        sections.append(f"**Character Limit:** {constraints.get('character_limit', 'N/A')}")
        sections.append(f"**Media Type:** {constraints.get('media_type', 'N/A')}")
    sections.append("")

    # 5. Output schema
    sections.append("## Output Schema: script_draft.json")
    sections.append("""```json
{
  "script_id": "UUID",
  "source_brief": "brief_id reference",
  "platform": "platform name",
  "format": "format name",
  "content_type": "content type",
  "script_body": "The complete script text",
  "visual_cues": [
    {"timestamp": "0:00", "description": "Visual/audio direction"}
  ],
  "hook": "Opening hook text",
  "cta": "Call to action text",
  "character_count": 123,
  "estimated_duration_seconds": 60,
  "references": ["source urls"],
  "version": "1.0"
}
```""")
    sections.append("")

    # 6. Writing guidelines
    sections.append("## Writing Guidelines")
    sections.append("1. **Hook first** — Grab attention in the first 3 seconds/characters")
    sections.append("2. **Follow the angle** — Every point must serve the core angle")
    sections.append("3. **Platform-native** — Write for the platform's native feel and constraints")
    sections.append("4. **Visual cues** — Every visual cue must be producible by Media/Video-Agent")
    sections.append("5. **Ground claims** — Every factual claim must have a source in `references`")
    sections.append("6. **CTA match** — The CTA must exactly match the brief's CTA")
    sections.append("")

    return "\n".join(sections)


def _load_platform_prompt(platform: str) -> Optional[str]:
    """Load platform-specific prompt file if it exists."""
    prompt_file = PLATFORM_PROMPTS_DIR / f"{platform}.md"
    if prompt_file.exists():
        with open(prompt_file) as f:
            return f.read().strip()
    logger.debug("No platform prompt file for %s at %s", platform, prompt_file)
    return None
