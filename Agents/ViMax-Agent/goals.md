# ViMax-Agent — Goals

> **Purpose:** Objectives, KPIs, and success criteria for ViMax video generation.
> **Owner:** Production Department

## Primary Objectives

### 1. Professional Short-Form Video Production
Generate high-quality social media videos (30-60s) with:
- Consistent character appearance across shots
- Smooth camera transitions and varied compositions
- Engaging visual narratives that match the script
- Platform-appropriate aspect ratios (9:16, 16:9, 1:1, etc.)

### 2. Pipeline Integration
Seamlessly bridge the Content Factory pipeline output to ViMax:
- Accept Content Factory script JSONs (full_script, scene_plan)
- Convert flat narration to screenplay-style scripts
- Pass generated video paths back to the Content Factory result
- Fall back to MoneyPrinterTurbo on ViMax failure

### 3. Cost-Efficient Generation
Optimize API usage for cost control:
- Reuse character portraits across shots (avoid regenerating)
- Cache working directory for failed/partial runs
- Use rate limiters to stay within API tier boundaries
- Default to fast/cheap models for planning, premium only for final rendering

## Key Performance Indicators

| KPI | Target | Measurement |
|-----|--------|-------------|
| Generation success rate | >80% | Successful runs / total attempts |
| Video quality score | >7/10 | Internal quality gate evaluation |
| Pipeline integration latency | <15 min | End-to-end from script to video |
| API cost per video | <$0.50 | OpenRouter usage tracking |
| Working directory reuse | Avoid redundant API calls for cached artifacts |

## Success Criteria

- [ ] ViMax generates a 30s TikTok video from a Content Factory script
- [ ] ViMax generates a 60s YouTube Short from a scene plan
- [ ] Character consistency is maintained across all shots
- [ ] Videos pass the Content Quality Gate (>7/10 composite score)
- [ ] Pipeline automatically falls back to MoneyPrinterTurbo on ViMax failure
- [ ] No manual intervention required for standard production runs
