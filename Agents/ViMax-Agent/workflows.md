# ViMax-Agent — Workflows

> **Purpose:** Standard operating workflows for ViMax video generation.
> **Owner:** Production Department

## Workflow 1: Content Factory → ViMax Video

**Trigger:** Content Factory pipeline reaches Step 7 with `generate_video=True` and ViMax is enabled.

**Steps:**

1. **Receive Script** — Content Factory passes `full_script`, `topic`, `platform`, `duration_s`, `style`
2. **Construct ViMax Input** — `VimaxBridge.render_script()` converts flat narration to screenplay format
3. **Configure Pipeline** — Loads `script2video.local.yaml` with OpenRouter providers
4. **Map Environment** — Sets `OPENAI_API_KEY` = `OPENROUTER_API_KEY` for LangChain compatibility
5. **Run Script2Video Pipeline**:
   - Character extraction (from adapted script)
   - Character portrait generation (3 views per character)
   - Storyboard design (shot-by-shot breakdown)
   - Visual description decomposition
   - Camera tree construction
   - Frame generation (first frame + last frame per shot)
   - Video clip generation (one per shot)
   - Clip concatenation → final MP4
6. **Return Path** — Returns final video file path to Content Factory

**Fallback:** If ViMax fails → MoneyPrinterTurbo runs instead.

## Workflow 2: Direct Script-to-Video

**Trigger:** User provides a script JSON with `full_script` field.

**Steps:**

```bash
python vimax_bridge.py --script path/to/script.json --topic "Topic" --platform tiktok
```

**Arguments:**
- `--script`: Path to a Content Factory script JSON
- `--topic`: Content topic
- `--platform`: Target platform (tiktok, youtube_short, instagram_reel, etc.)
- `--style`: Visual style (Realistic, Cinematic, Minimalist, Anime Style)
- `--duration`: Video duration in seconds (default: 30)
- `--text`: Inline narration text (alternative to --script)

## Workflow 3: Scene Plan to Video

**Trigger:** User has a scene plan from the Scene Director agent.

**Steps:**

```python
from vimax_bridge import VimaxBridge

bridge = VimaxBridge()
video_path = bridge.render_from_scene_plan(
    scene_plan=scene_plan,
    topic="Nervous System Regulation",
    platform="tiktok",
    style="Realistic",
)
```

## Error Recovery

| Failure Mode | Behavior |
|-------------|----------|
| API key missing | Logs error, returns None — caller should fall back to MPT |
| Rate limited | Rate limiter auto-waits and retries |
| LLM generation error | ViMax internally retries up to 2 times for camera tree |
| Video generation timeout | Configurable via `VIMAX_VIDEO_QUERY_TIMEOUT_SECONDS` (default: 600s) |
| Working dir corruption | Delete `.working_dir/script2video/` and retry |
