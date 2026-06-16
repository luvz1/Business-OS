# Video-Agent — Workflows

## Recurring Workflows

| Workflow | Trigger | Frequency |
|----------|---------|-----------|
| Video Scripting | Content brief received | On-demand |
| Frame Analysis | Existing video to review | On-demand |
| UGC Production | Trend identified | Weekly |
| Edit Direction | Raw footage available | On-demand |

## Trigger Conditions

- New content brief requires video
- UGC trend identified by Research-Agent
- Video performance below threshold
- New product launch requires demo
- Course/tutorial content needed

## Step-by-Step Execution

### Video Scripting Workflow
1. Receive brief with topic, platform, audience
2. Apply content-engine rules for video script structure
3. Write hook, body, CTA per platform best practices
4. Add visual direction notes (cuts, text overlays, b-roll)
5. Apply brand-voice for tone consistency
6. Review with Content-Auditor for compliance

### Frame Analysis Workflow
1. Load video via Claude Video Vision
2. Run video_info to get metadata
3. Run video_analyze to detect scenes and motion
4. Extract key frames at scene changes
5. Analyze frames for visual quality, composition, text readability
6. Provide optimization recommendations

## Related Skills

- CVV: video-perception (full video analysis)
- CVV: frame-describer (frame description when frame_mode=descriptions)
- ECC: content-engine (video script structure)
- ECC: brand-voice (tone in video scripts)

## Escalation

- Complex video editing requires human operator
- Brand-sensitive video content requires approval
- Platform-specific policy questions require human judgment
