#!/usr/bin/env python3
"""Comment monitoring engine — checks Reddit, Bluesky, Quora for new engagement.

Monitors discussions on posted content and captures:
  - New comments and replies
  - Questions people ask
  - Pain points mentioned
  - Objections raised
  - Language patterns used

Usage:
    python Scripts/monitoring/comment_monitor.py                  # Run all monitors
    python Scripts/monitoring/comment_monitor.py --platform reddit # Single platform
    python Scripts/monitoring/comment_monitor.py --report         # Generate insights report
"""

import json
import os
import sys
import asyncio
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
MONITOR_DIR = ROOT / "Analytics" / "monitoring"
INSIGHTS_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "audience-insights"


def log(platform: str, event_type: str, data: dict):
    """Log a monitoring event."""
    MONITOR_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "type": event_type,
        "data": data,
    }
    log_file = MONITOR_DIR / f"monitor-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def load_insights() -> dict:
    """Load existing audience insights."""
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    insights_file = INSIGHTS_DIR / "aggregated-insights.json"
    if insights_file.exists():
        try:
            return json.loads(insights_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {
        "pain_points": {},
        "questions": [],
        "objections": [],
        "language_patterns": {},
        "desired_outcomes": [],
        "last_updated": None,
    }


def save_insights(insights: dict):
    """Save aggregated insights."""
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    insights["last_updated"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    insights_file = INSIGHTS_DIR / "aggregated-insights.json"
    insights_file.write_text(json.dumps(insights, indent=2), encoding="utf-8")
    print(f"  [OK] Insights saved to {insights_file}")


async def monitor_reddit() -> int:
    """Check Reddit for new comments/replies on our posts."""
    print("\n  -- Checking Reddit...")
    count = 0

    try:
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                storage_state=str(ROOT / "Businesses" / "Digital-Products-Business" / "sessions" / "reddit_state.json"),
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            )
            page = await ctx.new_page()

            # Check our profile for recent posts and comments
            await page.goto("https://www.reddit.com/user/blueprintcalmmind/", timeout=60000, wait_until="domcontentloaded")
            await asyncio.sleep(5)

            # Look for comment/reply indicators
            content = await page.text_content("body") or ""

            # Check for notifications
            await page.goto("https://www.reddit.com/notifications", timeout=60000, wait_until="domcontentloaded")
            await asyncio.sleep(3)

            notif_content = await page.text_content("body") or ""
            if "no notifications" not in notif_content.lower()[:500]:
                # There might be notifications — try to extract
                try:
                    # Look for notification items
                    items = await page.evaluate("""
                        () => {
                            const notifs = document.querySelectorAll('[data-testid="notification"]');
                            return Array.from(notifs).slice(0, 10).map(n => n.textContent?.trim() || '');
                        }
                    """)
                    if items:
                        for item in items:
                            log("reddit", "notification", {"text": item[:200]})
                            count += 1
                        print(f"  [NOTIF] {len(items)} notifications found")
                    else:
                        print(f"  [OK] No new notifications")
                except Exception as e:
                    print(f"  [X] Could not extract notifications: {e}")
            else:
                print(f"  [OK] No new notifications")

            # Check our recent posts for comments
            await page.goto("https://www.reddit.com/user/blueprintcalmmind/submitted/", timeout=60000)
            await asyncio.sleep(3)

            post_links = await page.evaluate("""
                () => {
                    const links = document.querySelectorAll('a[href*="/r/"][href*="/comments/"]');
                    return Array.from(links).slice(0, 5).map(a => ({
                        title: a.textContent?.trim() || '',
                        url: a.href
                    }));
                }
            """)

            for post in post_links:
                if post["url"]:
                    await page.goto(post["url"], timeout=60000)
                    await asyncio.sleep(3)

                    comments = await page.evaluate("""
                        () => {
                            const commentEls = document.querySelectorAll('[data-testid="comment"]');
                            return Array.from(commentEls).slice(0, 10).map(c => ({
                                author: c.querySelector('[data-testid="comment-author"]')?.textContent?.trim() || 'unknown',
                                text: c.textContent?.trim()?.substring(0, 300) || ''
                            }));
                        }
                    """)
                    for c in comments:
                        if c["text"] and c["author"] != "blueprintcalmmind":
                            log("reddit", "comment", {
                                "post_title": post["title"][:100],
                                "author": c["author"],
                                "text": c["text"][:300],
                            })
                            count += 1
                            print(f"  [COMMENT] u/{c['author']}: {c['text'][:80]}...")

            await browser.close()

    except ImportError:
        print("  [X] playwright not installed. Run: pip install playwright")
        print("      Then: playwright install chromium")
    except Exception as e:
        print(f"  [X] Reddit monitor error: {e}")

    print(f"  [OK] Reddit: {count} new events")
    return count


async def monitor_bluesky() -> int:
    """Check Bluesky for replies/likes on our posts."""
    print("\n  -- Checking Bluesky...")
    count = 0

    try:
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                storage_state=str(ROOT / "Businesses" / "Digital-Products-Business" / "sessions" / "bluesky_state.json"),
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            )
            page = await ctx.new_page()

            # Go to notifications
            await page.goto("https://bsky.app/notifications", timeout=60000, wait_until="domcontentloaded")
            await asyncio.sleep(5)

            content = await page.text_content("body") or ""

            # Try to extract notifications
            try:
                notifs = await page.evaluate("""
                    () => {
                        const items = document.querySelectorAll('[data-testid="notificationItem"]');
                        if (items.length > 0) {
                            return Array.from(items).slice(0, 20).map(n => n.textContent?.trim() || '');
                        }
                        // Fallback: look for any notification-like elements
                        const links = document.querySelectorAll('a');
                        const notifLinks = [];
                        for (const link of links) {
                            const text = link.textContent?.trim();
                            if (text && (text.includes('replied') || text.includes('liked') || text.includes('followed'))) {
                                notifLinks.push(text.substring(0, 200));
                            }
                        }
                        return notifLinks.slice(0, 10);
                    }
                """)

                if notifs:
                    for n in notifs:
                        log("bluesky", "notification", {"text": n[:200]})
                        count += 1
                    print(f"  [NOTIF] {len(notifs)} notifications found")
                else:
                    print(f"  [OK] No new notifications")
            except Exception as e:
                print(f"  [X] Could not extract: {e}")

            await browser.close()

    except ImportError:
        print("  [X] playwright not installed")
    except Exception as e:
        print(f"  [X] Bluesky monitor error: {e}")

    print(f"  [OK] Bluesky: {count} new events")
    return count


