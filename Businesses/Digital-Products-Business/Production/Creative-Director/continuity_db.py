"""Continuity Database — Persistent Asset Memory for Scene Consistency.

Maintains persistent registries for:
  - Character IDs (face, appearance, voice)
  - Wardrobe IDs (clothing sets per character)
  - Location IDs (physical/environmental sets)
  - Camera profiles (lens, movement, framing patterns)
  - Lighting profiles (setup, key, color temp)
  - Prompt memory (what prompts worked for which scenes)
  - Story memory (narrative throughlines across videos)

This guarantees visual continuity across scenes within a video
and across related videos in a content series.

Usage:
    from continuity_db import ContinuityDB

    db = ContinuityDB()
    char = db.get_or_create_character("char_001", description="...")
    db.save_continuity_state(video_id, scene_plan)
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


CONTINUITY_DIR = Path(__file__).resolve().parent / ".continuity"
CHARACTERS_FILE = CONTINUITY_DIR / "characters.json"
WARDROBE_FILE = CONTINUITY_DIR / "wardrobe.json"
LOCATIONS_FILE = CONTINUITY_DIR / "locations.json"
CAMERA_PROFILES_FILE = CONTINUITY_DIR / "camera_profiles.json"
LIGHTING_PROFILES_FILE = CONTINUITY_DIR / "lighting_profiles.json"
PROMPT_MEMORY_FILE = CONTINUITY_DIR / "prompt_memory.json"
STORY_MEMORY_FILE = CONTINUITY_DIR / "story_memory.json"


class ContinuityDB:
    """Persistent continuity database for the Creative Director."""

    def __init__(self):
        CONTINUITY_DIR.mkdir(parents=True, exist_ok=True)
        self._load_all()

    def _load_all(self):
        """Load all registries from disk."""
        self.characters = self._load_json(CHARACTERS_FILE, {})
        self.wardrobe = self._load_json(WARDROBE_FILE, {})
        self.locations = self._load_json(LOCATIONS_FILE, {})
        self.camera_profiles = self._load_json(CAMERA_PROFILES_FILE, {})
        self.lighting_profiles = self._load_json(LIGHTING_PROFILES_FILE, {})
        self.prompt_memory = self._load_json(PROMPT_MEMORY_FILE, {})
        self.story_memory = self._load_json(STORY_MEMORY_FILE, [])

    @staticmethod
    def _load_json(path: Path, default):
        try:
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
        return default

    def _save_json(self, path: Path, data):
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    # ── Characters ──────────────────────────────────────────────────────────

    def get_or_create_character(self, character_id: str, description: str = "",
                                 face_url: str = "") -> dict:
        """Get existing character or create a new one."""
        if character_id in self.characters:
            return self.characters[character_id]
        char = {
            "character_id": character_id,
            "description": description,
            "face_url": face_url,
            "facial_characteristics": "",
            "hair_style": "",
            "hair_color": "",
            "eye_color": "",
            "skin_tone": "",
            "age_range": "",
            "gender": "",
            "ethnicity": "",
            "distinguishing_features": [],
            "voice_type": "",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "used_in_videos": [],
        }
        self.characters[character_id] = char
        self._save_json(CHARACTERS_FILE, self.characters)
        return char

    def update_character(self, character_id: str, updates: dict):
        """Update character attributes."""
        if character_id in self.characters:
            self.characters[character_id].update(updates)
            self._save_json(CHARACTERS_FILE, self.characters)

    def get_character(self, character_id: str) -> Optional[dict]:
        return self.characters.get(character_id)

    # ── Wardrobe ────────────────────────────────────────────────────────────

    def get_or_create_wardrobe(self, wardrobe_id: str, character_id: str = "",
                                clothing_description: str = "") -> dict:
        """Get existing wardrobe or create a new one."""
        if wardrobe_id in self.wardrobe:
            return self.wardrobe[wardrobe_id]
        w = {
            "wardrobe_id": wardrobe_id,
            "character_id": character_id,
            "clothing_description": clothing_description,
            "clothing_items": [],
            "color_palette": [],
            "style": "",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "used_in_videos": [],
        }
        self.wardrobe[wardrobe_id] = w
        self._save_json(WARDROBE_FILE, self.wardrobe)
        return w

    def update_wardrobe(self, wardrobe_id: str, updates: dict):
        if wardrobe_id in self.wardrobe:
            self.wardrobe[wardrobe_id].update(updates)
            self._save_json(WARDROBE_FILE, self.wardrobe)

    # ── Locations ───────────────────────────────────────────────────────────

    def get_or_create_location(self, location_id: str, description: str = "") -> dict:
        if location_id in self.locations:
            return self.locations[location_id]
        loc = {
            "location_id": location_id,
            "description": description,
            "type": "",
            "interior_exterior": "interior",
            "time_of_day": "",
            "lighting_conditions": "",
            "acoustic_properties": "",
            "used_in_videos": [],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self.locations[location_id] = loc
        self._save_json(LOCATIONS_FILE, self.locations)
        return loc

    # ── Camera Profiles ─────────────────────────────────────────────────────

    def save_camera_profile(self, profile_id: str, profile: dict):
        self.camera_profiles[profile_id] = {
            **profile,
            "profile_id": profile_id,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_json(CAMERA_PROFILES_FILE, self.camera_profiles)

    def get_camera_profile(self, profile_id: str) -> Optional[dict]:
        return self.camera_profiles.get(profile_id)

    # ── Lighting Profiles ───────────────────────────────────────────────────

    def save_lighting_profile(self, profile_id: str, profile: dict):
        self.lighting_profiles[profile_id] = {
            **profile,
            "profile_id": profile_id,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_json(LIGHTING_PROFILES_FILE, self.lighting_profiles)

    def get_lighting_profile(self, profile_id: str) -> Optional[dict]:
        return self.lighting_profiles.get(profile_id)

    # ── Prompt Memory ───────────────────────────────────────────────────────

    def remember_prompt(self, prompt_type: str, scene_description: str, prompt: str,
                         success_score: float = 1.0):
        """Store a prompt that worked well for future reference."""
        key = f"{prompt_type}::{scene_description[:80]}"
        self.prompt_memory[key] = {
            "type": prompt_type,
            "scene_description": scene_description[:200],
            "prompt": prompt,
            "success_score": success_score,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._save_json(PROMPT_MEMORY_FILE, self.prompt_memory)

    def recall_prompt(self, prompt_type: str, scene_description: str) -> Optional[str]:
        """Find the best matching prompt for a scene type."""
        key = f"{prompt_type}::{scene_description[:80]}"
        entry = self.prompt_memory.get(key)
        if entry:
            return entry["prompt"]
        return None

    # ── Story Memory ────────────────────────────────────────────────────────

    def remember_video(self, video_id: str, topic: str, scene_count: int,
                        continuity_summary: str):
        """Log a completed video for story continuity across the channel."""
        entry = {
            "video_id": video_id,
            "topic": topic,
            "scene_count": scene_count,
            "continuity_summary": continuity_summary,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.story_memory.append(entry)
        # Keep last 100 entries
        if len(self.story_memory) > 100:
            self.story_memory = self.story_memory[-100:]
        self._save_json(STORY_MEMORY_FILE, self.story_memory)

    def get_recent_videos(self, count: int = 5) -> list:
        return self.story_memory[-count:]

    # ── Scene Continuity Notes ─────────────────────────────────────────────

    def build_continuity_notes(self, previous_plan: Optional[dict] = None) -> str:
        """Build continuity guidance for the Creative Director based on history."""
        notes = []

        # Check if we have a previous plan to maintain continuity with
        if previous_plan:
            scenes = previous_plan.get("scenes", [])
            if scenes:
                last_scene = scenes[-1]
                char = last_scene.get("character", {})
                env = last_scene.get("environment", {})
                notes.append(f"Last scene character: {char.get('description', 'unknown')}")
                notes.append(f"Last scene location: {env.get('location', 'unknown')}")
                notes.append(f"Last scene clothing: {char.get('clothing', 'unknown')}")
                cs = last_scene.get("cinematic_style", {})
                notes.append(f"Last scene style: {cs.get('style', 'unknown')}")
                notes.append(f"Last scene lens: {cs.get('lens_style', 'unknown')}")

        # Check character consistency
        for cid, char in self.characters.items():
            used_count = len(char.get("used_in_videos", []))
            if used_count > 0:
                notes.append(f"Character {cid}: used {used_count} times — maintain face consistency")

        return "\n".join(notes)

    def save_continuity_state(self, video_id: str, scene_plan: dict):
        """After a video is directed, save its state for future continuity."""
        scenes = scene_plan.get("scenes", [])
        for scene in scenes:
            char = scene.get("character", {})
            cid = char.get("character_id", "char_001")
            if cid in self.characters:
                used = self.characters[cid].get("used_in_videos", [])
                if video_id not in used:
                    used.append(video_id)
                self.characters[cid]["used_in_videos"] = used

            wid = char.get("clothing_id", "wardrobe_001")
            if wid in self.wardrobe:
                used = self.wardrobe[wid].get("used_in_videos", [])
                if video_id not in used:
                    used.append(video_id)
                self.wardrobe[wid]["used_in_videos"] = used

        self._save_json(CHARACTERS_FILE, self.characters)
        self._save_json(WARDROBE_FILE, self.wardrobe)
