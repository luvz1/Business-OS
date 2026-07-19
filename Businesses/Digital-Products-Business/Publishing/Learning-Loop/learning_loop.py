"""Publishing Learning Loop — continuous improvement engine.

Tracks publishing performance over time and generates actionable
recommendations for better timing, hashtags, CTAs, and formats.
Bridges the gap between raw analytics and strategic improvement.

Features:
  - Best publishing time detection per platform
  - Top-performing CTA analysis
  - Hashtag performance tracking
  - Format/preference learning (image vs video vs text)
  - Day-of-week performance patterns
  - Weekly improvement recommendations
  - Historical trend analysis (improving/declining/stable)

Usage:
    from learning_loop import LearningLoop
    ll = LearningLoop()
    ll.ingest_event(post_id="123", platform="tiktok",
                    action="publish_success", published_at="2026-07-16T14:30:00Z",
                    metrics={"likes": 42, "shares": 10})
    recs = ll.recommendations()
"""

from __future__ import annotations

import json
import logging
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Paths ───────────────────────────────────────────────────────────────────
LEARNING_DIR = Path(__file__).resolve().parent
STORE_PATH = LEARNING_DIR / "learning-store.json"
HISTORY_LOG = LEARNING_DIR / "learning-history.jsonl"

for d in [LEARNING_DIR]:
    d.mkdir(parents=True, exist_ok=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> datetime:
    s = s.replace("Z", "+00:00")
    return datetime.fromisoformat(s)


class LearningLoop:
    """Continuous publishing improvement engine.

    Analyzes historical publishing data to identify patterns and
    generate recommendations for better performance.
    """

    def __init__(self, store_path: Optional[Path] = None):
        self.store_path = store_path or STORE_PATH
        self._data: dict[str, Any] = self._load_data()

    # ── Data Ingestion ─────────────────────────────────────────────────────────

    def ingest_event(
        self,
        post_id: str,
        platform: str,
        action: str,
        published_at: Optional[str] = None,
        metrics: Optional[dict] = None,
        hashtags: Optional[list[str]] = None,
        cta: Optional[str] = None,
        content_type: Optional[str] = None,
        caption_length: Optional[int] = None,
    ) -> None:
        """Record a publishing event for learning.

        Args:
            post_id: Unique post identifier.
            platform: Target platform.
            action: Event type (publish_success, publish_fail, etc.).
            published_at: ISO timestamp of publish time.
            metrics: Performance metrics dict (likes, shares, comments, etc.).
            hashtags: List of hashtags used.
            cta: The call-to-action used.
            content_type: "image", "video", "text", "link".
            caption_length: Character length of the caption.
        """
        event = {
            "post_id": post_id,
            "platform": platform,
            "action": action,
            "published_at": published_at or now_iso(),
            "metrics": metrics or {},
            "hashtags": hashtags or [],
            "cta": cta or "",
            "content_type": content_type or "unknown",
            "caption_length": caption_length or 0,
            "recorded_at": now_iso(),
        }

        # Append to history
        try:
            with open(HISTORY_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
        except OSError:
            pass

        # Only learn from successes
        if action == "publish_success":
            self._learn(event)

    def ingest_batch(self, events: list[dict]) -> int:
        """Process a batch of events at once. Returns count ingested."""
        count = 0
        for ev in events:
            self.ingest_event(
                post_id=ev.get("post_id", ""),
                platform=ev.get("platform", ""),
                action=ev.get("action", "publish_success"),
                published_at=ev.get("published_at") or ev.get("timestamp"),
                metrics=ev.get("metrics", {}),
                hashtags=ev.get("hashtags"),
                cta=ev.get("cta"),
                content_type=ev.get("content_type"),
                caption_length=ev.get("caption_length"),
            )
            count += 1
        return count

    # ── Analysis ───────────────────────────────────────────────────────────────

    def best_publish_times(self, platform: str) -> list[dict]:
        """Find the best publishing hours for a platform.

        Returns:
            Sorted list of {"hour": int, "avg_engagement": float, "sample_size": int}
        """
        hours = self._data.get("hours", {}).get(platform, {})
        if not hours:
            return []

        ranked = []
        for hour_str, stats in hours.items():
            if stats.get("count", 0) < 2:
                continue
            avg_eng = (
                stats.get("total_engagement", 0) / max(stats.get("count", 1), 1)
            )
            ranked.append({
                "hour": int(hour_str),
                "avg_engagement": round(avg_eng, 2),
                "sample_size": stats.get("count", 0),
            })

        ranked.sort(key=lambda x: -x["avg_engagement"])
        return ranked

    def best_hour(self, platform: str) -> Optional[int]:
        """Get the single best publishing hour for a platform."""
        times = self.best_publish_times(platform)
        return times[0]["hour"] if times else None

    def best_ctas(self, platform: str, n: int = 5) -> list[dict]:
        """Find the highest-engagement CTAs for a platform."""
        ctas = self._data.get("ctas", {}).get(platform, {})
        if not ctas:
            return []

        ranked = []
        for cta_text, stats in ctas.items():
            if stats.get("count", 0) < 2:
                continue
            avg_eng = (
                stats.get("total_engagement", 0) / max(stats.get("count", 1), 1)
            )
            ranked.append({
                "cta": cta_text,
                "avg_engagement": round(avg_eng, 2),
                "sample_size": stats.get("count", 0),
            })

        ranked.sort(key=lambda x: -x["avg_engagement"])
        return ranked[:n]

    def best_hashtags(self, platform: str, n: int = 10) -> list[dict]:
        """Find hashtags with highest average engagement on a platform."""
        tags = self._data.get("hashtags", {}).get(platform, {})
        if not tags:
            return []

        ranked = []
        for tag, stats in tags.items():
            if stats.get("count", 0) < 2:
                continue
            avg_eng = (
                stats.get("total_engagement", 0) / max(stats.get("count", 1), 1)
            )
            ranked.append({
                "hashtag": tag,
                "avg_engagement": round(avg_eng, 2),
                "sample_size": stats.get("count", 0),
            })

        ranked.sort(key=lambda x: -x["avg_engagement"])
        return ranked[:n]

    def best_content_types(self, platform: str) -> list[dict]:
        """Rank content types by engagement for a platform."""
        types = self._data.get("content_types", {}).get(platform, {})
        if not types:
            return []

        ranked = []
        for ct, stats in types.items():
            if stats.get("count", 0) < 2:
                continue
            avg_eng = (
                stats.get("total_engagement", 0) / max(stats.get("count", 1), 1)
            )
            ranked.append({
                "content_type": ct,
                "avg_engagement": round(avg_eng, 2),
                "sample_size": stats.get("count", 0),
            })

        ranked.sort(key=lambda x: -x["avg_engagement"])
        return ranked

    def best_days(self, platform: str) -> list[dict]:
        """Find the best day-of-week for publishing."""
        days = self._data.get("days", {}).get(platform, {})
        if not days:
            return []

        day_names = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday",
        ]

        ranked = []
        for day_num_str, stats in days.items():
            day_num = int(day_num_str)
            if stats.get("count", 0) < 2:
                continue
            avg_eng = (
                stats.get("total_engagement", 0) / max(stats.get("count", 1), 1)
            )
            ranked.append({
                "day": day_names[day_num] if 0 <= day_num < 7 else f"Day {day_num}",
                "day_num": day_num,
                "avg_engagement": round(avg_eng, 2),
                "sample_size": stats.get("count", 0),
            })

        ranked.sort(key=lambda x: -x["avg_engagement"])
        return ranked

    def optimal_caption_length(self, platform: str) -> Optional[int]:
        """Suggest optimal caption length based on historical data."""
        lengths = self._data.get("caption_lengths", {}).get(platform, {})
        if not lengths:
            return None

        total_len = 0
        total_count = 0
        total_eng = 0

        weighted_sum = 0
        weighted_count = 0

        for bucket, stats in lengths.items():
            count = stats.get("count", 0)
            if count < 2:
                continue
            avg_eng = stats.get("total_engagement", 0) / max(count, 1)
            weighted_sum += int(bucket) * avg_eng
            weighted_count += avg_eng
            total_len += int(bucket) * count
            total_count += count
            total_eng += avg_eng

        if weighted_count == 0:
            return None

        return round(weighted_sum / weighted_count)

    # ── Recommendations ────────────────────────────────────────────────────────

    def recommendations(self) -> list[dict]:
        """Generate actionable publishing recommendations.

        Analyzes learned data and returns prioritized list of
        recommendations with evidence and confidence scores.
        """
        recs: list[dict] = []
        platforms = self._discover_platforms()

        for platform in platforms:
            # Best time recommendation
            times = self.best_publish_times(platform)
            if times:
                best = times[0]
                recs.append({
                    "priority": "high" if best["sample_size"] >= 5 else "medium",
                    "platform": platform,
                    "category": "timing",
                    "recommendation": (
                        f"Publish around {best['hour']}:00 UTC on {platform} "
                        f"(avg engagement: {best['avg_engagement']:.1f}, "
                        f"sample: {best['sample_size']} posts)"
                    ),
                    "evidence": best,
                    "confidence": self._confidence(best["sample_size"]),
                })

            # Best day recommendation
            days = self.best_days(platform)
            if days:
                best_day = days[0]
                recs.append({
                    "priority": "medium" if best_day["sample_size"] >= 3 else "low",
                    "platform": platform,
                    "category": "day_of_week",
                    "recommendation": (
                        f"Best day to post on {platform}: {best_day['day']} "
                        f"(avg engagement: {best_day['avg_engagement']:.1f})"
                    ),
                    "evidence": best_day,
                    "confidence": self._confidence(best_day["sample_size"]),
                })

            # Best CTA recommendation
            ctas = self.best_ctas(platform, n=3)
            if ctas:
                best_cta = ctas[0]
                recs.append({
                    "priority": "medium",
                    "platform": platform,
                    "category": "cta",
                    "recommendation": (
                        f"Top CTA for {platform}: \"{best_cta['cta']}\" "
                        f"(avg engagement: {best_cta['avg_engagement']:.1f})"
                    ),
                    "evidence": best_cta,
                    "confidence": self._confidence(best_cta["sample_size"]),
                })

            # Best content type recommendation
            types = self.best_content_types(platform)
            if types:
                best_type = types[0]
                recs.append({
                    "priority": "medium",
                    "platform": platform,
                    "category": "content_type",
                    "recommendation": (
                        f"Best content type for {platform}: {best_type['content_type']} "
                        f"(avg engagement: {best_type['avg_engagement']:.1f})"
                    ),
                    "evidence": best_type,
                    "confidence": self._confidence(best_type["sample_size"]),
                })

            # Optimal caption length
            cap_len = self.optimal_caption_length(platform)
            if cap_len:
                recs.append({
                    "priority": "low",
                    "platform": platform,
                    "category": "caption_length",
                    "recommendation": (
                        f"Optimal caption length for {platform}: ~{cap_len} characters"
                    ),
                    "evidence": {"characters": cap_len},
                    "confidence": "low",
                })

        recs.sort(
            key=lambda r: (
                {"high": 0, "medium": 1, "low": 2}[r.get("priority", "low")],
                r.get("platform", ""),
            )
        )
        return recs

    def weekly_report(self) -> dict:
        """Generate a weekly learning report.

        Returns structured report with key insights, trends, and
        recommendations for the past 7 days.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        recent = self._recent_events(cutoff)

        # Count by platform
        platform_counts = defaultdict(int)
        total_engagement = 0
        for ev in recent:
            plat = ev.get("platform", "unknown")
            platform_counts[plat] += 1
            metrics = ev.get("metrics", {})
            total_engagement += sum(
                metrics.get(k, 0) for k in ("likes", "shares", "comments", "views")
            )

        trends = self._compute_trends()
        recs = self.recommendations()

        return {
            "report_date": now_iso(),
            "period": "last_7_days",
            "total_posts_analyzed": len(recent),
            "platforms_used": dict(platform_counts),
            "total_engagement": total_engagement,
            "avg_engagement_per_post": round(
                total_engagement / max(len(recent), 1), 1
            ),
            "trends": trends,
            "recommendations": recs,
        }

    # ── Stats ──────────────────────────────────────────────────────────────────

    def stats(self) -> dict:
        """Return learning loop statistics."""
        return {
            "total_events_learned": self._data.get("total_events", 0),
            "platforms": list(self._data.get("hours", {}).keys()),
            "hashtags_tracked": sum(
                len(v) for v in self._data.get("hashtags", {}).values()
            ),
            "ctas_tracked": sum(
                len(v) for v in self._data.get("ctas", {}).values()
            ),
            "store_path": str(self.store_path),
            "history_log": str(HISTORY_LOG),
            "last_updated": now_iso(),
        }

    # ── Internal Learning ──────────────────────────────────────────────────────

    def _learn(self, event: dict) -> None:
        """Update learning models from a successful publish."""
        platform = event["platform"]
        metrics = event.get("metrics", {})
        engagement = self._engagement_score(metrics)

        self._data["total_events"] = self._data.get("total_events", 0) + 1

        # Learn timing (hour of day)
        try:
            dt = parse_iso(event["published_at"])
            hour = dt.hour
            day_num = dt.weekday()

            hour_data = self._data.setdefault("hours", {}).setdefault(platform, {})
            hour_stats = hour_data.setdefault(str(hour), {"count": 0, "total_engagement": 0.0})
            hour_stats["count"] += 1
            hour_stats["total_engagement"] += engagement

            # Day of week
            day_data = self._data.setdefault("days", {}).setdefault(platform, {})
            day_stats = day_data.setdefault(str(day_num), {"count": 0, "total_engagement": 0.0})
            day_stats["count"] += 1
            day_stats["total_engagement"] += engagement
        except (ValueError, TypeError):
            pass

        # Learn hashtags
        for tag in event.get("hashtags", []):
            tag_data = self._data.setdefault("hashtags", {}).setdefault(platform, {})
            tag_stats = tag_data.setdefault(tag, {"count": 0, "total_engagement": 0.0})
            tag_stats["count"] += 1
            tag_stats["total_engagement"] += engagement

        # Learn CTAs
        cta = event.get("cta", "").strip()
        if cta:
            cta_data = self._data.setdefault("ctas", {}).setdefault(platform, {})
            cta_stats = cta_data.setdefault(cta, {"count": 0, "total_engagement": 0.0})
            cta_stats["count"] += 1
            cta_stats["total_engagement"] += engagement

        # Learn content type
        ct = event.get("content_type", "unknown")
        ct_data = self._data.setdefault("content_types", {}).setdefault(platform, {})
        ct_stats = ct_data.setdefault(ct, {"count": 0, "total_engagement": 0.0})
        ct_stats["count"] += 1
        ct_stats["total_engagement"] += engagement

        # Learn caption length
        cap_len = event.get("caption_length", 0)
        if cap_len > 0:
            # Bucket to nearest 50 chars
            bucket = round(cap_len / 50) * 50
            cap_data = self._data.setdefault("caption_lengths", {}).setdefault(platform, {})
            cap_stats = cap_data.setdefault(str(bucket), {"count": 0, "total_engagement": 0.0})
            cap_stats["count"] += 1
            cap_stats["total_engagement"] += engagement

        # Persist
        self._save_data()

    def _engagement_score(self, metrics: dict) -> float:
        """Compute a composite engagement score from raw metrics."""
        score = 0.0
        score += metrics.get("likes", 0) * 1.0
        score += metrics.get("comments", 0) * 2.0
        score += metrics.get("shares", 0) * 3.0
        score += metrics.get("saves", 0) * 2.5
        score += metrics.get("views", 0) * 0.1
        score += metrics.get("clicks", 0) * 1.5
        return score

    def _compute_trends(self) -> list[dict]:
        """Compute trend directions for each platform."""
        trends = []
        now = datetime.now(timezone.utc)
        recent_cutoff = now - timedelta(days=7)
        prior_cutoff = now - timedelta(days=14)

        platforms = self._discover_platforms()

        for platform in platforms:
            recent = self._recent_events(recent_cutoff, platform)
            prior = self._events_between(prior_cutoff, recent_cutoff, platform)

            recent_eng = sum(
                self._engagement_score(e.get("metrics", {})) for e in recent
            ) / max(len(recent), 1)

            prior_eng = sum(
                self._engagement_score(e.get("metrics", {})) for e in prior
            ) / max(len(prior), 1)

            if recent_eng > prior_eng * 1.1:
                direction = "improving"
            elif recent_eng < prior_eng * 0.9:
                direction = "declining"
            else:
                direction = "stable"

            trends.append({
                "platform": platform,
                "direction": direction,
                "recent_avg_engagement": round(recent_eng, 2),
                "prior_avg_engagement": round(prior_eng, 2),
                "recent_sample": len(recent),
                "prior_sample": len(prior),
            })

        return trends

    def _recent_events(self, cutoff: datetime, platform: Optional[str] = None) -> list[dict]:
        """Get events after cutoff, optionally filtered by platform."""
        events = []
        if not HISTORY_LOG.exists():
            return events

        try:
            with open(HISTORY_LOG, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if platform and ev.get("platform") != platform:
                        continue

                    pub_at = ev.get("published_at")
                    if not pub_at:
                        continue
                    try:
                        dt = parse_iso(pub_at)
                    except (ValueError, TypeError):
                        continue
                    if dt >= cutoff:
                        events.append(ev)
        except OSError:
            pass

        return events

    def _events_between(
        self, start: datetime, end: datetime, platform: Optional[str] = None
    ) -> list[dict]:
        """Get events between start and end."""
        events = []
        if not HISTORY_LOG.exists():
            return events

        try:
            with open(HISTORY_LOG, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if platform and ev.get("platform") != platform:
                        continue

                    pub_at = ev.get("published_at")
                    if not pub_at:
                        continue
                    try:
                        dt = parse_iso(pub_at)
                    except (ValueError, TypeError):
                        continue
                    if start <= dt < end:
                        events.append(ev)
        except OSError:
            pass

        return events

    def _discover_platforms(self) -> list[str]:
        """Get all platforms with learned data."""
        platforms = set()
        for key in ("hours", "days", "hashtags", "ctas", "content_types"):
            platforms.update(self._data.get(key, {}).keys())
        return sorted(platforms)

    @staticmethod
    def _confidence(sample_size: int) -> str:
        """Label confidence based on sample size."""
        if sample_size >= 20:
            return "high"
        elif sample_size >= 5:
            return "medium"
        return "low"

    def _load_data(self) -> dict[str, Any]:
        """Load learning data from disk."""
        if self.store_path.exists():
            try:
                return json.loads(self.store_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {"total_events": 0, "hours": {}, "days": {}, "hashtags": {},
                "ctas": {}, "content_types": {}, "caption_lengths": {}}

    def _save_data(self) -> None:
        """Persist learning data to disk."""
        try:
            self.store_path.write_text(
                json.dumps(self._data, indent=2), encoding="utf-8"
            )
        except OSError as e:
            logger.error(f"Failed to save learning data: {e}")


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Publishing Learning Loop")
    parser.add_argument("--recommend", action="store_true", help="Show recommendations")
    parser.add_argument("--weekly", action="store_true", help="Generate weekly report")
    parser.add_argument("--stats", action="store_true", help="Show learning stats")
    parser.add_argument("--best-times", metavar="PLATFORM", help="Best publish times")
    parser.add_argument("--best-ctas", metavar="PLATFORM", help="Best CTAs")
    parser.add_argument("--best-hashtags", metavar="PLATFORM", help="Best hashtags")
    parser.add_argument("--record",
                        nargs=6,
                        metavar=("POST_ID", "PLATFORM", "ACTION", "LIKES", "SHARES", "COMMENTS"),
                        help="Record a single event")

    args = parser.parse_args()
    ll = LearningLoop()

    if args.record:
        post_id, platform, action, likes, shares, comments = args.record
        ll.ingest_event(
            post_id=post_id,
            platform=platform,
            action=action,
            metrics={"likes": int(likes), "shares": int(shares), "comments": int(comments)},
        )
        print(f"Recorded {post_id} on {platform}: {action}")

    elif args.recommend:
        recs = ll.recommendations()
        if recs:
            for r in recs:
                print(f"[{r['priority']}] [{r['platform']}] [{r['category']}]")
                print(f"  {r['recommendation']}")
                print(f"  Confidence: {r['confidence']}\n")
        else:
            print("No recommendations yet — keep publishing!")

    elif args.weekly:
        report = ll.weekly_report()
        print(json.dumps(report, indent=2))

    elif args.stats:
        s = ll.stats()
        print(json.dumps(s, indent=2))

    elif args.best_times:
        times = ll.best_publish_times(args.best_times)
        print(json.dumps(times, indent=2))

    elif args.best_ctas:
        ctas = ll.best_ctas(args.best_ctas)
        print(json.dumps(ctas, indent=2))

    elif args.best_hashtags:
        tags = ll.best_hashtags(args.best_hashtags)
        print(json.dumps(tags, indent=2))

    else:
        parser.print_help()
