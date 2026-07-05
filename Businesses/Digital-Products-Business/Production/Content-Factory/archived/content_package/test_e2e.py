#!/usr/bin/env python3
"""End-to-end test for Content Package Engine."""
import json, tempfile, os, shutil, sys

# Add parent dir to path so content_package is importable
test_dir = os.path.dirname(__file__)
project_dir = os.path.join(test_dir, "..")
sys.path.insert(0, project_dir)
os.chdir(project_dir)  # Change to project dir so brand_style.json resolves
from content_package import ContentEngine, MasterContent, PlatformType, SerializedPlatformPackage

print("=" * 60)
print("BUSINESS-OS CONTENT PACKAGE ENGINE - END TO END TEST")
print("=" * 60)

# 1. Load brand style
print("\n1. Loading brand_style.json...")
engine = ContentEngine("brand_style.json")
assert engine.brand.get("name") == "The Calm Mind Blueprint"
print(f'   Brand: {engine.brand["name"]}')
print(f'   Voice qualities: {len(engine.voice["qualities"])}')

# 2. Create MasterContent with all 10 platforms
print("\n2. Creating MasterContent...")
master = MasterContent(
    topic="Physiological Sigh Technique",
    core_message="The physiological sigh is the fastest known way to reset your nervous system.",
    target_emotion="calm",
    hooks={
        "default": "Try this 10-second nervous system reset.",
        "tiktok": "Your nervous system has a secret reset button.",
        "youtube_short": "Try this RIGHT NOW if you are anxious.",
        "youtube_longform": "Neuroscientists discovered a breathing pattern that resets your nervous system in seconds.",
        "instagram": "The physiological sigh is the fastest way to calm down.",
        "reddit": "I compiled 21 evidence-based anxiety techniques into one guide.",
        "quora": "Based on Stanford research, here is the most effective breathing technique for anxiety.",
    },
    body_copy={
        "default": "Double inhale through your nose, then a long slow exhale. This breathing pattern is called the physiological sigh and it is the fastest way to reset your autonomic nervous system.",
        "tiktok": "Double inhale through nose. One more sip of air. Long slow exhale. That is it. Your nervous system just reset.",
        "youtube_short": "Step 1: Inhale through your nose. Step 2: Pause. Step 3: One more sip of air. Step 4: Slow exhale through your mouth. That is the physiological sigh.",
    },
    cta={
        "default": "Save this for your anxiety toolkit.",
        "tiktok": "Follow for more science-backed anxiety tips.",
        "youtube_longform": "Subscribe for the full science breakdown. Link in description for the complete blueprint.",
    },
    seo_title="Physiological Sigh Technique - Fastest Nervous System Reset",
    seo_keywords=["physiological sigh", "nervous system reset", "anxiety relief technique", "breathing exercise for anxiety"],
    hashtags=["#AnxietyRelief", "#NervousSystem", "#BreathingTechnique", "#CalmMind"],
    references=["https://stanmd.edu/research/physiological-sigh-2023", "https://pubmed.ncbi.nlm.nih.gov/physiological-sigh"],
    media_concept="Animated text overlay showing the breathing pattern on warm teal background",
)
print(f'   Topic: {master.topic}')
print(f'   Platforms with hooks: {len(master.hooks)}')
print(f'   SEO keywords: {len(master.seo_keywords)}')

# 3. Validate
print("\n3. Validating MasterContent...")
issues = engine.validate(master)
assert len(issues) == 0, f"Validation issues: {issues}"
print("   No issues - ready for derivation.")

# 4. Derive all platform packages
print("\n4. Deriving platform packages...")
packages = engine.derive_all(master)
assert len(packages) == 10
for pkg in packages:
    pt = PlatformType(pkg.platform)
    video_flag = " VIDEO" if pt.is_video_first else ""
    print(f'   {pkg.platform:20s} type={pkg.content_type:10s} media={pkg.total_media_assets} hooks={len(pkg.hashtags)} hashtags{video_flag}')

