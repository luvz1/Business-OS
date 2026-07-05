"""
30-Day Content Inventory Generator.

Processes 10 NSR topics × 4 platforms → hooks, scripts, visual strategies, scores.
Outputs complete JSON inventory for the revenue report.
"""
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

load_dotenv()

# Paths
ROOT = Path(__file__).resolve().parent.parent  # Business-OS
CREATIVE = ROOT / "Businesses" / "Digital-Products-Business" / "Creative"
OUTPUT = ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "output"
REPORT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "reports"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"

sys.path.insert(0, str(CREATIVE))

from hook_director import generate_hook_report
from retention_director import generate_script
from visual_director import recommend_visual_format
from quality_scorer import score_content, ContentScore
from provider import call_llm_for_task

logger = logging.getLogger("inventory_generator")

# ── Config ───────────────────────────────────────────────────────────────

PLATFORMS = ["tiktok", "youtube_short", "instagram", "pinterest"]
TOPICS_FILE = QUEUE_DIR / "nsr-topics.json"
INVENTORY_OUTPUT = OUTPUT / "30day_content_inventory.json"
PROGRESS_FILE = OUTPUT / "inventory_progress.json"


def load_topics() -> list[dict]:
    with open(TOPICS_FILE) as f:
        data = json.load(f)
    return data["topics"]


