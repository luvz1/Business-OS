# Creative Director — Consolidation Analysis

> **Purpose:** Document the current multi-file Creative Director architecture and recommend consolidation.
> **MED-010:** Creative Director logic split across 5+ files.
> **Date:** 2026-07-13

---

## Current Architecture

The Creative Department (`Businesses/Digital-Products-Business/Creative/`) has Creative Director logic spread across 5 separate "director" files:

| File | Role | Lines |
|------|------|-------|
| `director.py` | Core creative director — story approval, tone, brand alignment | Active |
| `hook_director.py` | Hook strategy — opens, attention grabs, hooks | Active |
| `retention_director.py` | Retention strategy — keep viewers watching | Active |
| `video_director.py` | Video production pipeline | Active |
| `visual_director.py` | Visual direction and style guidance | Active |

Plus 3 production files:
| File | Role |
|------|------|
| `renderer.py` | Core video/image rendering |
| `asset_generator.py` | Asset generation |
| `pinterest_renderer.py` | Pinterest-specific rendering |

## The Problem

1. **Fragmented orchestration** — There's no single "Creative Director" entry point. Each director file has its own logic and there's no unified `CreativeDirector` class that delegates to specialized sub-directors.
2. **Overlapping responsibilities** — `hook_director.py` and `retention_director.py` could be content strategy concerns. `visual_director.py` may overlap with Brand Department's visual identity work.
3. **Missing test coverage** — No `/tests/` directory.
4. **Documentation gap** — Only `ARCHITECTURE.md` and `README.md` exist; no individual file docs.

## Recommendation

Consolidate the 5 director files into a unified architecture:

```
Creative/
├── director.py           # Unified CreativeDirector class
│   ├── approve_story()   # Core story approval (from director.py)
│   ├── generate_hook()   # Hook strategy (from hook_director.py)
│   ├── plan_retention()  # Retention strategy (from retention_director.py)
│   ├── direct_video()    # Video direction (from video_director.py)
│   └── set_visual_style() # Visual direction (from visual_director.py)
├── renderer.py           # Core rendering engine
├── asset_generator.py    # Asset generation
├── pinterest_renderer.py # Pinterest-specific
├── styles.py             # Visual styles
├── script.py             # Script generation
├── storyboard.py         # Storyboarding
├── quality_scorer.py     # Quality scoring
├── provider.py           # Provider integrations
├── kie_integration.py    # K.I.E. integration
└── tests/                # Test directory
```

**Priority:** Low. The current fragmentation works but makes it harder to add new capabilities. Recommend consolidating when the next director type is added.

**Migration effort:** ~1 day to merge, refactor imports, and verify no regressions.