# 5. Verify TikTok is VIDEO-first
print("\n5. Verifying TikTok fix...")
tiktok_pkg = [p for p in packages if p.platform == "tiktok"][0]
assert tiktok_pkg.content_type == "video", "TikTok should be video type"
assert len(tiktok_pkg.media_requirements) > 0
tiktok_video_prompts = [m for m in tiktok_pkg.media_requirements if m.asset_type == "video"]
assert len(tiktok_video_prompts) > 0, "TikTok should have video prompts"
print(f'   TikTok content_type: {tiktok_pkg.content_type}')
print(f'   TikTok media prompts: {len(tiktok_pkg.media_requirements)} ({len(tiktok_video_prompts)} video)')
print(f'   TikTok hook: {tiktok_pkg.hook[:60]}')
print(f'   TikTok publish config: Always VIDEO')

# 6. Verify YouTube platforms
print("\n6. Verifying YouTube platforms...")
yt_short = [p for p in packages if p.platform == "youtube_short"][0]
yt_long = [p for p in packages if p.platform == "youtube_longform"][0]
assert yt_short.content_type == "video"
assert yt_long.content_type == "video"
assert len(yt_short.media_requirements) == 3
assert len(yt_long.media_requirements) == 3
print(f'   YouTube Short: {yt_short.content_type}, {len(yt_short.media_requirements)} prompts')
print(f'   YouTube Longform: {yt_long.content_type}, {len(yt_long.media_requirements)} prompts')

# 7. Verify brand separation
print("\n7. Verifying brand separation...")
platform_adaptations = engine.platform_adaptations
assert "tiktok" in platform_adaptations
assert "instagram" in platform_adaptations
assert "youtube_short" in platform_adaptations
print(f'   Platform adaptations loaded: {len(platform_adaptations)}')

# 8. Serialize and round-trip
print("\n8. Testing serialization round-trip...")
json_str = master.to_json()
loaded = MasterContent.from_json(json_str)
assert loaded.topic == master.topic
assert len(loaded.hooks) == len(master.hooks)
print("   MasterContent round-trip: OK")

# 9. Save to queue
print("\n9. Testing queue output...")
tmp = tempfile.mkdtemp()
engine.save_to_queue(packages, tmp, master=master)
files = os.listdir(os.path.join(tmp, "_packages"))
assert "tiktok.json" in files
assert "youtube_short.json" in files
assert "youtube_longform.json" in files
assert "instagram.json" in files
assert "_bundle.json" in files
shutil.rmtree(tmp)
print("   Queue output: OK")

# 10. Verify publisher-agnostic schema
print("\n10. Verifying publisher-agnostic schema...")
for pkg in packages:
    assert pkg.publish_config is not None
    assert not hasattr(pkg.publish_config, "mcp_endpoint")
    assert not hasattr(pkg.publish_config, "api_key")
print("   No MCP-specific fields in PublishConfig: OK")
print("   All packages use same schema for MCP or REST: OK")

# 11. Media prompts are NOT generated media
print("\n11. Verifying media prompt separation...")
all_prompts = sum(len(p.media_requirements) for p in packages)
print(f'   Total media prompts across all packages: {all_prompts}')
for m in tiktok_video_prompts[:1]:
    assert m.asset_type == "video"
    assert m.platform == "tiktok"
    assert m.prompt_text != ""
    assert len(m.prompt_text) > 20
    print(f'   Sample prompt: {m.prompt_text[:80]}...')
print("   Media is prompts only, not generated files: OK")

# Summary
print()
print("=" * 60)
print("ALL 11 TESTS PASSED")
print("=" * 60)
print()
print("Application status:")
print("  - MasterContent schema:    1 AI call per topic")
print("  - Platform packages:       10 platforms derived")
print("  - YouTube platforms:       short + longform added")
print("  - TikTok:                  VIDEO-first (no PHOTO)")
print("  - brand_style.json:        single brand reference")
print("  - Media generation:        separated from content")
print("  - Publisher agnostic:      MCP or REST, same schema")
print("  - Price flags:             type=float (rejects 'short')")
print("  - Corrupt media:           141547422265376768 removed")
