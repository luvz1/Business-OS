"""Campaign Writer — writes campaign artifacts to disk in Queue/DAY-NNN format.

Takes the output of MarketingCampaignEngine.run() and:
  1. Creates Queue/DAY-NNN-YYYY-MM-DD/ with manifest and platform posts
  2. Each post becomes a markdown file matching the existing Queue format
  3. Writes social briefs to Design/output/social/
  4. Writes email sequence to Marketing/Email/
  5. Writes blog post to Content/

Usage:
    from campaign_writer import CampaignWriter

    writer = CampaignWriter()
    result = writer.write(campaign_manifest)
    print(f"Queue dir: {result['queue_dir']}")
"""

from __future__ import annotations

import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# ── Paths ─────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUEUE_DIR = PROJECT_ROOT / "Queue"
SOCIAL_BRIEF_DIR = PROJECT_ROOT / "Design" / "output" / "social"
EMAIL_DIR = PROJECT_ROOT / "Marketing" / "Email"
CONTENT_DIR = PROJECT_ROOT / "Content"
MARKETING_DIR = PROJECT_ROOT / "Marketing"


# ── Helpers ───────────────────────────────────────────────────────────────────

def _find_next_day_number() -> int:
    """Find the highest existing Queue/DAY-NNN number and return next."""
    max_day = 0
    pattern = re.compile(r"DAY-0*(\d+)", re.IGNORECASE)
    for p in QUEUE_DIR.iterdir():
        if p.is_dir():
            m = pattern.search(p.name)
            if m:
                day = int(m.group(1))
                if day > max_day:
                    max_day = day
    return max_day + 1


def _sanitise_filename(text: str) -> str:
    """Convert text to a safe filename fragment."""
    return re.sub(r"[^a-z0-9-]", "", text.lower().replace(" ", "-")[:30])


def _format_frontmatter(post: dict) -> str:
    """Build YAML-style frontmatter from a post dict.

    Matches the existing Queue format:
      Platform: tiktok
      Category: education
      Topic: ...
      Char Limit: 2200
      Media: video (45-60s)
      Mode: Campaign-Engine
      Script ID: CAMPAIGN-...
    """
    platform = post.get("platform", "unknown")
    category = post.get("category", "general")
    topic = post.get("topic", "general")
    char_limit = post.get("char_limit", 2200)

    media_type = post.get("media_type", "text")
    duration = post.get("estimated_duration", "")
    media_str = f"{media_type} ({duration})" if duration else media_type

    script_id = post.get("script_id", f"CAMPAIGN-GENERATED")

    # Title line (the hook becomes the title)
    title = post.get("title") or post.get("hook", "")

    lines = [
        f"# {title}",
        "",
        f"**Platform:** {platform}",
        f"**Category:** {category}",
        f"**Topic:** {topic}",
        f"**Char Limit:** {char_limit}",
        f"**Media:** {media_str}",
        f"**Mode:** Campaign-Engine",
        f"**Script ID:** {script_id}",
    ]

    # Add subreddit for Reddit posts
    if "subreddit" in post:
        lines.insert(5, f"**Subreddit:** {post['subreddit']}")
    # Add board for Pinterest
    if "board" in post:
        lines.insert(5, f"**Board:** {post['board']}")
    # Add question for Quora
    if "question" in post:
        lines.insert(5, f"**Question:** {post['question']}")

    return "\n".join(lines)


def _format_body(post: dict) -> str:
    """Build the body section of a post md file."""
    return post.get("body", "")


def _format_footer(post: dict) -> str:
    """Build the footer: hashtags, CTA, generation metadata."""
    hashtags = " ".join(post.get("hashtags", [])) or "#generated"
    cta = post.get("cta", "")

    lines = [
        "",
        "---",
        "",
        f"**Hashtags:** {hashtags}",
        f"**CTA:** {cta}",
        "",
        f"*Generated: {datetime.now(timezone.utc).isoformat()}*",
        f"*Pipeline: Campaign-Engine → Queue-Writer*",
    ]

    return "\n".join(lines)


def _build_post_markdown(post: dict) -> str:
    """Assemble a complete markdown post in the existing Queue format."""
    parts = [
        _format_frontmatter(post),
        "",
        "---",
        "",
        _format_body(post),
        _format_footer(post),
    ]
    return "\n".join(parts)


# ── Campaign Writer ────────────────────────────────────────────────────────────

