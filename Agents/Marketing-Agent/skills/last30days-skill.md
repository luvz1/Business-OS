---
name: last30days-skill
origin: External — Community
source: https://github.com/mvanhorn/last30days-skill
reference: npx skills add mvanhorn/last30days-skill -g
purpose: Campaign research through social signal analysis, audience sentiment monitoring, competitive positioning intelligence, trend-jacking opportunity detection, and real-time market feedback
agent: Marketing-Agent
priority: high
---

# last30days-skill

> **Agent-Local Skill Definition** — last30days-skill mapped for Marketing-Agent operations.

## Purpose

As the Marketing-Agent, use last30days-skill to research campaign angles by analyzing what's already resonating across social platforms, monitor audience sentiment shifts in real time, detect competitive positioning moves before they appear in traditional channels, and identify trend-jacking opportunities with proven engagement signals.

## Workflow

1. **Campaign research** — run `npx skills invoke last30days-skill "<campaign theme>"` to discover what audiences are saying and sharing
2. **Sentiment check** — analyze Reddit comments, X posts, and Bluesky threads for audience mood around target topics
3. **Competitive intel** — run competitor-focused queries to see how competitors are being discussed, criticized, or praised
4. **Trend-jack detection** — monitor for rapidly rising topics with high engagement but low competitive saturation
5. **Angle validation** — before investing in creative production, validate messaging angles against real social engagement data
6. **Brief assembly** — compile findings into campaign briefs with platform-specific resonance data for Content-Agent
7. **Post-campaign analysis** — measure how campaign messaging affected social conversation around the topic

## Dependencies

- Brave Search API key (`BRAVE_API_KEY`)
- Optional: ScrapeCreators API key for Instagram/TikTok audience signal depth

## Related Skills

- ECC: content-engine (translate trend findings into content strategy)
- ECC: crosspost (distribute campaign content triggered by trend signals)