async def monitor_quora() -> int:
    """Check Quora for answers/votes on our content."""
    print("\n  -- Checking Quora...")
    count = 0

    try:
        from playwright.async_api import async_playwright

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            ctx = await browser.new_context(
                storage_state=str(ROOT / "Businesses" / "Digital-Products-Business" / "sessions" / "quora_state.json"),
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            )
            page = await ctx.new_page()

            # Check Quora profile/notifications
            await page.goto("https://www.quora.com/notifications", timeout=60000, wait_until="domcontentloaded")
            await asyncio.sleep(5)

            content = await page.text_content("body") or ""
            if "notification" in content.lower()[:2000]:
                # Try to extract
                notifs = await page.evaluate("""
                    () => {
                        const items = document.querySelectorAll('[class*="notification"], [class*="Notification"]');
                        return Array.from(items).slice(0, 10).map(n => n.textContent?.trim()?.substring(0, 200) || '');
                    }
                """)
                if notifs:
                    for n in notifs:
                        log("quora", "notification", {"text": n})
                        count += 1
                    print(f"  [NOTIF] {len(notifs)} notifications found")
                else:
                    print(f"  [OK] No new notifications (or couldn't parse)")
            else:
                print(f"  [OK] No new notifications")

            await browser.close()

    except ImportError:
        print("  [X] playwright not installed")
    except Exception as e:
        print(f"  [X] Quora monitor error: {e}")

    print(f"  [OK] Quora: {count} new events")
    return count


