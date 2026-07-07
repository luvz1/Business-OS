# Migration Report — Platform-Specific Generators

> **Date:** 2026-06-24
> **Status:** ⚠️ Parallel deployment — feature flag OFF by default

---

## 1. Files Created

| # | File | Purpose |
|---|------|---------|
| 1 | `content_package/generators/__init__.py` | Package init + GeneratorRegistry |
| 2 | `content_package/generators/base.py` | PlatformGenerator abstract base class |
| 3 | `content_package/generators/pinterest_generator.py` | Pinterest pin generator |
| 4 | `content_package/generators/instagram_carousel_generator.py` | Instagram carousel generator |
| 5 | `content_package/generators/instagram_reel_generator.py` | Instagram reel generator |
| 6 | `content_package/generators/tiktok_generator.py` | TikTok video generator |
| 7 | `content_package/generators/youtube_short_generator.py` | YouTube Short generator |
| 8 | `content_package/generators/youtube_longform_generator.py` | YouTube Longform generator |
| 9 | `content_package/generators/reddit_generator.py` | Reddit post generator |
| 10 | `content_package/generators/quora_generator.py` | Quora answer generator |
| 11 | `content_package/generators/bluesky_generator.py` | Bluesky post generator |
| 12 | `content_package/generators/medium_generator.py` | Medium article generator |
| 13 | `content_package/generators/email_generator.py` | Email content generator |
| 14 | `Content/Editorial-Calendar/topics.json` | Editorial calendar seed data |
| 15 | `migration-report.md` | This file |

## 2. Files Modified

| # | File | Changes | Risk |
|---|------|---------|------|
| 1 | `content_package/schema.py` | Added `INSTAGRAM_CAROUSEL`, `INSTAGRAM_REEL`, `EMAIL` to PlatformType enum. Added `is_email` property. Added `non_legacy_platforms()` helper. Existing `INSTAGRAM` kept unchanged. | 🟢 Low — backward compatible, no deletions |
| 2 | `content_package/__init__.py` | Added `generators` package import and export | 🟢 Low — adds new export path |
| 3 | `content_package/generator.py` | Added `DeprecationWarning` at top of module. Added deprecation notice to docstring. | 🟢 Low — no behavioral change |
| 4 | `daily_content.py` | Added `USE_PLATFORM_GENERATORS = False` feature flag. Added editorial calendar reader. Added `--mode` flag for testing. Added `--calendar-status` flag. | 🟢 Low — default path unchanged |

## 3. Files NOT Modified (Backward Compatibility)

| File | Reason for No Change |
|------|---------------------|
| `content_package/engine.py` | validate(), save_to_queue(), blank_master() still used by legacy path |
| `content_package/publisher.py` | All adapters map by platform string — no schema change needed |
| `content_package/media_executor.py` | Works with MediaAssetPrompt list — unchanged |
| `Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py` | Reads same queue format — update later for new queue dirs |
| `Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py` | Supports WoopSocial platforms as-is |
| `content-hooks.md` | Shared by both ContentGenerator and new generators |
| `brand_style.json` | Read by base class |
| `activate_sequences.py` | Unrelated |
| `Products/Planned/tripwire-anxiety-toolkit.md` | Unrelated |

## 4. Backward Compatibility Risks

### 4.1 Schema Changes (Low Risk)

The `INSTAGRAM_CAROUSEL` and `INSTAGRAM_REEL` additions are purely additive. Code that iterates `PlatformType.all_platforms()` will now see 13 instead of 10 members. The existing `INSTAGRAM` type remains and functions identically.

**Potential issue areas:**
- `all_platforms()` iterates over all enum members — any code that iterates this to generate content will now produce 3 extra packages. The legacy `ContentGenerator` handles this correctly by having specific platform logic in `_build_body()`. But the old `generator.py` also calls `PlatformType` to fill per-platform hooks — the new types won't have entries in `PLATFORM_HOOK_SECTIONS`, so they'll fall through to fallback hooks.
- **Mitigation:** The legacy path (`USE_PLATFORM_GENERATORS = False`) doesn't use the new types. The new path uses `GeneratorRegistry._registry`, not enum iteration, so it gets exactly 11 generators.

### 4.2 Queue Output (Low Risk)

The new generators produce `PlatformPackage` objects with different `platform_key` values (e.g., `"instagram_carousel"` instead of `"instagram"`). The queue directory naming normalizes `_` to `-`, so:
- `instagram_carousel` → `instagram-carousel/`
- `instagram_reel` → `instagram-reel/`