class CampaignWriter:
    """Writes a campaign manifest to disk in the Queue/DAY-NNN format.

    Usage:
        writer = CampaignWriter()
        result = writer.write(campaign_manifest)
    """

    def __init__(self, dry_run: bool = False):
        self.dry_run = dry_run
        self._stats: dict[str, Any] = {
            "posts_written": 0,
            "artifacts_written": 0,
            "social_briefs_written": 0,
            "platforms": [],
            "errors": [],
        }

    def write(self, campaign: dict) -> dict:
        """Write a campaign manifest to disk.

        Args:
            campaign: Full campaign manifest from MarketingCampaignEngine.run()

        Returns:
            Dict with queue_dir, stats, and paths.
        """
        campaign_id = campaign.get("campaign_id", "UNKNOWN")
        product_title = campaign.get("product_title", "untitled")
        created_at = campaign.get("created_at", datetime.now(timezone.utc).isoformat())
        date_str = created_at[:10]

        # Determine day number
        day = _find_next_day_number()
        queue_name = f"DAY-{day:03d}-{date_str}"
        queue_path = QUEUE_DIR / queue_name

        if not self.dry_run:
            queue_path.mkdir(parents=True, exist_ok=True)

        self._stats["queue_dir"] = str(queue_path)
        self._stats["day"] = day
        self._stats["queue_name"] = queue_name

        # Write per-platform posts
        posts = campaign.get("posts", {})
        platform_entries: list[dict] = []

        for platform, platform_posts in posts.items():
            if self.dry_run:
                self._stats["platforms"].append(platform)
                self._stats["posts_written"] += len(platform_posts)
                continue

            plat_dir = queue_path / platform
            plat_dir.mkdir(parents=True, exist_ok=True)

            for idx, post in enumerate(platform_posts, 1):
                # Skip error posts
                if post.get("generated") is False:
                    continue

                category = post.get("category", "general")
                filename = f"{platform}-{category}-{idx}.md"
                filepath = plat_dir / filename

                try:
                    markdown = _build_post_markdown(post)
                    filepath.write_text(markdown, encoding="utf-8")
                    self._stats["posts_written"] += 1
                except Exception as exc:
                    self._stats["errors"].append(
                        f"Failed to write {filename}: {exc}"
                    )

                platform_entries.append({
                    "file": f"{platform}/{filename}",
                    "category": category,
                    "hook": post.get("hook", post.get("title", "")),
                    "media": post.get("media_type", "text"),
                    "pipeline": "campaign-engine",
                })

            if platform not in self._stats["platforms"]:
                self._stats["platforms"].append(platform)

        # Write social briefs
        social_briefs = campaign.get("social_briefs", [])
        if social_briefs and not self.dry_run:
            SOCIAL_BRIEF_DIR.mkdir(parents=True, exist_ok=True)
            for brief in social_briefs:
                brief_filename = f"{brief.get('brief_id', 'brief')}.json"
                brief_path = SOCIAL_BRIEF_DIR / brief_filename
                try:
                    brief_path.write_text(
                        json.dumps(brief, indent=2, default=str),
                        encoding="utf-8",
                    )
                    self._stats["social_briefs_written"] += 1
                except Exception as exc:
                    self._stats["errors"].append(
                        f"Failed to write brief {brief_filename}: {exc}"
                    )

        # Write artifacts (email sequence, blog post, SEO metadata)
        artifacts = campaign.get("artifacts", {})
        if artifacts and not self.dry_run:
            # Email sequence
            email_seq = artifacts.get("email_sequence", [])
            if email_seq:
                EMAIL_DIR.mkdir(parents=True, exist_ok=True)
                for email in email_seq:
                    seq_day = email.get("sequence_day", 1)
                    sanitised = _sanitise_filename(email.get("subject", f"email-{seq_day}"))
                    email_path = EMAIL_DIR / f"{campaign_id}-email-{seq_day:02d}-{sanitised}.md"
                    try:
                        email_path.write_text(
                            f"# {email.get('subject', '')}\n\n"
                            f"**Preview:** {email.get('preview', '')}\n\n"
                            f"**Type:** {email.get('email_type', '')}\n"
                            f"**Day:** {seq_day}\n\n"
                            f"---\n\n"
                            f"{email.get('body', '')}",
                            encoding="utf-8",
                        )
                        self._stats["artifacts_written"] += 1
                    except Exception as exc:
                        self._stats["errors"].append(
                            f"Failed to write email: {exc}"
                        )

            # Blog post
            blog_posts = artifacts.get("blog_post", [])
            if blog_posts:
                CONTENT_DIR.mkdir(parents=True, exist_ok=True)
                for blog in blog_posts:
                    slug = blog.get("slug", f"blog-{_sanitise_filename(blog.get('title', ''))}")
                    blog_path = CONTENT_DIR / f"{slug}.md"
                    try:
                        blog_path.write_text(
                            f"# {blog.get('title', '')}\n\n"
                            f"**Meta:** {blog.get('meta_description', '')}\n"
                            f"**Reading Time:** {blog.get('reading_time', '5 min')}\n"
                            f"**Keywords:** {blog.get('seo_keywords', '')}\n\n"
                            f"---\n\n"
                            f"{blog.get('body', '')}\n\n"
                            f"---\n\n"
                            f"*CTA: {blog.get('cta', '')}*",
                            encoding="utf-8",
                        )
                        self._stats["artifacts_written"] += 1
                    except Exception as exc:
                        self._stats["errors"].append(
                            f"Failed to write blog: {exc}"
                        )

            # SEO metadata
            seo = artifacts.get("seo_metadata", {})
            if seo:
                seo_path = queue_path / "seo-metadata.json"
                try:
                    seo_path.write_text(
                        json.dumps(seo, indent=2, default=str),
                        encoding="utf-8",
                    )
                    self._stats["artifacts_written"] += 1
                except Exception as exc:
                    self._stats["errors"].append(
                        f"Failed to write SEO metadata: {exc}"
                    )

            # UTM links
            utm = artifacts.get("utm_links", {})
            if utm:
                utm_path = queue_path / "utm-links.json"
                try:
                    utm_path.write_text(
                        json.dumps(utm, indent=2, default=str),
                        encoding="utf-8",
                    )
                    self._stats["artifacts_written"] += 1
                except Exception as exc:
                    self._stats["errors"].append(
                        f"Failed to write UTM links: {exc}"
                    )

        # Write manifest.json
        if not self.dry_run:
            manifest = self._build_manifest(campaign, day, date_str, platform_entries)
            manifest_path = queue_path / "manifest.json"
            try:
                manifest_path.write_text(
                    json.dumps(manifest, indent=2, default=str),
                    encoding="utf-8",
                )
            except Exception as exc:
                self._stats["errors"].append(f"Failed to write manifest: {exc}")

        return {
            "queue_dir": str(queue_path),
            "queue_name": queue_name,
            "day": day,
            "stats": self._stats,
            "success": len(self._stats["errors"]) == 0,
            "errors": self._stats["errors"],
        }

    def _build_manifest(
        self,
        campaign: dict,
        day: int,
        date_str: str,
        platform_entries: list[dict],
    ) -> dict:
        """Build the queue manifest.json matching the existing format."""
        posts_data = campaign.get("posts", {})
        total_items = sum(
            len(pp) for pp in posts_data.values()
        )

        return {
            "day": day,
            "date": date_str,
            "campaign_id": campaign.get("campaign_id", ""),
            "product_title": campaign.get("product_title", ""),
            "topic": campaign.get("product_topic", ""),
            "mode": "campaign-engine",
            "total_items": total_items,
            "category_split": self._compute_category_split(posts_data),
            "platforms": self._group_entries_by_platform(platform_entries),
            "generated_by": "MarketingCampaignEngine",
            "engine_version": campaign.get("engine_version", "1.0.0"),
        }

    def _compute_category_split(self, posts_data: dict) -> dict:
        """Count posts per category across all platforms."""
        counts: dict[str, int] = {}
        for platform_posts in posts_data.values():
            for post in platform_posts:
                cat = post.get("category", "general")
                counts[cat] = counts.get(cat, 0) + 1
        return dict(sorted(counts.items()))

    def _group_entries_by_platform(self, entries: list[dict]) -> dict:
        """Group file entries under their platform key."""
        groups: dict[str, list[dict]] = {}
        for entry in entries:
            file_path = entry["file"]
            platform = file_path.split("/")[0]
            if platform not in groups:
                groups[platform] = []
            groups[platform].append(entry)
        return dict(sorted(groups.items()))