def generate_insights_report():
    """Generate an insights report from collected monitoring data."""
    print(f"\n  {'='*50}")
    print(f"  GENERATING AUDIENCE INSIGHTS")
    print(f"  {'='*50}")

    insights = load_insights()
    today = datetime.now().strftime("%Y-%m-%d")

    # Read today's monitoring data
    monitor_file = MONITOR_DIR / f"monitor-{today}.jsonl"
    if not monitor_file.exists():
        print("  [X] No monitoring data for today")
        return

    lines = [l for l in monitor_file.read_text(encoding="utf-8").strip().split("\n") if l]

    # Categorize findings
    comments = []
    questions = []
    pain_points_count = {}
    for line in lines:
        try:
            entry = json.loads(line)
            text = entry.get("data", {}).get("text", "") or entry.get("data", {}).get("text", "")
            if not text:
                continue

            comments.append(entry)

            # Detect questions
            if "?" in text:
                questions.append({"text": text[:200], "platform": entry["platform"]})

            # Detect pain points
            pain_keywords = [
                "anxiety", "stress", "panic", "worry", "fear", "overwhelm",
                "can't sleep", "insomnia", "ruminate", "spiral", "trigger",
                "nervous", "tense", "tight", "heavy", "racing",
            ]
            text_lower = text.lower()
            for kw in pain_keywords:
                if kw in text_lower:
                    pain_points_count[kw] = pain_points_count.get(kw, 0) + 1

            # Detect objections
            objection_keywords = [
                "doesn't work", "not working", "tried everything", "too expensive",
                "scam", "fake", "snake oil", "doubt", "skeptical",
            ]
            for okw in objection_keywords:
                if okw in text_lower:
                    if "objections" not in insights:
                        insights["objections"] = []
                    insights["objections"].append({"text": text[:200], "platform": entry["platform"]})

        except (json.JSONDecodeError, KeyError):
            continue

    # Update insights
    for kw, count in pain_points_count.items():
        insights["pain_points"][kw] = insights["pain_points"].get(kw, 0) + count

    for q in questions:
        insights["questions"].append(q)

    # Trim to last 100
    insights["questions"] = insights["questions"][-100:]
    insights["objections"] = insights["objections"][-50:]

    # Generate report markdown
    report = []
    report.append(f"# Audience Insights Report — {today}")
    report.append("")
    report.append(f"**Generated:** {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}")
    report.append(f"**Sources:** {len(comments)} events from Reddit, Bluesky, Quora")
    report.append("")
    report.append("## Summary")
    report.append("")
    report.append(f"- **Total events today:** {len(comments)}")
    report.append(f"- **Questions asked:** {len(questions)}")
    report.append(f"- **Pain points detected:** {len(pain_points_count)}")
    report.append(f"- **Total objections tracked:** {len(insights.get('objections', []))}")
    report.append("")

    if pain_points_count:
        report.append("## Top Pain Points (Today)")
        report.append("")
        for kw, count in sorted(pain_points_count.items(), key=lambda x: -x[1])[:10]:
            report.append(f"- **{kw}**: {count} mentions")
        report.append("")

    if questions:
        report.append("## Questions People Are Asking")
        report.append("")
        for q in questions[-10:]:
            report.append(f"- [{q['platform']}] {q['text'][:150]}")
        report.append("")

    if insights.get("objections"):
        report.append("## Objections Raised")
        report.append("")
        for o in insights["objections"][-5:]:
            report.append(f"- [{o['platform']}] {o['text'][:150]}")
        report.append("")

    report.append("## Recommended Actions")
    report.append("")
    if questions:
        report.append("1. **Create content** addressing the top questions asked")
    if pain_points_count:
        report.append("2. **Double down** on content for most-mentioned pain points")
    if insights.get("objections"):
        report.append("3. **Address objections** directly in offer/messaging")
    report.append("4. **Feed insights** to Content Research agents for next content batch")
    report.append("")

    # Save report
    report_dir = INSIGHTS_DIR / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"insights-{today}.md"
    report_file.write_text("\n".join(report), encoding="utf-8")

    print(f"\n  [OK] Report saved: {report_file}")

    # Save updated insights
    save_insights(insights)

    print(f"\n  [OK] {len(comments)} events processed")
    print(f"       {len(questions)} questions found")
    print(f"       {len(pain_points_count)} pain point categories hit")


async def run_monitors(platform: Optional[str] = None):
    """Run all or specified platform monitors."""
    total = 0

    if platform in (None, "reddit"):
        total += await monitor_reddit()
    if platform in (None, "bluesky"):
        total += await monitor_bluesky()
    if platform in (None, "quora"):
        total += await monitor_quora()

    return total


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Comment Monitoring Engine")
    parser.add_argument("--platform", choices=["reddit", "bluesky", "quora"], help="Single platform to monitor")
    parser.add_argument("--report", action="store_true", help="Generate insights report from collected data")
    parser.add_argument("--cycle", action="store_true", help="Full cycle: monitor + report")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  COMMENT MONITORING ENGINE")
    print(f"{'='*60}")

    if args.report:
        generate_insights_report()
        return

    if args.cycle or not args.platform:
        # Full cycle
        total = asyncio.run(run_monitors(None))
        if total > 0:
            print(f"\n  [OK] Total: {total} new events detected")
        else:
            print(f"\n  [OK] No new events detected")

        generate_insights_report()
    else:
        total = asyncio.run(run_monitors(args.platform))
        print(f"\n  [OK] {args.platform}: {total} events")

    print()


if __name__ == "__main__":
    main()
