"""DEPRECATED — Cinematic Scene Director (Phase 1.8).

Phase 1.8: ViMax has been rebranded as the Creative Director.
This module is DEPRECATED in favor of creative_director.py (ViMaxCreativeDirector).

Changes:
  - CinematicSceneDirector is kept for backward compatibility but will be removed.
  - ViMaxCreativeDirector extends scene planning with renderer prompt generation.
  - ViMaxCreativeDirector is the MANDATORY entry point for ALL content rendering.
  - Use ViMaxCreativeDirector for all new development.

Import the new module:
    from creative_director import ViMaxCreativeDirector

Original docstring:
"""Cinematic Scene Director — Production-Grade Scene Planning.

Generates full cinematic production briefs consumable by:
  - ViMax (character portraits, frame gen, video clips)
  - Kie.ai (talking head, character animation)
  - MoneyPrinter Turbo (narration + B-roll)
  - Future: Veo, Kling, Runway, Hailuo

Every scene contains the full technical brief:
  camera, shot_type, framing, lighting, location,
  character, expression, body_language, wardrobe, props,
  visual_action, transition, emotion, color_palette
"""

import json
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import (
    call_llm, call_llm_json, now_iso, short_id,
    OUTPUT_DIR, SCENES_DIR,
)


# Schema for a single cinematic scene
CINEMATIC_SCENE_SCHEMA = """
Each scene object must have these exact fields:

{
  "scene_number": 1,
  "timestamp": "0:00",
  "duration_s": 5,

  "narration": "Exact spoken words for this scene (max 15 words at 150 wpm).",

  "camera": {
    "movement": "static | pan_left | pan_right | tilt_up | tilt_down | dolly_in | dolly_out | tracking | handheld | crane_up | crane_down",
    "shot_type": "close_up | medium | wide | extreme_close_up | medium_wide | over_the_shoulder | pov | two_shot | aerial",
    "framing": "tight_on_face | head_and_shoulders | waist_up | full_body | environmental | extreme_wide"
  },

  "lighting": {
    "setup": "three_point | natural | backlit | silhouette | low_key | high_key | rim | practical | mixed",
    "mood": "warm_and_intimate | cool_and_clinical | dramatic_shadows | soft_and_diffuse | harsh_and_edgy | golden_hour | neon | candlelit",
    "key_source": "window | overhead | lamp | sun | practical_fixture | ring_light | softbox"
  },

  "location": "INT. BEDROOM - NIGHT | EXT. PARK - DAY | INT. STUDIO - MORNING",

  "character": {
    "description": "Brief character description relevant to this scene",
    "facial_expression": "calm_focus | concerned_furrow | surprised_wide_eyes | gentle_smile | determined_set_jaw | relaxed_soft | intense_stare | contemplative",
    "body_language": "upright_confident | slumped_defeated | open_receptive | crossed_defensive | animated_gesturing | still_listening | leaning_in | pacing_restless",
    "wardrobe": "casual_home_wear | professional_attire | athletic_gear | minimalist_neutral | layered | specific_colors_or_textures",
    "props": ["list of items in scene, e.g. 'glass of water', 'phone', 'book', 'laptop', 'cushion'"]
  },

  "visual_action": "Describe what the character DOES in this scene. Begin entering frame, turn toward camera, pick up object, demonstrate technique, etc.",

  "emotional_objective": "What the viewer should feel. Curiosity | Urgency | Relief | Hope | Empowerment | Intrigue | Trust | Excitement",

  "transition": {
    "in": "cut_from_black | fade_in | whip_pan_in | zoom_in | smash_cut | match_cut | dissolve | wipe",
    "out": "cut_to_black | fade_out | whip_pan_out | zoom_out | smash_cut | match_cut | dissolve | wipe"
  },

  "color_palette": {
    "primary": "#hex color",
    "secondary": "#hex color",
    "accent": "#hex color",
    "vibe": "warm | cool | neutral | vibrant | muted | monochrome | pastel | dark_and_moody"
  },

  "b_roll_prompt": "Keywords for stock footage search (4-6 words, Pixabay-optimized). Only relevant if no character-driven visual.",
  "b_roll_purpose": "establishing_shot | visual_metaphor | technique_demo | atmosphere | transition_filler"
}
"""


class CinematicSceneDirector:
    """Generates full cinematic production briefs for every scene.

    Output is structured JSON with enough detail for ViMax, Kie.ai,
    MoneyPrinter Turbo, Veo, Kling, and Runway renderers.
    """

    def __init__(self):
        self.id = short_id()
        self.scene_log = []

    def plan(self, topic: str, platform: str, audience: str, hook: str,
             script_body: str = "", cta: str = "", duration_s: int = 30) -> dict:
        """Generate a complete cinematic production brief.

        Returns:
            dict with:
              - scenes: list of full cinematic scene briefs
              - search_terms: aggregated B-roll search keywords
              - combined_script: full narration text
              - metadata: generation metadata
        """
        platform_config = self._platform_config(platform)
        aspect = platform_config["aspect"]
        max_scenes = platform_config["max_scenes"]
        scene_duration = platform_config["scene_duration"]

        prompt = f"""You are an expert film director and cinematographer. Create a detailed cinematic scene-by-scene production brief.