# ═══════════════════════════════════════════════════════════════════════════════
# CLI Entry Point
# ═══════════════════════════════════════════════════════════════════════════════

def _cli() -> None:
    """Command-line entry point: write a campaign manifest to disk."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Write a campaign manifest to Queue/DAY-NNN format."
    )
    parser.add_argument(
        "manifest_path",
        type=str,
        nargs="?",
        help="Path to a campaign manifest JSON file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate writing without creating files",
    )
    parser.add_argument(
        "--product-id",
        type=str,
        default=None,
        help="Generate a campaign first, then write it (uses campaign_generator)",
    )

    args = parser.parse_args()

    # Load or generate campaign
    campaign: Optional[dict] = None

    if args.product_id:
        # Generate campaign from product
        from campaign_generator import MarketingCampaignEngine  # type: ignore

        engine = MarketingCampaignEngine(dry_run=False)
        product_path = Path("Products") / f"{args.product_id}.json"
        if not product_path.exists():
            print(f"Error: Product not found: {product_path}", file=sys.stderr)
            sys.exit(1)
        product_data = json.loads(product_path.read_text(encoding="utf-8"))
        campaign = engine.run(product_data)

    elif args.manifest_path:
        path = Path(args.manifest_path)
        if not path.exists():
            print(f"Error: Manifest not found: {path}", file=sys.stderr)
            sys.exit(1)
        campaign = json.loads(path.read_text(encoding="utf-8"))

    else:
        print("Error: Provide a manifest path or --product-id", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    # Write
    writer = CampaignWriter(dry_run=args.dry_run)
    result = writer.write(campaign)

    print(f"\n{'='*60}")
    print(f"Queue: {result['queue_name']}")
    print(f"Dir:   {result['queue_dir']}")
    print(f"Day:   {result['day']}")
    print(f"{'='*60}")
    print(f"Posts written:    {result['stats']['posts_written']}")
    print(f"Artifacts written: {result['stats']['artifacts_written']}")
    print(f"Social briefs:    {result['stats']['social_briefs_written']}")
    print(f"Platforms:        {', '.join(result['stats']['platforms'])}")

    if result["errors"]:
        print(f"\n⚠️  Errors ({len(result['errors'])}):")
        for err in result["errors"]:
            print(f"  - {err}")

    if result["success"]:
        print(f"\n✅ Campaign written successfully to {result['queue_dir']}/")


if __name__ == "__main__":
    _cli()
