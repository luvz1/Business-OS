"""Marketing Campaign Engine — autonomous multi-platform campaign generation.

Every product gets a complete marketing campaign without human intervention.
Generates platform-specific posts, visual briefs, email sequences, blog
articles, SEO metadata, and UTM-tagged links — all aligned to brand voice.

Usage:
    from campaign_generator import MarketingCampaignEngine

    engine = MarketingCampaignEngine()
    campaign = engine.run(product_data)
    # campaign["campaign_id"]  → "CAMPAIGN-2026-07-14-ABCDEF01"
    # campaign["posts"]        → per-platform post lists
    # campaign["total_posts"]  → 28+
"""

from .campaign_generator import MarketingCampaignEngine

__all__ = ["MarketingCampaignEngine"]
