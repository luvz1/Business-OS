# 🧠 Publishing Agent — Memory

> **Purpose:** Persistent context and learned information for the Publishing Agent.
> **Owner:** Infrastructure-Agent

---

## Platform Configuration

### WoopSocial Account IDs
- Instagram: `141831129308069888` (username: dcalmmind)
- Pinterest: `141088766566596608` (username: thecalmmindz)
- TikTok: `141093572425285632` (username: thecalmmindz)

### Pinterest Boards
- anxiety-tools: `1095641484287491722`
- profile: `1095641484287491983`
- understanding-anxious-brain: `1095641484287505173`

### Fallback Media IDs
- `141835084641599488`
- `141303011732357120`

## Publishing Schedule (4-Cycle)

| Cycle | Time | Name | Platforms |
|-------|------|------|-----------|
| 1 | 12:00 | Midday Visuals | TikTok, Pinterest |
| 2 | 15:00 | Afternoon Engagement | Instagram, Reddit |
| 3 | 18:00 | Evening Discussion | Bluesky, Quora |
| 4 | 21:00 | Night Long-Form | Reddit |

## Platform Groups

| Group | Method | Platforms |
|-------|--------|-----------|
| API (WoopSocial) | `woopsocial.py` | tiktok, instagram, instagram_story, pinterest |
| Browser (Playwright) | browser_*.py | reddit, bluesky, quora |
| API (Not Yet Implemented) | *_api.py | medium, youtube, x_twitter |

## Known Issues

- Medium, YouTube, X/Twitter publishers are stubs — return "not_implemented"
- Browser automation requires saved login state in `state/browser_state/`
- Pinterest posting requires a board ID in the bundle
- TikTok branded content flags may affect organic reach

## Integration Points

- **Consumes:** PlatformPackage bundles from `Queue/<day>/bundles/` (Content Agent)
- **Consumes:** Media IDs from `Queue/<day>/media-ids.json` (Media Agent)
- **Produces:** Publish results to `Analytics/posting-logs/publish-log.jsonl`
- **Produces:** Cycle completion to `state/cycles.jsonl`
- **Orchestrated by:** Engine/orchestrator.py
