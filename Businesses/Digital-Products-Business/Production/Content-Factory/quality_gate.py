"""Content Quality Gate 2.0.

Scores generated content on 9 dimensions (6 core + 3 revenue-critical):
  - Hook Strength (0.20)
  - Curiosity (0.10)
  - Retention (0.15)
  - Emotional Impact (0.10)
  - Shareability (0.10)
  - Purchase Intent (0.10)
  - AUTHORITY (0.10) — NEW — Does the content establish credibility?
    Cites sources, uses precise terms, expert positioning
  - PRODUCT_RELEVANCE (0.05) — NEW — Does it naturally lead toward
    the paid offer? Topic-offer fit, solution framing
  - CONVERSION_POTENTIAL (0.10) — NEW — Will it actually convert?
    Urgency, specificity of CTA, friction reduction

Minimum publish threshold: 8.0/10
Auto-rewrites and rescales up to 3 attempts if below threshold.
"""

import json
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import (
    call_llm, call_llm_json, now_iso, short_id, safe,
    PUBLISH_THRESHOLD, REWRITE_MAX_ATTEMPTS,
    QUALITY_DIMENSIONS, DIMENSION_WEIGHTS,
)


class QualityGate:
    """Scores content quality and enforces publish threshold with auto-rewrite."""

    def __init__(self):
        self.id = short_id()
        self.results_log = []

    def score(self, hook: str, body: str, cta: str, platform: str,
              topic: str, content_id: str = "") -> dict:
        """Score a piece of content on all 6 dimensions.

        Returns a dict with:
          - dimension_scores: per-dimension scores (0-10)
          - composite: weighted average (0-10)
          - pass_threshold: bool (composite >= 8.0)
          - breakdown: per-dimension reasoning
        """
        prompt = f"""You are a rigorous content quality auditor. Score this content on a scale of 0-10 for each dimension.

CONTENT:
Topic: {topic}
Platform: {platform}
Hook: {hook}
Body: {body[:500]}
CTA: {cta}

SCORING RUBRIC:

1. hook_strength (weight: 0.25) — Does the hook stop scroll? Is it specific, counterintuitive, numbered?
   - 9-10: Scroll-stopping, specific, creates curiosity gap instantly
   - 7-8: Strong hook, mildly specific, decent curiosity
   - 5-6: OK hook, generic, moderate interest
   - 3-4: Weak hook, no specificity, easy to scroll past
   - 1-2: Not a hook, no attention capture

2. curiosity (weight: 0.15) — Does it create an information gap? Does the viewer NEED to know what happens next?
   - 9-10: Irresistible curiosity gap, must-watch
   - 7-8: Strong curiosity, want to see more
   - 5-6: Moderate curiosity, mild interest
   - 3-4: Low curiosity, easy to swipe away
   - 1-2: No curiosity, predictable

3. retention (weight: 0.20) — Does the pacing, structure, and value density keep viewers watching?
   - 9-10: Perfect pacing, every second delivers value
   - 7-8: Good flow, minor lulls
   - 5-6: OK structure, some slow points
   - 3-4: Pacing issues, loses attention
   - 1-2: Poor retention, boring

4. emotional_impact (weight: 0.15) — Does it evoke urgency, relief, awe, or relatability?
   - 9-10: Strong emotional arc, visceral reaction
   - 7-8: Clear emotional hook, feels genuine
   - 5-6: Some emotional resonance, a bit flat
   - 3-4: Minimal emotional connection
   - 1-2: No emotional impact

5. shareability (weight: 0.15) — Would someone share this? Does it reinforce identity or provide practical value?
   - 9-10: Highly shareable, identity-reinforcing, practical value
   - 7-8: Good share potential
   - 5-6: Moderate, might share if relevant
   - 3-4: Low shareability, forgettable
   - 1-2: Not shareable

6. purchase_intent (weight: 0.10) — Does it drive desire for a solution? Is the CTA compelling?
   - 9-10: Strong purchase desire, compelling CTA
   - 7-8: Clear solution desire, good CTA
   - 5-6: Mild interest, average CTA
   - 3-4: Weak purchase intent, poor CTA
   - 1-2: No purchase intent

7. authority (weight: 0.10) — Does the content establish credibility and expertise?
   - 9-10: Cites research/neuroscience/studies, uses precise terminology, expert tone
   - 7-8: References credible sources, sounds knowledgeable
   - 5-6: Generic but correct information
   - 3-4: Vague claims, no evidence markers
   - 1-2: No authority, sounds amateur

8. product_relevance (weight: 0.05) — Does the topic naturally lead toward the paid offer?
   - 9-10: Topic IS the offer problem — viewer needs exactly what we sell
   - 7-8: Strong topical bridge to solution
   - 5-6: Moderate relevance, could go either way
   - 3-4: Weak connection to offer
   - 1-2: No relevance to any product

9. conversion_potential (weight: 0.10) — Will this content actually convert viewers?
    - 9-10: Clear urgency, specific CTA, low friction, high desire
    - 7-8: Good conversion elements, solid CTA
    - 5-6: Decent CTA, some friction
    - 3-4: Weak CTA, high friction, no urgency
    - 1-2: No conversion path

Output ONLY this JSON (no markdown, no extra text):
{{
  "dimension_scores": {{
    "hook_strength": {{"score": 0, "reasoning": "..."}},
    "curiosity": {{"score": 0, "reasoning": "..."}},
    "retention": {{"score": 0, "reasoning": "..."}},
    "emotional_impact": {{"score": 0, "reasoning": "..."}},
    "shareability": {{"score": 0, "reasoning": "..."}},
    "purchase_intent": {{"score": 0, "reasoning": "..."}},
    "authority": {{"score": 0, "reasoning": "..."}},
    "product_relevance": {{"score": 0, "reasoning": "..."}},
    "conversion_potential": {{"score": 0, "reasoning": "..."}}
  }},
  "composite_score": 0.0,
  "verdict": "publish|rewrite|discard",
  "improvement_feedback": "Specific suggestions for rewriting to reach 8.0+"
}}

BE STRICT. 8.0 should mean "exceptional, publish-ready content."
Score honestly — mediocre content gets mediocre scores."""

        raw = call_llm(prompt, task="strategy", temperature=0.3, max_tokens=4096)
        result = self._parse(raw)

        if not result:
            print(f"[QUALITY GATE] LLM scoring failed, using heuristic scoring")
            result = self._heuristic_score(hook, body, cta)

        # Ensure all fields
        dims = result.get("dimension_scores", {})
        for d in QUALITY_DIMENSIONS:
            if d not in dims:
                dims[d] = {"score": 5, "reasoning": "Heuristic estimate"}

        # Calculate composite
        composite = 0.0
        for dim, weight in DIMENSION_WEIGHTS.items():
            dim_data = dims.get(dim, {})
            score = dim_data.get("score", 5) if isinstance(dim_data, dict) else 5
            composite += score * weight

        result["composite_score"] = round(composite, 2)
        result["pass_threshold"] = composite >= PUBLISH_THRESHOLD
        result["threshold"] = PUBLISH_THRESHOLD
        result["content_id"] = content_id
        result["topic"] = topic
        result["platform"] = platform
        result["hook"] = hook
        result["scored_at"] = now_iso()
        result["gate_id"] = self.id

        return result

    def verify_and_rewrite(self, hook: str, body: str, cta: str, platform: str,
                           topic: str, content_id: str = "",
                           max_rewrites: int = REWRITE_MAX_ATTEMPTS) -> dict:
        """Score content. If below threshold, rewrite and rescore up to max_rewrites times.

        Returns the final score result with the rewritten content.
        """
        current_hook, current_body, current_cta = hook, body, cta
        final = None
        attempts = 0

        while attempts <= max_rewrites:
            result = self.score(
                current_hook, current_body, current_cta,
                platform, topic, f"{content_id}-v{attempts}"
            )
            self.results_log.append(result)

            score = result.get("composite_score", 0)
            passed = result.get("pass_threshold", False)
            feedback = result.get("improvement_feedback", "")

            print(f"[QUALITY GATE] Attempt {attempts + 1}: composite={score:.2f}/10 "
                  f"({'PASS' if passed else f'FAIL (need {PUBLISH_THRESHOLD})'})")

            if passed:
                final = result
                final["rewrite_attempts"] = attempts
                break

            if attempts >= max_rewrites:
                print(f"[QUALITY GATE] Max rewrites ({max_rewrites}) reached. "
                      f"Accepting best score: {score:.2f}/10")
                final = result
                final["rewrite_attempts"] = attempts
                final["maxed_out"] = True
                break

            # Rewrite based on feedback
            print(f"[QUALITY GATE] Rewriting... feedback: {safe(feedback[:100])}...")
            rewritten = self._rewrite(
                current_hook, current_body, current_cta,
                topic, platform, feedback
            )
            if rewritten:
                current_hook = rewritten.get("hook", current_hook)
                current_body = rewritten.get("body", current_body)
                current_cta = rewritten.get("cta", current_cta)
            attempts += 1

        if not final:
            final = result

        final["final_hook"] = current_hook
        final["final_body"] = current_body
        final["final_cta"] = current_cta
        return final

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

    def _rewrite(self, hook: str, body: str, cta: str, topic: str,
                 platform: str, feedback: str) -> Optional[dict]:
        """Rewrite content based on quality gate feedback."""
        prompt = f"""Rewrite this content to improve its quality score.

TOPIC: {topic}
PLATFORM: {platform}

CURRENT HOOK: {hook}
CURRENT BODY: {body[:400]}
CURRENT CTA: {cta}

FEEDBACK TO ADDRESS: {feedback}

Output JSON:
{{
  "hook": "Improved hook (specific, counterintuitive, scroll-stopping)",
  "body": "Improved body (tighter, more valuable, better pacing)",
  "cta": "Improved CTA (more compelling, action-oriented)"
}}

Return ONLY valid JSON, no markdown fences."""
        raw = call_llm(prompt, task="scripting", temperature=0.8, max_tokens=2048)
        return self._parse(raw)

    def _heuristic_score(self, hook: str, body: str, cta: str) -> dict:
        """Heuristic scoring fallback using keyword analysis."""
        hook_len = len(hook.split())
        body_len = len(body.split())
        cta_len = len(cta.split())

        # Hook strength: presence of numbers, questions, power words
        hook_power_words = ["you", "your", "stop", "never", "why", "how", "secret",
                           "truth", "revealed", "minutes", "seconds", "days", "free",
                           "because", "before", "after", "simple", "easy"]
        hook_score = min(10, 5 + sum(2 for w in hook_power_words if w in hook.lower())
                         + (2 if any(c.isdigit() for c in hook) else 0)
                         + (1 if hook_len <= 12 else 0))

        # Curiosity: questions, cliffhangers, information gap
        curiosity_words = ["why", "how", "what", "secret", "truth", "really",
                          "actually", "happens", "reason", "because"]
        curiosity_score = min(10, 4 + sum(1.5 for w in curiosity_words if w in (hook + body).lower()))

        # Retention: body length and structure
        retention_score = min(10, 5 + (1 if 30 <= body_len <= 80 else 0)
                              + (1 if hook_len <= 15 else 0)
                              + (1 if cta_len <= 20 else 0))

        # Emotional impact
        emotion_words = ["anxiety", "stress", "calm", "peace", "relief", "panic",
                        "overwhelm", "control", "power", "transform", "change",
                        "struggle", "pain", "suffer", "free", "breakthrough"]
        emotion_score = min(10, 4 + sum(1.5 for w in emotion_words if w in (hook + body).lower()))

        # Shareability
        share_words = ["try", "share", "tag", "save", "follow", "subscribe",
                      "friend", "someone", "anyone", "everyone"]
        share_score = min(10, 3 + sum(1 for w in share_words if w in (hook + body + cta).lower()))

        # Purchase intent
        purchase_words = ["get", "download", "free", "toolkit", "guide", "course",
                         "program", "access", "unlock", "start", "today", "now",
                         "link in bio", "gumroad", "product"]
        purchase_score = min(10, 2 + sum(1.5 for w in purchase_words if w in (body + cta).lower()))

        # Authority: presence of scientific/credible language
        authority_words = ["research", "study", "neuroscience", "science", "evidence",
                          "data", "clinical", "doctor", "expert", "published", "journal",
                          "psychology", "biology", "physiology", "proven", "studies show"]
        authority_score = min(10, 3 + sum(1.5 for w in authority_words if w in (hook + body).lower())
                              + (2 if any(w in (hook + body).lower() for w in ["research", "study", "neuroscience"]) else 0))

        # Product relevance: does the content relate to our nervous system regulation offer
        nsr_words = ["nervous system", "anxiety", "stress", "calm", "regulation", "vagus",
                    "breath", "breathing", "sigh", "reset", "overwhelm", "panic",
                    "relaxation", "somatic", "sensory", "grounding"]
        product_relevance_score = min(10, 2 + sum(2 for w in nsr_words if w in (hook + body).lower()))

        # Conversion potential: CTA clarity, urgency, specificity
        conversion_words = ["free", "download", "get", "toolkit", "guide", "link in bio",
                           "click", "start", "today", "now", "limited", "access"]
        cta_specificity = sum(1.5 for w in conversion_words if w in cta.lower())
        conversion_score = min(10, 3 + int(cta_specificity)
                               + (2 if "free" in cta.lower() else 0)
                               + (1 if len(cta.split()) <= 25 else 0))

        dims = {
            "hook_strength": {"score": int(hook_score), "reasoning": "Heuristic: word count + power words + numbers"},
            "curiosity": {"score": int(curiosity_score), "reasoning": "Heuristic: curiosity gap keywords"},
            "retention": {"score": int(retention_score), "reasoning": "Heuristic: length and structure analysis"},
            "emotional_impact": {"score": int(emotion_score), "reasoning": "Heuristic: emotional keyword density"},
            "shareability": {"score": int(share_score), "reasoning": "Heuristic: share-action keywords"},
            "purchase_intent": {"score": int(purchase_score), "reasoning": "Heuristic: purchase keyword analysis"},
            "authority": {"score": int(authority_score), "reasoning": "Heuristic: scientific/credible language detection"},
            "product_relevance": {"score": int(product_relevance_score), "reasoning": "Heuristic: topic-offer keyword overlap"},
            "conversion_potential": {"score": int(conversion_score), "reasoning": "Heuristic: CTA specificity + urgency"},
        }

        composite = sum(
            dims[d]["score"] * DIMENSION_WEIGHTS[d]
            for d in QUALITY_DIMENSIONS
        )

        return {
            "dimension_scores": dims,
            "composite_score": round(composite, 2),
            "verdict": "publish" if composite >= PUBLISH_THRESHOLD else "rewrite",
            "improvement_feedback": "Heuristic: add specificity, power words, and emotional triggers",
        }

    def report(self) -> str:
        """Generate quality gate report."""
        lines = []
        lines.append("=" * 60)
        lines.append("CONTENT QUALITY GATE REPORT")
        lines.append("=" * 60)
        for i, r in enumerate(self.results_log):
            lines.append(f"\n--- Run {i + 1} ---")
            lines.append(f"  Content: {r.get('content_id', 'N/A')}")
            lines.append(f"  Composite: {r.get('composite_score', 0):.2f}/10")
            lines.append(f"  Pass: {'[PASS]' if r.get('pass_threshold') else '[FAIL]'}")
            lines.append(f"  Hook: {safe(r.get('hook', '')[:60])}...")
            dims = r.get("dimension_scores", {})
            for d in QUALITY_DIMENSIONS:
                s = dims.get(d, {})
                score = s.get("score", 0) if isinstance(s, dict) else 0
                bars = "#" * int(score) + "." * (10 - int(score))
                lines.append(f"    {d:20s} {bars} {score}/10")
        return "\n".join(lines)
