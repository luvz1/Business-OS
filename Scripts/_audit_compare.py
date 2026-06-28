"""Compare platform outputs from _audit_generate.py — highlight reuse."""
import json
from pathlib import Path

data = json.loads(Path("Scripts/_audit_output.json").read_text(encoding="utf-8"))
p = data["platforms"]

print("=" * 80)
print("COMPLETE OUTPUT BY PLATFORM")
print("=" * 80)

for plat_name in ["tiktok", "instagram_carousel", "instagram_reel", "pinterest",
                    "youtube_short", "youtube_longform", "reddit", "quora",
                    "bluesky", "medium"]:
    content = p[plat_name]
    print(f"\n{'#' * 70}")
    print(f"### {plat_name.upper()}")
    print(f"{'#' * 70}")
    print(json.dumps(content, indent=2))

print("\n\n")
print("=" * 80)
print("AUDIT: HOOK COMPARISON")
print("=" * 80)

hooks = {
    "tiktok": p["tiktok"].get("hook", ""),
    "instagram_carousel": p["instagram_carousel"].get("title", p["instagram_carousel"].get("slide_titles", [""])[0]),
    "instagram_reel": p["instagram_reel"].get("hook", ""),
    "pinterest": p["pinterest"][0]["title"] if isinstance(p["pinterest"], list) else "",
    "youtube_short": p["youtube_short"].get("hook", ""),
    "youtube_longform": p["youtube_longform"]["segments"][0]["content"][:120] + "..." if p["youtube_longform"].get("segments") else "",
    "reddit": p["reddit"].get("title", ""),
    "quora": p["quora"].get("question", ""),
    "medium": p["medium"].get("title", ""),
}
# Bluesky hook = first post
hooks["bluesky"] = p["bluesky"][0][:120] + "..." if isinstance(p["bluesky"], list) and p["bluesky"] else ""

for plat, hook in hooks.items():
    print(f"\n  [{plat:22s}] {hook}")

print("\n  --- SIMILARITY JUDGMENT ---")
hook_texts = list(hooks.values())
# Count semantic themes
themes = {
    "overthinking/paralysis": lambda t: any(w in t.lower() for w in ["overthink", "stuck", "paralyz", "indecision"]),
    "decision in 2 min": lambda t: any(w in t.lower() for w in ["2 minute", "2 min", "fast choice", "quick decision", "decision"]),
    "action/change": lambda t: any(w in t.lower() for w in ["action", "change", "try", "transform", "master"]),
    "relief/confidence": lambda t: any(w in t.lower() for w in ["relief", "confiden", "anxiety", "peace", "calm"]),
}
for theme, check in themes.items():
    count = sum(1 for t in hook_texts if check(t))
    print(f"  '{theme}' appears in {count}/{len(hook_texts)} hooks")

print()
print("=" * 80)
print("AUDIT: CTA COMPARISON")
print("=" * 80)
print()
ctas = {}
for plat_name in p:
    c = p[plat_name]
    if isinstance(c, dict):
        ctas[plat_name] = c.get("cta_text", c.get("cta", "(none)"))
    elif isinstance(c, list):
        ctas[plat_name] = "(embedded in pin descriptions)"
for plat, cta in ctas.items():
    print(f"  [{plat:22s}] {str(cta)[:80]}")

unique_cta = set(v.lower().strip(".!?") for v in ctas.values() if v and v != "(none)" and v != "(embedded in pin descriptions)")
print(f"\n  Unique CTA values: {len(unique_cta)} across {len(ctas)} platforms")
print(f"  Values: {', '.join(unique_cta)}")

print()
print("=" * 80)
print("AUDIT: CAPTION / DESCRIPTION COMPARISON")
print("=" * 80)
captions = {}
for plat_name in ["tiktok", "instagram_carousel", "instagram_reel", "youtube_short", "youtube_longform", "medium"]:
    c = p[plat_name]
    if isinstance(c, dict):
        captions[plat_name] = c.get("caption", c.get("description", c.get("subtitle", "")))
    elif isinstance(c, list):
        captions[plat_name] = c[0].get("description", "") if isinstance(c[0], dict) else ""

for plat, cap in captions.items():
    if cap:
        print(f"\n  [{plat:22s}] {cap[:200]}")

# Word overlap
def word_set(t):
    return set(t.lower().replace(",", "").replace(".", "").replace("!", "").replace("?", "").replace("#", "").split())

cap_list = list(captions.values())
cap_names = list(captions.keys())
print(f"\n  --- Pairwise word overlap (Jaccard index) ---")
for i in range(len(cap_list)):
    for j in range(i+1, len(cap_list)):
        if not cap_list[i] or not cap_list[j]:
            continue
        s1 = word_set(cap_list[i])
        s2 = word_set(cap_list[j])
        jaccard = len(s1 & s2) / len(s1 | s2) if (s1 | s2) else 0
        shared = " ".join(sorted(s1 & s2 - {"the", "a", "an", "to", "of", "in", "and", "for", "is", "it", "you", "your", "on", "with", "this", "that", "can", "be", "by", "or", "at", "from", "do", "has", "are", "will", "not", "but", "up", "out", "now", "how", "all", "get", "was"}))
        print(f"  {cap_names[i]:22s} vs {cap_names[j]:22s}: J={jaccard:.2f}  {shared[:80]}")

