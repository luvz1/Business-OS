"""Viral Script Writer.

Replaces educational scripts with a high-retention conversion structure:
Hook → Pattern Interrupt → Story → Pain → Agitation → Solution → Proof → CTA

Optimized for scroll-stop, retention, and conversions.
Output directly consumable by Scene Director and MoneyPrinterTurbo.
"""

import json
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm, call_llm_json, now_iso, short_id, SCRIPTS_DIR


SCRIPT_TEMPLATE = """
Structure (exactly 8 sections, in order):

1. HOOK (1 sentence, max 10 words)
   - Stop-scroll. Counterintuitive. Specific. Numbers work.
   - Example: "This 2-breath pattern resets anxiety faster than meditation."

2. PATTERN INTERRUPT (1 sentence, max 12 words)
   - Break what they think they know. Contradict conventional wisdom.
   - Example: "Turns out, deep breathing isn't the answer."

3. STORY (2-3 sentences, max 30 words total)
   - Micro-story. Relatable. Creates identity hook.
   - Example: "I used to lie awake at 3am spiraling. Every single night."

4. PAIN (1-2 sentences, max 20 words)
   - Name the exact pain they feel. Make it visceral.
   - Example: "That tight chest. Racing thoughts. The feeling you're losing control."

5. AGITATION (1-2 sentences, max 20 words)
   - Make it worse. Amplify the consequence of NOT fixing this.
   - Example: "And it gets worse. Chronic stress rewires your brain for more anxiety."

6. SOLUTION (2-3 sentences, max 35 words)
   - The fix. Simple. Actionable. Science-backed (name the mechanism).
   - Example: "The physiological sigh: two quick inhales through your nose, then a long slow exhale. It reinflates collapsed air sacs in your lungs and signals your vagus nerve to calm down."

7. PROOF (1-2 sentences, max 20 words)
   - Social proof, authority, or mechanism proof.
   - Example: "Used by Navy SEALs. Backed by neuroscience. Works in 10 seconds."

8. CTA (1 sentence, max 15 words)
   - Direct command. Tell them exactly what to do.
   - Example: "Try it right now. Follow for more science-backed calm."
"""


class ViralScriptWriter:
    """Generates viral-optimized scripts using the Hook→PAS→CTA structure."""

    def __init__(self):
        self.id = short_id()

    def write(self, topic: str, platform: str, audience: str, hook: str = "",
              duration_s: int = 30, cta_override: str = "") -> dict:
        """Generate a viral-optimized script.

        Returns:
          - sections: dict with all 8 sections
          - full_script: the complete narrative
          - hook: the hook sentence
          - cta: the CTA sentence
          - metadata: generation metadata
        """
        prompt = f"""You are a viral content writer. Write a high-retention script optimized for {platform}.

TOPIC: {topic}
PLATFORM: {platform}
TARGET AUDIENCE: {audience}
DURATION: {duration_s} seconds (approx {(duration_s // 5) * 5} words at 150 wpm)
{f'HOOK TO USE: "{hook}"' if hook else 'Create your own scroll-stopping hook.'}
{f'CTA TO USE: "{cta_override}"' if cta_override else ''}

{SCRIPT_TEMPLATE}

Output EXACTLY this JSON structure — no markdown fences, no extra text:
{{
  "hook": "The scroll-stopping first line",
  "pattern_interrupt": "The belief-breaking second line",
  "story": "The micro-story",
  "pain": "The exact pain point",
  "agitation": "Why it gets worse without this fix",
  "solution": "The actionable fix with mechanism",
  "proof": "Social proof or authority",
  "cta": "The call to action",
  "full_script": "The ENTIRE script as ONE continuous paragraph (all 8 sections joined with spaces)",
  "estimated_duration_s": {duration_s}
}}

RULES:
- Every word must carry weight — no fluff, no filler
- Grade 5 reading level (short words, short sentences)
- Specific > generic ("Navy SEALs" not "experts", "10 seconds" not "quick")
- The hook MUST stop scroll in under 1 second
- The CTA MUST be a direct command
- Total script length must match the estimated duration_s (150 wpm)
- Return ONLY valid JSON"""

        raw = call_llm(prompt, task="scripting", temperature=0.8, max_tokens=4096)
        parsed = self._parse(raw)

        if not parsed or not parsed.get("full_script"):
            print(f"[VIRAL SCRIPT WRITER] LLM generation failed, using heuristic fallback")
            parsed = self._heuristic_script(topic, hook, platform, audience, duration_s, cta_override)

        parsed["metadata"] = {
            "topic": topic,
            "platform": platform,
            "audience": audience,
            "duration_s": duration_s,
            "generated_at": now_iso(),
            "writer_id": self.id,
        }

        return parsed

    def _parse(self, raw: Optional[str]) -> Optional[dict]:
        if not raw:
            return None
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n", 1)
            cleaned = lines[1] if len(lines) > 1 else cleaned
            cleaned = cleaned.rsplit("```", 1)[0].strip()
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start >= 0 and end > start:
            cleaned = cleaned[start:end+1]
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None

    def _heuristic_script(self, topic: str, hook: str, platform: str,
                          audience: str, duration_s: int, cta_override: str) -> dict:
        """Heuristic fallback script."""
        h = hook or f"Most people get {topic.lower()} wrong. Here's why."
        pi = f"Turns out, what you've been told about {topic.lower()} isn't the full story."
        story = "I discovered this after years of struggling with the same problem."
        pain = "That feeling of being stuck. The frustration of trying everything and nothing working."
        agi = "And it compounds. Every day you don't fix this, it gets harder."
        sol = f"Here's the solution: {topic.lower()}. It works because it targets the root cause directly."
        prf = "This is backed by peer-reviewed research and used by top performers."
        cta = cta_override or "Try it today. Your future self will thank you."

        sections = {
            "hook": h, "pattern_interrupt": pi, "story": story,
            "pain": pain, "agitation": agi, "solution": sol,
            "proof": prf, "cta": cta,
        }
        full = " ".join([h, pi, story, pain, agi, sol, prf, cta])
        sections["full_script"] = full
        sections["estimated_duration_s"] = duration_s
        return sections

    def write_script(self, script: dict, filename: Optional[str] = None) -> str:
        """Write script to disk. Returns file path."""
        if not filename:
            filename = f"script-{self.id}.json"
        path = SCRIPTS_DIR / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(script, f, indent=2, ensure_ascii=False)
        print(f"[VIRAL SCRIPT WRITER] Script written to {path}")
        return str(path)