**Existing publishers (daily_poster.py)** won't pick up these new directory names yet. They only read from `tiktok/`, `instagram/`, `pinterest/`, etc. The new queue dirs are additive — they don't break existing queue reads.

### 4.3 PlatformPackage Compatibility (Low Risk)

Both paths produce the same `PlatformPackage` dataclass type with the same fields. The queue writing function `_write_queue()` handles both. No change to `SerializedPlatformPackage`, `PublishConfig`, or `MediaAssetPrompt`.

## 5. Rollback Procedure

### To disable the new generators at any time:

**Step 1:** In `daily_content.py`, ensure:
```python
USE_PLATFORM_GENERATORS = False
```
This is the default. If changed to `True`, switch it back.

**Step 2:** If the new queue directories (e.g., `instagram-carousel/`, `youtube-short/`) were created and need to be removed:
```bash
# Remove queue directories with new platform names
python -c "
from pathlib import Path
import shutil
root = Path('Queue')
for d in root.iterdir():
    if d.is_dir() and any(
        name in d.name for name in ['instagram-carousel', 'instagram-reel',
                                     'youtube-short', 'youtube-longform', 'email']
    ):
        shutil.rmtree(d)
        print(f'Removed: {d}')
"
```

**Step 3:** Verify the legacy path works:
```bash
python daily_content.py --topic "Box Breathing" --dry-run
```

### To permanently revert to old architecture:

```bash
# Remove new generator files (safe — legacy ContentGenerator still functional)
python -c "
import shutil
from pathlib import Path
shutil.rmtree(Path('content_package/generators'))
print('Removed generators package')
"

# Restore __init__.py (remove generators import)
# (manual edit)
```

## 6. Verification Checklist

### Phase 1 — Schema (DONE)
- [x] `INSTAGRAM_CAROUSEL`, `INSTAGRAM_REEL`, `EMAIL` added to PlatformType
- [x] `INSTAGRAM` legacy type kept unchanged
- [x] `is_email` property added
- [x] `non_legacy_platforms()` helper added

### Phase 2 — Generators Created (DONE)
- [x] Base class with shared hooks, CTA, media prompt logic
- [x] PinterestGenerator
- [x] InstagramCarouselGenerator
- [x] InstagramReelGenerator
- [x] TikTokGenerator
- [x] YouTubeShortGenerator
- [x] YouTubeLongformGenerator
- [x] RedditGenerator
- [x] QuoraGenerator
- [x] BlueskyGenerator
- [x] MediumGenerator
- [x] EmailGenerator

### Phase 3 — Verification (RUN BEFORE SWITCHING FLAG)
- [ ] Each generator produces a valid PlatformPackage
- [ ] Each generator produces distinct hooks for the same topic
- [ ] Each generator has appropriate body length and format
- [ ] Each generator produces platform-appropriate CTA (or empty where needed)
- [ ] GeneratorRegistry.generate_all() returns 11 packages
- [ ] daily_content.py --mode new --dry-run produces expected output
- [ ] daily_content.py --mode legacy --dry-run produces expected output (still works)
- [ ] Queue output structure matches existing format (manifest.json, .md, .json)
- [ ] Editorial calendar reading and marking works

### Phase 4 — Switch Feature Flag
- [ ] All Phase 3 checks pass
- [ ] Change `USE_PLATFORM_GENERATORS = True` in daily_content.py
- [ ] Run with `--dry-run` for one topic
- [ ] Run full generation for one topic
- [ ] Queue directory contents match expectations
- [ ] Verify daily_poster.py can read the new queue dirs (or update it)

## 7. Architecture Summary

```
USE_PLATFORM_GENERATORS = False (CURRENT DEFAULT)
  └── ContentGenerator.generate()
       └── ContentEngine.derive_all()
            └── PlatformPackage x10 (legacy types only)
                 └── Queue/DAY-NNN/manifest.json

USE_PLATFORM_GENERATORS = True (AFTER VERIFICATION)
  └── GeneratorRegistry.generate_all()
       └── 11 platform-specific generators
            └── PlatformPackage x11 (including carousel, reel, email)
                 └── Queue/DAY-NNN/manifest.json
```

**Both paths produce identical queue output format.** Existing publishers (`daily_poster.py`) continue to work with legacy queue dirs. New queue dirs need publisher updates in a separate phase.