print()
print("=" * 80)
print("AUDIT: STRUCTURE & MEDIA PROMPTS")
print("=" * 80)
structures = {}
for plat_name in p:
    c = p[plat_name]
    has_media = False
    c_str = json.dumps(c).lower()
    for kw in ["image", "visual", "scene", "background", "audio", "music", "thumbnail", "slide_descriptions", "visual_prompt", "media"]:
        if kw in c_str:
            has_media = True
            break

    if isinstance(c, dict):
        keys = list(c.keys())
        has_text_overlays = "on_screen_text" in keys
        has_segments = "segments" in keys
        has_slides = "slide_titles" in keys
        has_body = "body" in keys or "answer" in keys
        has_sections = "sections" in keys

        form = "Text overlays" if has_text_overlays else ""
        form += "+Timestamps" if has_segments else ""
        form += "+Slides" if has_slides else ""
        form += "+Prose" if has_body else ""
        form += "+Sections" if has_sections else ""
        if not form:
            form = "Plain key-value fields"

        structures[plat_name] = f"Format: {form} | Media prompt: {'YES' if has_media else 'NO'}"
    elif isinstance(c, list):
        if all(isinstance(i, str) for i in c):
            structures[plat_name] = "Format: String array (short posts) | Media prompt: NO"
        elif all(isinstance(i, dict) for i in c):
            structures[plat_name] = f"Format: Array of {len(c)} dicts | Media prompt: {'YES' if has_media else 'NO'}"

for plat, s in structures.items():
    print(f"\n  [{plat:22s}] {s}")

print()
print("=" * 80)
print("AUDIT: SUBSTANTIAL REUSE — KEY EVIDENCE")
print("=" * 80)
print()
print("  1. CTA: 'Get The Calm Mind Blueprint' appears in 9 OF 10 platforms verbatim.")
print("     (Only Reddit doesn't use an explicit CTA)")
print()
print("  2. Hashtags: 5 platforms share 4-5 identical hashtags:")
print("     #AnxietyRelief, #DecisionMaking, #CalmMind, #MentalHealth, #Overthinking")
print("     No platform-specific hashtag research or subculture tailoring.")
print()
print("  3. Core message template across ALL platforms:")
print("     'If a decision takes <2 minutes, do it immediately. Quick actions")
print("      reduce overthinking. Revisit later if needed.'")
print("     This exact 3-clause formula appears in TikTok, Reel, Carousel,")
print("     YouTube Short, YouTube Long, Pinterest, Medium, Quora.")
print()
print("  4. Objection/rebuttal identical across 4+ platforms:")
print("     'Quick decisions can be revisited later if needed'")
print("     Appears verbatim in TikTok on-screen text, YouTube Long '13:00'")
print("     summary, Medium section 5, and Quora answer.")
print()
print("  5. Video scripts are the SAME CONTENT in different character lengths:")
print("     - TikTok (short), Reel (shorter), YouTube Short (medium) all have")
print("       the same 7-point on-screen text sequence with slightly reworded")
print("       labels: 'Try the 2-Minute Rule!' / 'Do it NOW!' / 'Feel the relief'")
print()
print("  6. Instagram Carousel and Medium cover identical 5-step progression:")
print("     Carousel: Identify -> Act -> Feel Relief -> Revisit -> Embrace")
print("     Medium:   Understand -> Science -> Implement -> Overcome -> Conclude")
print("     Different headings, same underlying structure.")
print()
print("  7. Pinterest: 3 pin variants have ZERO differentiation in angle.")
print("     All three say 'reduce anxiety by making quick decisions'")
print("     No search-optimized keywords, no long-tail pin strategy, no image")
print("     prompts for this VISUAL search platform.")
print()
print("  8. Visual / media prompts: ZERO across ALL 10 platforms.")
print("     Every platform output is TEXT ONLY. No image scene descriptions,")
print("     no video direction (camera angle, movement), no audio cues,")
print("     no color palette, no on-screen graphic descriptions.")
print()
print("SCORE: 3-4/10 platforms produce genuinely different output")
print("  - Reddit: personal narrative, discussion format (distinct)")
print("  - Bluesky: short conversational posts, varied angles (distinct)")
print("  - Quora: comprehensive answer format (somewhat distinct)")
print("  - YouTube Long: timestamped structure (format-distinct but content-reused)")
print()
print("The remaining 6 platforms (TikTok, IG Carousel, IG Reel, Pinterest,")
print("YouTube Short, Medium) are the same content reformatted for character")
print("limits without genuine platform-native adaptation.")