def generate_platform_content(topic_data: dict, platform: str) -> dict | None:
    """Generate hooks, script, and visual strategy for one topic + platform."""
    topic = topic_data["topic"]
    audience = topic_data["audience"]
    content_type = topic_data["content_type"]

    # Step 1: Generate hooks (once per topic, using primary platform)
    hooks_result = generate_hook_report(
        topic=topic,
        platform=platform,
        audience=audience,
    )
    top_hook = hooks_result.get("top_hook", {})
    top_hook_text = top_hook.get("hook", "")
    top_hook_score = top_hook.get("composite_score", 0)

    if not top_hook_text:
        logger.warning("No hook generated for %s on %s", topic, platform)
        return None

    # Step 2: Generate retention script
    script_result = generate_script(
        topic=topic,
        hook=top_hook_text,
        platform=platform,
        audience=audience,
    )
    script_text = ""
    body_text = ""
    cta_text = ""
    if script_result:
        segments = script_result.get("segments", [])
        if segments:
            script_text = "\n".join(
                f"[{s.get('segment', s.get('name', 'segment'))}] {s.get('text', '')}"
                for s in segments
            )
            body_text = " ".join(
                s.get("text", "") for s in segments[1:-1]
            )
            cta_text = segments[-1].get("text", "") if len(segments) > 1 else ""

    # Step 3: Recommend visual format
    visual_result = recommend_visual_format(
        topic=topic,
        platform=platform,
        audience=audience,
        content_type=content_type,
    )
    visual_format = visual_result.get("format", "motion_graphics") if visual_result else "motion_graphics"

    # Step 4: Score content quality
    score_result = score_content(
        hook=top_hook_text,
        body=body_text or top_hook_text,
        cta=cta_text or "Follow for more science-backed content",
        platform=platform,
        topic=topic,
        content_id=f"{topic_data['id']}_{platform}",
        provider="nvidia",
        fallback_to_heuristic=True,
    )

    return {
        "topic_id": topic_data["id"],
        "topic": topic,
        "platform": platform,
        "angle": topic_data.get("angle", ""),
        "content_type": content_type,
        "audience": audience,
        "hook": {
            "text": top_hook_text,
            "score": top_hook_score,
            "category": top_hook.get("category", ""),
        },
        "script": {
            "text": script_text,
            "words": script_result.get("total_estimated_words", 0) if script_result else 0,
            "tone": script_result.get("tone", "") if script_result else "",
        },
        "visual_strategy": {
            "format": visual_format,
            "confidence": visual_result.get("confidence", "medium") if visual_result else "medium",
        },
        "quality_score": score_result.composite_score,
        "quality_dimensions": {
            k: {
                "score": v.score,
                "rationale": v.rationale,
            }
            for k, v in score_result.dimensions.items()
        },
        "recommendation": score_result.recommendation,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def generate_inventory():
    """Generate the full 30-day content inventory."""
    topics = load_topics()
    total = len(topics) * len(PLATFORMS)
    inventory = {
        "meta": {
            "name": "30-Day Content Inventory — Nervous System Regulation",
            "generated": datetime.now(timezone.utc).isoformat(),
            "total_topics": len(topics),
            "total_platforms": len(PLATFORMS),
            "target_items": total,
            "generator": "Business-OS Production Pipeline",
        },
        "topics": [],
    }

    completed = 0
    failed = 0
    start_time = time.time()

    for topic_data in topics:
        topic_entry = {
            "id": topic_data["id"],
            "topic": topic_data["topic"],
            "angle": topic_data.get("angle", ""),
            "platforms": [],
        }

        for platform in PLATFORMS:
            print(f"\n  [{topic_data['id']}] {topic_data['topic'][:40]:40s} | {platform:15s} | ", end="", flush=True)
            try:
                content = generate_platform_content(topic_data, platform)
                if content:
                    topic_entry["platforms"].append(content)
                    completed += 1
                    print(f"score={content['quality_score']:.1f} | {content['recommendation']}")
                else:
                    failed += 1
                    print("SKIPPED")
            except Exception as exc:
                failed += 1
                print(f"ERROR: {exc}")
                logger.error("Failed %s on %s: %s", topic_data["id"], platform, exc)

        inventory["topics"].append(topic_entry)

        # Save progress after each topic
        elapsed = time.time() - start_time
        progress = {
            "completed": completed,
            "failed": failed,
            "elapsed_seconds": int(elapsed),
            "items_per_second": round(completed / elapsed, 2) if elapsed > 0 else 0,
        }
        with open(PROGRESS_FILE, "w") as f:
            json.dump(progress, f, indent=2)

    # Save inventory
    elapsed = time.time() - start_time
    inventory["meta"]["completed"] = completed
    inventory["meta"]["failed"] = failed
    inventory["meta"]["elapsed_seconds"] = int(elapsed)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    with open(INVENTORY_OUTPUT, "w") as f:
        json.dump(inventory, f, indent=2, default=str)

    print(f"\n{'='*60}")
    print(f"INVENTORY COMPLETE")
    print(f"{'='*60}")
    print(f"  Items: {completed}/{total} completed, {failed} failed")
    print(f"  Time:  {elapsed:.0f}s ({elapsed/60:.1f} min)")
    print(f"  Rate:  {completed/elapsed:.2f} items/sec" if elapsed > 0 else "")
    print(f"  Saved: {INVENTORY_OUTPUT}")

    return inventory


def generate_report(inventory: dict):
    """Generate the revenue report with rankings and recommendations."""
    # Flatten all content items
    all_items = []
    for topic in inventory["topics"]:
        for item in topic["platforms"]:
            all_items.append(item)

    if not all_items:
        print("No items to report on.")
        return

    # Rank by composite score
    ranked = sorted(all_items, key=lambda x: x["quality_score"], reverse=True)

    # Best hooks
    best_hooks = sorted(
        all_items,
        key=lambda x: x.get("quality_dimensions", {}).get("hook_strength", {}).get("score", 0),
        reverse=True,
    )

    # Best scripts (by retention)
    best_scripts = sorted(
        all_items,
        key=lambda x: x.get("quality_dimensions", {}).get("retention", {}).get("score", 0),
        reverse=True,
    )

    # Publish recommendations
    publish = [i for i in all_items if i.get("recommendation") == "publish"]

    report = {
        "report_type": "Revenue Generation Report",
        "generated": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_items": len(all_items),
            "publish_recommended": len(publish),
            "average_score": round(
                sum(i["quality_score"] for i in all_items) / len(all_items), 2
            ),
            "highest_score": max(i["quality_score"] for i in all_items),
            "lowest_score": min(i["quality_score"] for i in all_items),
        },
        "top_10_content": [
            {
                "rank": i + 1,
                "topic": item["topic"],
                "platform": item["platform"],
                "hook": item["hook"]["text"],
                "score": item["quality_score"],
                "visual_format": item["visual_strategy"]["format"],
                "recommendation": item["recommendation"],
            }
            for i, item in enumerate(ranked[:10])
        ],
        "best_hooks": [
            {
                "rank": i + 1,
                "topic": item["topic"],
                "platform": item["platform"],
                "hook": item["hook"]["text"],
                "hook_score": item["hook"]["score"],
                "hook_strength_score": item.get("quality_dimensions", {}).get("hook_strength", {}).get("score"),
            }
            for i, item in enumerate(best_hooks[:5])
        ],
        "best_scripts_by_retention": [
            {
                "rank": i + 1,
                "topic": item["topic"],
                "platform": item["platform"],
                "retention_score": item.get("quality_dimensions", {}).get("retention", {}).get("score"),
                "rationale": item.get("quality_dimensions", {}).get("retention", {}).get("rationale", ""),
            }
            for i, item in enumerate(best_scripts[:5])
        ],
        "publish_recommendations": [
            {
                "topic": item["topic"],
                "platform": item["platform"],
                "hook": item["hook"]["text"],
                "score": item["quality_score"],
                "visual_format": item["visual_strategy"]["format"],
            }
            for item in publish
        ],
        "platform_distribution": {
            p: len([i for i in all_items if i["platform"] == p])
            for p in PLATFORMS
        },
        "by_platform_average_score": {
            p: round(
                sum(i["quality_score"] for i in all_items if i["platform"] == p)
                / max(1, len([i for i in all_items if i["platform"] == p])),
                2,
            )
            for p in PLATFORMS
        },
    }

    report_path = REPORT_DIR / "revenue_generation_report.json"
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nREPORT SAVED: {report_path}")
    return report


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    print("=" * 60)
    print("30-DAY CONTENT INVENTORY GENERATOR")
    print("=" * 60)
    print(f"Topics:   10 (Nervous System Regulation)")
    print(f"Platforms: {', '.join(PLATFORMS)}")
    print(f"Target:   40 content items")
    print("=" * 60)

    inventory = generate_inventory()

    print(f"\nGenerating report...")
    report = generate_report(inventory)

    # Print summary
    print(f"\n{'='*60}")
    print("REVENUE GENERATION REPORT — SUMMARY")
    print(f"{'='*60}")
    if report:
        s = report["summary"]
        print(f"  Items scored:          {s['total_items']}")
        print(f"  Average score:         {s['average_score']}/10")
        print(f"  Highest score:         {s['highest_score']}/10")
        print(f"  Publish recommendations: {s['publish_recommended']}")
        print()
        print("  Top 5 Content:")
        for item in report["top_10_content"][:5]:
            print(f"    #{item['rank']} [{item['score']}/10] {item['topic'][:35]:35s} | {item['platform']:15s}")
        print()
        print("  Best Hooks:")
        for item in report["best_hooks"][:3]:
            print(f"    #{item['rank']} [{item['hook_strength_score']}/10] {item['hook'][:60]}...")
        print()
        print("  Platform Average Scores:")
        for p, avg in report["by_platform_average_score"].items():
            print(f"    {p:15s}: {avg}/10")


if __name__ == "__main__":
    main()