TOPIC: {topic}
PLATFORM: {platform}
ASPECT RATIO: {aspect}
DURATION: {duration_s} seconds
MAX SCENES: {max_scenes} (each {scene_duration}s)
TARGET AUDIENCE: {audience or 'general'}

HOOK: {hook}
{f'SCRIPT: {script_body[:600]}' if script_body else '(create your own narrative)'}
{f'CTA: {cta[:200]}' if cta else 'Create a compelling CTA'}

{CINEMATIC_SCENE_SCHEMA}

DIRECTING NOTES:
- Scene 1 hook: highest visual impact, creates immediate curiosity
- Each scene must feel visually distinct (vary camera, lighting, location)
- Create a clear emotional arc: hook(curiosity) → tension(urgency) → relief(hope) → action(empowerment)
- Characters start anxious/curious and end calm/empowered
- Color palette should evolve with the emotional arc
- Transitions should match emotional pace (smash cuts for urgency, dissolves for calm)
- Every scene must have meaningful visual_action — characters DO things
- Props should be relevant to the topic and feel natural

Output ONLY valid JSON array of scene objects (no markdown, no wrapper object)."""

        raw = call_llm(prompt, task="strategy", temperature=0.7, max_tokens=8192)
        scenes = self._parse(raw)

        if not scenes:
            print(f"[CINEMATIC SCENE DIRECTOR] LLM failed, using cinematic fallback")
            scenes = self._heuristic_scenes(topic, hook, platform, duration_s, cta, scene_duration)

        # Normalize and validate
        scenes = self._normalize_scenes(scenes, max_scenes, duration_s)

        # Build combined output
        combined_script = " ".join(
            s.get("narration", "") for s in scenes
        )

        # Extract all B-roll prompts
        search_terms = []
        for s in scenes:
            broll = s.get("b_roll_prompt", "")
            if broll:
                for term in broll.split(","):
                    term = term.strip()
                    if term and term not in search_terms:
                        search_terms.append(term)

        plan = {
            "scenes": scenes,
            "search_terms": search_terms[:15],
            "combined_script": combined_script,
            "metadata": {
                "topic": topic,
                "platform": platform,
                "audience": audience,
                "hook": hook,
                "duration_s": duration_s,
                "aspect_ratio": aspect,
                "director": "CinematicSceneDirector",
                "director_id": self.id,
                "generated_at": now_iso(),
            },
        }

        self.scene_log.append(plan)
        return plan

    def _parse(self, raw: Optional[str]) -> Optional[list]:
        """Parse LLM response, handling JSON extraction robustly."""
        if not raw:
            return None
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n", 1)
            cleaned = lines[1] if len(lines) > 1 else cleaned
            cleaned = cleaned.rsplit("```", 1)[0].strip()

        # Try as array directly
        start = cleaned.find("[")
        end = cleaned.rfind("]")
        if start >= 0 and end > start:
            cleaned = cleaned[start:end+1]
            try:
                return json.loads(cleaned)
            except json.JSONDecodeError:
                pass

        # Try as object with scenes key
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            cleaned = cleaned[start:end+1]
            try:
                data = json.loads(cleaned)
                if isinstance(data, dict):
                    return data.get("scenes", None)
            except json.JSONDecodeError:
                pass

        return None

    def _normalize_scenes(self, scenes: list, max_scenes: int, duration_s: int) -> list:
        """Normalize and validate scene structures, filling in defaults for missing fields."""
        normalized = []
        scene_duration = max(duration_s // max(max_scenes, 1), 4)

        for i, s in enumerate(scenes[:max_scenes]):
            scene = {
                "scene_number": i + 1,
                "timestamp": self._timestamp(i, scene_duration),
                "duration_s": scene_duration if i < max_scenes - 1 else duration_s - (max_scenes - 1) * scene_duration,
                "narration": s.get("narration", "") if isinstance(s, dict) else "",
                "camera": self._ensure_field(s, "camera", {
                    "movement": "static",
                    "shot_type": "medium",
                    "framing": "head_and_shoulders",
                }),
                "lighting": self._ensure_field(s, "lighting", {
                    "setup": "three_point",
                    "mood": "soft_and_diffuse",
                    "key_source": "softbox",
                }),
                "location": s.get("location", "INT. STUDIO") if isinstance(s, dict) else "INT. STUDIO",
                "character": self._ensure_field(s, "character", {
                    "description": "Presenter",
                    "facial_expression": "calm_focus",
                    "body_language": "upright_confident",
                    "wardrobe": "casual_home_wear",
                    "props": [],
                }),
                "visual_action": s.get("visual_action", "Faces camera, speaks directly to viewer") if isinstance(s, dict) else "Faces camera, speaks directly to viewer",
                "emotional_objective": s.get("emotional_objective", "Curiosity") if isinstance(s, dict) else "Curiosity",
                "transition": self._ensure_field(s, "transition", {
                    "in": "cut_from_black",
                    "out": "fade_out",
                }),
                "color_palette": self._ensure_field(s, "color_palette", {
                    "primary": "#2C3E50",
                    "secondary": "#3498DB",
                    "accent": "#E74C3C",
                    "vibe": "warm",
                }),
                "b_roll_prompt": s.get("b_roll_prompt", "") if isinstance(s, dict) else "",
                "b_roll_purpose": s.get("b_roll_purpose", "visual_metaphor") if isinstance(s, dict) else "visual_metaphor",
            }
            normalized.append(scene)

        return normalized

    def _ensure_field(self, scene, field: str, defaults: dict) -> dict:
        """Ensure a nested dict field exists with defaults."""
        if not isinstance(scene, dict):
            return defaults
        val = scene.get(field, {})
        if not isinstance(val, dict):
            return defaults
        result = dict(defaults)
        result.update(val)
        return result

    def _timestamp(self, scene_idx: int, scene_duration: int) -> str:
        total_s = scene_idx * scene_duration
        return f"{total_s // 60}:{total_s % 60:02d}"

    def _platform_config(self, platform: str) -> dict:
        configs = {
            "tiktok": {"aspect": "9:16", "max_scenes": 8, "scene_duration": 4},
            "youtube_short": {"aspect": "9:16", "max_scenes": 8, "scene_duration": 5},
            "instagram_reel": {"aspect": "9:16", "max_scenes": 8, "scene_duration": 5},
            "youtube": {"aspect": "16:9", "max_scenes": 12, "scene_duration": 6},
            "pinterest": {"aspect": "2:3", "max_scenes": 6, "scene_duration": 4},
            "linkedin": {"aspect": "1:1", "max_scenes": 6, "scene_duration": 5},
            "facebook": {"aspect": "1:1", "max_scenes": 8, "scene_duration": 5},
        }
        return configs.get(platform, configs["tiktok"])

    def _heuristic_scenes(self, topic: str, hook: str, platform: str,
                           duration_s: int, cta: str, scene_duration: int) -> list:
        """Cinematic heuristic fallback with full production briefs."""
        cfg = self._platform_config(platform)
        max_scenes = min(cfg["max_scenes"], duration_s // scene_duration)

        arc = [
            {
                "emotion": "Curiosity",
                "expression": "concerned_furrow",
                "body": "leaning_in",
                "lighting": "dramatic_shadows",
                "camera_movement": "dolly_in",
                "shot": "close_up",
                "vibe": "dark_and_moody",
            },
            {
                "emotion": "Urgency",
                "expression": "intense_stare",
                "body": "animated_gesturing",
                "lighting": "low_key",
                "camera_movement": "handheld",
                "shot": "medium",
                "vibe": "vibrant",
            },
            {
                "emotion": "Relief",
                "expression": "gentle_smile",
                "body": "open_receptive",
                "lighting": "soft_and_diffuse",
                "camera_movement": "static",
                "shot": "medium_wide",
                "vibe": "warm",
            },
            {
                "emotion": "Empowerment",
                "expression": "determined_set_jaw",
                "body": "upright_confident",
                "lighting": "three_point",
                "camera_movement": "static",
                "shot": "wide",
                "vibe": "neutral",
            },
        ]

        scenes = []
        for i in range(max_scenes):
            a = arc[i % len(arc)]
            ts = i * scene_duration
            scenes.append({
                "scene_number": i + 1,
                "timestamp": f"{ts // 60}:{ts % 60:02d}",
                "duration_s": scene_duration if i < max_scenes - 1 else duration_s - (max_scenes - 1) * scene_duration,
                "narration": self._heuristic_narration(topic, hook, cta, i, max_scenes),
                "camera": {
                    "movement": a["camera_movement"],
                    "shot_type": a["shot"],
                    "framing": "head_and_shoulders" if a["shot"] in ("close_up", "medium") else "full_body",
                },
                "lighting": {
                    "setup": "three_point",
                    "mood": a["lighting"],
                    "key_source": "softbox",
                },
                "location": "INT. STUDIO - MORNING",
                "character": {
                    "description": "The presenter, a calm and credible expert",
                    "facial_expression": a["expression"],
                    "body_language": a["body"],
                    "wardrobe": "casual_neutral_tone",
                    "props": [],
                },
                "visual_action": "Faces camera, speaks directly with intent",
                "emotional_objective": a["emotion"],
                "transition": {
                    "in": "cut_from_black" if i == 0 else "dissolve",
                    "out": "dissolve" if i < max_scenes - 1 else "fade_out",
                },
                "color_palette": {
                    "primary": "#2C3E50",
                    "secondary": "#3498DB",
                    "accent": "#E74C3C",
                    "vibe": a["vibe"],
                },
                "b_roll_prompt": self._heuristic_broll(topic, a["emotion"]),
                "b_roll_purpose": "visual_metaphor",
            })

        return scenes

    def _heuristic_narration(self, topic: str, hook: str, cta: str,
                              scene_idx: int, total: int) -> str:
        lines = [
            hook or f"Most people get {topic.lower()} wrong.",
            f"Here's what's actually happening inside your body.",
            f"And here's why most solutions fail completely.",
            f"This is the technique that changes everything.",
            f"It works because it targets the root cause directly.",
            f"Backed by neuroscience. Used by top performers.",
            f"Try it right now. You'll feel the difference immediately.",
            cta or f"Follow for more science-backed insights on {topic.lower()}.",
        ]
        return lines[scene_idx] if scene_idx < len(lines) else lines[-1]

    def _heuristic_broll(self, topic: str, emotion: str) -> str:
        broll_map = {
            "Curiosity": "brain neuron firing closeup abstract",
            "Urgency": "clock ticking stress anxiety visual",
            "Relief": "calm ocean waves breathing nature",
            "Hope": "sunrise peaceful meditation wellness",
            "Empowerment": "person meditating focused breathing calm",
        }
        return broll_map.get(emotion, "calm meditation wellness breathing")

    def write_plan(self, plan: dict, filename: Optional[str] = None) -> str:
        """Write cinematic scene plan to disk. Returns file path."""
        if not filename:
            filename = f"cinematic-plan-{self.id}.json"
        path = SCENES_DIR / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(plan, f, indent=2, ensure_ascii=False)
        print(f"[CINEMATIC SCENE DIRECTOR] Plan written to {path}")
        return str(path)

    def renderer_summary(self, plan: dict) -> dict:
        """Extract renderer-specific summaries from the plan."""
        scenes = plan.get("scenes", [])
        return {
            "vi_max": self._vimax_summary(scenes),
            "kie_ai": self._kie_summary(scenes),
            "money_printer": self._mpt_summary(scenes),
            "future_veo": self._veo_summary(scenes),
        }

    def _vimax_summary(self, scenes: list) -> dict:
        """Extract ViMax-relevant fields: character, camera, lighting, visual."""
        return {
            "character_count": len(set(
                s.get("character", {}).get("description", "") for s in scenes
            )),
            "locations": list(set(s.get("location", "") for s in scenes)),
            "total_shots": len(scenes),
            "has_multiple_cameras": any(
                s.get("camera", {}).get("movement", "") != "static" for s in scenes
            ),
        }

    def _kie_summary(self, scenes: list) -> dict:
        """Extract Kie.ai-relevant fields: talking head, expressions."""
        return {
            "has_talking_head": True,
            "expressions": list(set(
                s.get("character", {}).get("facial_expression", "") for s in scenes
            )),
            "wardrobe_changes": len(set(
                s.get("character", {}).get("wardrobe", "") for s in scenes
            )),
        }

    def _mpt_summary(self, scenes: list) -> dict:
        """Extract MoneyPrinter Turbo-relevant fields: narration, B-roll."""
        return {
            "total_narration_words": sum(
                len(s.get("narration", "").split()) for s in scenes
            ),
            "b_roll_terms": list(set(
                s.get("b_roll_prompt", "") for s in scenes if s.get("b_roll_prompt")
            )),
            "combined_script_suitable": True,
        }

    def _veo_summary(self, scenes: list) -> dict:
        """Extract future Veo-compatible fields."""
        return {
            "camera_movements": list(set(
                s.get("camera", {}).get("movement", "") for s in scenes
            )),
            "shot_types": list(set(
                s.get("camera", {}).get("shot_type", "") for s in scenes
            )),
            "lighting_setups": list(set(
                s.get("lighting", {}).get("setup", "") for s in scenes
            )),
        }
