"""Creative Director — Virtual Film Director for AI Video Production.

Transforms a script + offer + topic into a comprehensive JSON
scene plan with full cinematic specification. Produces NO video.
Output is consumed by Renderer Router V2.

Every scene includes: camera, lighting, character, continuity,
prompts for every rendering engine, and render priority.

Usage:
    director = CreativeDirector()
    plan = director.direct(
        script={"full_script": "...", "sections": {...}},
        offer={"type": "newsletter_cta", "text": "..."},
        topic="Nervous System Regulation",
        platform="tiktok",
        duration_s=15,
        content_type="educational",
    )
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso, short_id, OUTPUT_DIR


# ── Scene Schema (all 37+ required fields) ──────────────────────────────────

SCENE_SCHEMA = """
Each scene object in the "scenes" array MUST have ALL these fields:

{
  "scene_number": 1,
  "scene_objective": "One sentence: what this scene accomplishes narratively",
  "duration_s": 4,

  "dialogue": "Exact spoken words for this scene",
  "narration_timing": "cue — which line of dialogue or pause this scene covers",
  "subtitle_timing": "Exact subtitle text and its start-end timing in seconds",

  "shot_number": 1,
  "camera": {
    "angle": "eye_level | low_angle | high_angle | dutch | over_the_shoulder | birds_eye | worms_eye",
    "focal_length_mm": 35,
    "framing": "extreme_close_up | close_up | medium_close_up | medium | medium_wide | wide | extreme_wide | two_shot | group_shot",
    "movement": "static | pan_left | pan_right | tilt_up | tilt_down | dolly_in | dolly_out | tracking_left | tracking_right | crane_up | crane_down | handheld | steadicam | whip_pan | push_in | pull_out",
    "depth_of_field": "shallow | medium | deep"
  },

  "transition": {
    "in": "cut_from_black | fade_in | dissolve | wipe_left | wipe_right | zoom_in | whip_pan_in | smash_cut | match_cut | morph",
    "out": "cut_to_black | fade_out | dissolve | wipe_left | wipe_right | zoom_out | whip_pan_out | smash_cut | match_cut | morph"
  },

  "lighting": {
    "setup": "three_point | natural | backlit | silhouette | low_key | high_key | rim | practical | mixed | motivated",
    "key_source": "window | overhead | lamp | sun | practical_fixture | ring_light | softbox | led_panel | candle | fireplace | streetlight | neon",
    "mood": "warm_and_intimate | cool_and_clinical | dramatic_shadows | soft_and_diffuse | harsh_and_edgy | golden_hour | neon_noir | candlelit | overcast_natural | studio_perfect",
    "color_temperature": "warm_3200k | neutral_5600k | cool_6500k | mixed"
  },

  "mood": "calm | tense | hopeful | urgent | mysterious | joyful | melancholic | dramatic | intimate | inspirational",
  "emotion": "curiosity | urgency | relief | hope | empowerment | intrigue | trust | excitement | surprise | nostalgia | empathy",

  "character": {
    "character_id": "char_001",
    "description": "Brief character description",
    "facial_expression": "calm_focus | concerned_furrow | surprised_wide_eyes | gentle_smile | determined_set_jaw | relaxed_soft | intense_stare | contemplative | skeptical_raised_brow | relieved_sigh | hopeful_gaze | knowing_smile",
    "body_language": "upright_confident | slumped_defeated | open_receptive | crossed_defensive | animated_gesturing | still_listening | leaning_in | pacing_restless | hands_demonstrating | relaxed_open | power_pose | mirroring",
    "clothing": "Description of clothing in this scene — must be consistent across all scenes",
    "clothing_id": "wardrobe_001",
    "props": ["prop1", "prop2"]
  },

  "environment": {
    "location": "INT. BEDROOM - NIGHT | EXT. PARK - DAY | INT. STUDIO - MORNING | INT. OFFICE - AFTERNOON | EXT. CITY_STREET - SUNSET | INT. LIVING_ROOM - EVENING | EXT. NATURE_TRAIL - DAY",
    "weather": "clear | cloudy | rainy | foggy | snowy | stormy | windy | humid | indoor",
    "time_of_day": "dawn | morning | noon | afternoon | sunset | dusk | night | late_night",
    "color_palette": {
      "primary": "#hex",
      "secondary": "#hex",
      "accent": "#hex",
      "vibe": "warm | cool | neutral | vibrant | muted | monochrome | pastel | dark_and_moody | sepia | high_contrast"
    }
  },

  "cinematic_style": {
    "style": "documentary | cinematic | music_video | commercial | vlog | film_noir | wes_anderson | christopher_nolan | terrence_malick | safdie_brothers | minimalist | maximalist | vintage_8mm | found_footage | anime | gothic | sci_fi",
    "lens_style": "prime_35mm | prime_50mm | prime_85mm | wide_16mm | telephoto_200mm | macro | fisheye | anamorphic | tilt_shift | vintage_lens",
    "grain": "none | subtle | film_grain_16mm | film_grain_35mm | vintage_noise",
    "color_grading": "natural | teal_and_orange | bleach_bypass | desaturated | vintage_warm | cold_blue | vibrant_boost | muted_earth | high_contrast_bw"
  },

  "visual_effects": ["list of VFX, e.g. 'subtle light rays', 'floating particles', 'lens flare', 'screen overlay', 'glitch effect'"],

  "sound": {
    "sound_effects": ["list of SFX, e.g. 'soft whoosh on transition', 'heartbeat thud', 'notification ping'"],
    "ambient_sound": "Description of background ambiance, e.g. 'quiet room tone with distant traffic', 'birds chirping and light wind', 'coffee shop murmur'",
    "music_suggestion": "Genre and vibe, e.g. 'Lo-fi hip hop, 80bpm, warm pads and soft kick', 'Ambient drone, minimal, building tension'",
    "music_timing": "When music enters, swells, or drops relative to this scene"
  },

  "continuity": {
    "character_consistency": "Notes ensuring same face, same clothing, same positioning as prior scene",
    "object_consistency": "Notes ensuring props and set pieces maintain position across scenes",
    "color_continuity": "Ensure color grading matches prior scene — note any intentional shift",
    "style_continuity": "Notes on maintaining consistent cinematic language across all segments"
  },

  "prompts": {
    "image_generation": "Detailed prompt for generating a key frame image (for image-to-video pipeline)",
    "image_to_video": "Prompt describing how the generated image should animate (for image-to-video pipeline)",
    "text_to_video": "Full text-to-video prompt for MagicHour or similar engine — describes the entire 4s clip",
    "negative_prompt": "What to avoid — artifacts, distortions, unwanted elements"
  },

  "render_priority": 1,
  "b_roll_fallback": "Keywords for stock footage (only if MagicHour unavailable)",
  "search_terms": ["term1", "term2"]
}
"""


class CreativeDirector:
    """AI Film Director. Generates full cinematic scene plans.

    NEVER renders video. Output JSON is consumed by Renderer Router V2.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self.id = short_id()
        self.output_dir = output_dir or (OUTPUT_DIR / "scene_plans")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.last_plan: Optional[dict] = None

    def direct(
        self,
        script: dict,
        offer: Optional[dict] = None,
        topic: str = "",
        platform: str = "tiktok",
        duration_s: int = 15,
        content_type: str = "educational",
    ) -> dict:
        """Direct a video by producing a comprehensive cinematic scene plan.

        Args:
            script: Full script dict from Viral Script Writer.
            offer: Offer dict from Offer Injector.
            topic: Content topic.
            platform: Target platform.
            duration_s: Target duration in seconds.
            content_type: Type of content (educational, promotional, etc.).

        Returns:
            Dict with 'scenes' array, 'metadata', and 'continuity' block.
        """
        full_script = script.get("full_script", script.get("combined_script", ""))
        sections = script.get("sections", script)
        cta = script.get("injected_cta", script.get("cta", ""))

        n_scenes = self._calc_scenes(duration_s, platform)
        scene_duration = duration_s // n_scenes

        # Build the directing prompt
        prompt = self._build_directing_prompt(
            full_script=full_script,
            sections=sections,
            topic=topic,
            platform=platform,
            content_type=content_type,
            n_scenes=n_scenes,
            scene_duration=scene_duration,
            cta=cta,
            offer=offer,
        )

        print(f"[CREATIVE DIRECTOR] Directing {n_scenes} scenes...")
        plan = call_llm_json(prompt)

        if not plan or "scenes" not in plan:
            print(f"[CREATIVE DIRECTOR] LLM returned invalid plan, building fallback")
            plan = self._build_fallback_plan(
                full_script=full_script,
                topic=topic,
                platform=platform,
                n_scenes=n_scenes,
                scene_duration=scene_duration,
            )

        # Attach metadata
        plan["metadata"] = {
            "director_id": self.id,
            "topic": topic,
            "platform": platform,
            "content_type": content_type,
            "duration_s": duration_s,
            "n_scenes": n_scenes,
            "scene_duration_s": scene_duration,
            "generated_at": now_iso(),
            "pipeline_role": "creative_director",
            "renderer_input": True,
        }

        # Attach combined scripts
        plan["combined_script"] = full_script
        plan["injected_cta"] = cta

        # Save
        plan_path = self.output_dir / f"director-plan-{short_id()}.json"
        plan_path.write_text(json.dumps(plan, indent=2, default=str), encoding="utf-8")
        print(f"[CREATIVE DIRECTOR] Plan saved to {plan_path}")

        self.last_plan = plan
        return plan

    def _calc_scenes(self, duration_s: int, platform: str) -> int:
        """Calculate optimal number of scenes based on duration and platform."""
        if platform == "youtube_short":
            return max(3, duration_s // 4)  # 4s per scene
        elif platform in ("tiktok", "instagram_reel"):
            return max(2, duration_s // 4)
        else:
            return max(2, duration_s // 4)

    def _build_directing_prompt(
        self,
        full_script: str,
        sections: dict,
        topic: str,
        platform: str,
        content_type: str,
        n_scenes: int,
        scene_duration: int,
        cta: str,
        offer: Optional[dict],
    ) -> str:
        """Build the prompt that directs the LLM to produce the scene plan."""
        offer_text = ""
        if offer:
            offer_text = f"""
Offer to incorporate:
  Type: {offer.get('type', 'none')}
  Text: {offer.get('text', '')}
  Link: {offer.get('gumroad_link', offer.get('newsletter_link', 'N/A'))}
"""

        return f"""You are the Creative Director — an AI film director for short-form social media content.

Your ONLY output is a JSON object with a "scenes" array. Each scene has ALL fields specified in the schema below.

TOPIC: {topic}
PLATFORM: {platform}
CONTENT TYPE: {content_type}
TOTAL DURATION: {n_scenes * scene_duration}s
SCENES: {n_scenes}
SCENE DURATION: {scene_duration}s each

SCRIPT:
{full_script[:2000]}

SECTIONS:
{json.dumps(sections, indent=2)[:1000]}

CTA: {cta}{offer_text}

SCENE SCHEMA — Each scene MUST include ALL of these fields:

1. scene_number, scene_objective, duration_s
2. dialogue — exact spoken words
3. narration_timing — which dialogue line this scene covers
4. subtitle_timing — subtitle text and timing
5. shot_number, camera (angle, focal_length_mm, framing, movement, depth_of_field)
6. transition (in, out)
7. lighting (setup, key_source, mood, color_temperature)
8. mood, emotion
9. character (character_id, description, facial_expression, body_language, clothing, clothing_id, props)
10. environment (location, weather, time_of_day, color_palette with primary/secondary/accent hex + vibe)
11. cinematic_style (style, lens_style, grain, color_grading)
12. visual_effects (array)
13. sound (sound_effects array, ambient_sound, music_suggestion, music_timing)
14. continuity (character_consistency, object_consistency, color_continuity, style_continuity)
15. prompts (image_generation, image_to_video, text_to_video, negative_prompt)
16. render_priority (1 = primary, 2 = fallback)
17. b_roll_fallback, search_terms

RULES:
- Every scene must use character_id="char_001" and clothing_id="wardrobe_001" for consistency
- Camera language must evolve naturally across scenes (not identical shots in a row)
- Color palette must be consistent across all scenes
- The text_to_video prompt must be a complete 4s video description
- Subtitles must sync with dialogue timing
- Music must build through the video

Output ONLY valid JSON. No markdown, no explanations."""

    def _build_fallback_plan(
        self,
        full_script: str,
        topic: str,
        platform: str,
        n_scenes: int,
        scene_duration: int,
    ) -> dict:
        """Build a minimal scene plan if LLM call fails."""
        scenes = []
        for i in range(n_scenes):
            ts = f"0:{i * scene_duration:02d}"
            scenes.append({
                "scene_number": i + 1,
                "scene_objective": f"Scene {i+1} of {n_scenes} — {topic}",
                "duration_s": scene_duration,
                "dialogue": full_script,
                "narration_timing": f"Covers the full script at position {ts}",
                "subtitle_timing": "Full script text — continuous",
                "shot_number": i + 1,
                "camera": {
                    "angle": "eye_level",
                    "focal_length_mm": 50,
                    "framing": "medium",
                    "movement": "static",
                    "depth_of_field": "medium",
                },
                "transition": {
                    "in": "cut_from_black" if i == 0 else "dissolve",
                    "out": "cut_to_black" if i == n_scenes - 1 else "dissolve",
                },
                "lighting": {
                    "setup": "three_point",
                    "key_source": "softbox",
                    "mood": "soft_and_diffuse",
                    "color_temperature": "neutral_5600k",
                },
                "mood": "calm",
                "emotion": "trust",
                "character": {
                    "character_id": "char_001",
                    "description": f"A calm presenter discussing {topic}",
                    "facial_expression": "gentle_smile",
                    "body_language": "open_receptive",
                    "clothing": "Casual neutral-toned clothing",
                    "clothing_id": "wardrobe_001",
                    "props": [],
                },
                "environment": {
                    "location": "INT. STUDIO - MORNING",
                    "weather": "indoor",
                    "time_of_day": "morning",
                    "color_palette": {
                        "primary": "#2C3E50",
                        "secondary": "#ECF0F1",
                        "accent": "#3498DB",
                        "vibe": "warm",
                    },
                },
                "cinematic_style": {
                    "style": "documentary",
                    "lens_style": "prime_50mm",
                    "grain": "none",
                    "color_grading": "natural",
                },
                "visual_effects": [],
                "sound": {
                    "sound_effects": [],
                    "ambient_sound": "Quiet room tone",
                    "music_suggestion": "Ambient, minimal, 70bpm",
                    "music_timing": "Enters at scene 1, fades out at final scene",
                },
                "continuity": {
                    "character_consistency": "Same character throughout all scenes",
                    "object_consistency": "No props to maintain",
                    "color_continuity": "Consistent warm grading across all scenes",
                    "style_continuity": "Documentary style maintained throughout",
                },
                "prompts": {
                    "image_generation": f"A calm presenter discussing {topic}, soft lighting, neutral background",
                    "image_to_video": f"The presenter speaks gently about {topic}, subtle head movement",
                    "text_to_video": f"A {scene_duration}s scene: a presenter discusses {topic} with calm, professional demeanor. Soft studio lighting, warm tones.",
                    "negative_prompt": "blurry, distorted, unnatural movement, jarring transitions",
                },
                "render_priority": 1,
                "b_roll_fallback": f"{topic} demonstration, calming nature scenes, breathing visual",
                "search_terms": [topic.lower(), "calming", "breathing", "anxiety relief"],
            })

        return {"scenes": scenes}

    def get_director_summary(self) -> str:
        """Return a summary of the last direction session."""
        if not self.last_plan:
            return "No direction session completed."
        scenes = self.last_plan.get("scenes", [])
        return (
            f"Creative Director: {len(scenes)} scenes directed\n"
            f"  Topic: {self.last_plan.get('metadata', {}).get('topic', 'N/A')}\n"
            f"  Platform: {self.last_plan.get('metadata', {}).get('platform', 'N/A')}\n"
            f"  Duration: {self.last_plan.get('metadata', {}).get('duration_s', 0)}s\n"
            f"  Director ID: {self.id}"
        )


# ── Legacy VimaxBridge Wrapper (for backward compat, now directs only) ──────

class VimaxCreativeBridge:
    """Bridge that replaces the old VimaxBridge.

    The old VimaxBridge RENDERED videos. This bridge DIRECTS only.
    It uses the ViMax naming for backward compatibility but
    produces scene plans, not video files.
    """

    def __init__(self):
        self.director = CreativeDirector()

    def render_from_scene_plan(
        self,
        scene_plan: dict,
        topic: str,
        platform: str = "tiktok",
        duration_s: Optional[int] = None,
    ) -> list[str]:
        """Backward-compatible wrapper: returns scene plan paths, not videos.

        Old callers expected video file paths. Now returns scene plan paths.
        """
        plan = self.director.direct(
            script=scene_plan,
            topic=topic,
            platform=platform,
            duration_s=duration_s or scene_plan.get("duration_s", 15),
        )
        return [json.dumps(plan, indent=2)]

    def render_script(
        self,
        full_script: str,
        topic: str,
        platform: str = "tiktok",
        duration_s: int = 15,
    ) -> list[str]:
        """Direct (not render) a script into a scene plan."""
        plan = self.director.direct(
            script={"full_script": full_script},
            topic=topic,
            platform=platform,
            duration_s=duration_s,
        )
        return [json.dumps(plan, indent=2)]


# ── CLI ─────────────────────────────────────────────────────────────────────


def main():
    """CLI entry point for standalone Creative Director operation."""
    import argparse
    parser = argparse.ArgumentParser(
        description="Creative Director — direct videos, never render them"
    )
    parser.add_argument("--script", help="Path to script JSON file")
    parser.add_argument("--topic", default="Nervous System Regulation")
    parser.add_argument("--platform", default="tiktok")
    parser.add_argument("--duration", type=int, default=15)
    parser.add_argument("--content-type", default="educational")
    parser.add_argument("--text", help="Inline script text (overrides --script)")

    args = parser.parse_args()

    if args.text:
        script = {"full_script": args.text, "sections": {}}
    elif args.script:
        script = json.loads(Path(args.script).read_text(encoding="utf-8"))
    else:
        print("Provide --script, --text, or --topic")
        return

    director = CreativeDirector()
    plan = director.direct(
        script=script,
        topic=args.topic,
        platform=args.platform,
        duration_s=args.duration,
        content_type=args.content_type,
    )
    print(director.get_director_summary())
    print(f"\n{json.dumps(plan, indent=2)[:2000]}...")
    print(f"\n✅ Direction complete. {len(plan.get('scenes', []))} scenes planned.")


if __name__ == "__main__":
    main()
