"""
Content Publisher Automation — The Calm Mind Blueprint
=====================================================
Automates posting across 8 platforms:
- WoopSocial: Instagram, TikTok, Facebook, Pinterest
- Playwright: Reddit, Quora, Medium, Bluesky

Usage:
    python automation_content_publisher.py --help
    python automation_content_publisher.py --all
    python automation_content_publisher.py --platform reddit
"""

import os
import sys
import json
import random
import time
from datetime import datetime
from pathlib import Path

# Load environment
from dotenv import load_dotenv
load_dotenv()

# ─── Content Database ───────────────────────────────────────────

CONTENT_POOL = {
    "tiktok": {
        "scripts": [
            {
                "hook": "Your brain is lying to you right now.",
                "technique": "5-4-3-2-1 Grounding",
                "steps": [
                    "5 things you can SEE",
                    "4 things you can TOUCH",
                    "3 things you can HEAR",
                    "2 things you can SMELL",
                    "1 thing you can TASTE"
                ],
                "cta": "21 techniques in The Calm Mind Blueprint — link in bio",
                "hashtags": "#anxietyrelief #groundingtechnique #mentalhealth #calmmind"
            },
            {
                "hook": "This takes 10 seconds and it's backed by neuroscience.",
                "technique": "Physiological Sigh",
                "steps": [
                    "Breathe in through nose — full inhale",
                    "One more sip of air at the top",
                    "Slow exhale through mouth"
                ],
                "cta": "21 techniques. One blueprint. Link in bio.",
                "hashtags": "#anxietytechnique #breathing #neuroscience #calmmind"
            },
            {
                "hook": "Anxiety makes everything feel urgent. Here's the hack.",
                "technique": "The 2-Minute Rule",
                "steps": [
                    "Will it matter in 2 minutes? Decide now.",
                    "Will it matter in 2 hours? Set an alarm.",
                    "Will it matter in 2 months? It's not an emergency."
                ],
                "cta": "One of 21 strategies in The Calm Mind Blueprint",
                "hashtags": "#anxietyhelp #overthinking #mentalhealth #calmmind"
            }
        ]
    },
    "instagram": {
        "captions": [
            "Your brain is not your enemy. It's just trying to protect you from threats that don't exist anymore.\n\nThe 5-4-3-2-1 technique is the fastest way to tell your nervous system \"we're safe now.\"\n\nTry it next time anxiety hits:\n\n5 things you can SEE\n4 things you can TOUCH\n3 things you can HEAR\n2 things you can SMELL\n1 thing you can TASTE\n\n21 evidence-based techniques. One complete system.\n→ Link in bio for The Calm Mind Blueprint\n\n#anxietyrelief #groundingtechnique #mentalhealthmatters #calmmind #anxietyawareness",
            "3am. Wide awake. Mind racing.\n\nHere's what's actually happening: your prefrontal cortex (the logical part) is offline during sleep. Your amygdala (the fear center) is running the show.\n\nYou are not broken. This is biology.\n\nOne technique that helps: Physiological Sigh.\nBreathe in deep. One more sip at the top. Slow exhale. Repeat 3 times.\n\n→ Want all 21 techniques? Link in bio.\n\n#overthinking #anxietyatsleep #mentalhealth #calmmind #nervoussystem",
            "Your anxiety is not:\n❌ A character flaw\n❌ A choice\n❌ Something you can \"just get over\"\n\nYour anxiety IS:\n✅ Your amygdala detecting a threat\n✅ Your nervous system in protection mode\n✅ A biological response you can retrain\n\nThe science is clear: your brain is neuroplastic. It CAN change.\n\nThe Calm Mind Blueprint is 21 steps of evidence-based techniques.\n→ Link in bio.\n\n#anxietytruth #mentalhealthawareness #neuroscience #calmmind"
        ]
    },
    "facebook": {
        "posts": [
            "Your nervous system is not broken. It's doing exactly what it evolved to do — keeping you safe.\n\nThe problem is it can't tell the difference between a real threat and a perceived threat.\n\nThat's why your heart races before a meeting. Why you can't sleep before a big day. Why your mind loops on worst-case scenarios.\n\nThe fix? Give your nervous system a new signal: \"We're safe.\"\n\nThat's what The Calm Mind Blueprint teaches. 21 techniques. Evidence-based. Practical.\n\n[Link in comments]",
            "When does your mind tend to race the most?\n\nFor me it's always 3am. No distractions, just me and every worry I've ever had.\n\nDrop your answer below 👇\n\n(I share what actually works in my free guide. Link in comments if you need it.)",
            "Quick anxiety tip:\n\nNext time you feel the spiral starting, pause and name:\n\n5 things you can SEE\n4 things you can TOUCH\n3 things you can HEAR\n2 things you can SMELL\n1 thing you can TASTE\n\nThis is called the 5-4-3-2-1 grounding technique. It forces your brain back to the present.\n\n21 more techniques like this in The Calm Mind Blueprint. Link in comments."
        ]
    },
    "pinterest": {
        "pins": [
            {"title": "21 Proven Steps to Overcome Chronic Anxiety", "description": "Complete anxiety relief guide with 21 evidence-based techniques including CBT exercises, breathing methods, sleep protocols, and a 21-day action plan. Perfect for chronic anxiety and overthinking."},
            {"title": "The Complete Anxiety Relief Toolkit", "description": "21 techniques backed by neuroscience. From breathing to CBT to sleep protocols. Your complete guide to a calmer mind."},
            {"title": "Free 7-Day Anxiety Relief Quick-Start Guide", "description": "Start your calm journey today. 7 techniques. 7 days. Evidence-based. Free download."},
            {"title": "How to Stop Overthinking at 3am", "description": "The 7-part night protocol that helps you fall asleep when your mind won't stop racing. Evidence-based sleep hygiene for anxiety."},
            {"title": "Box Breathing for Anxiety: Step-by-Step Guide", "description": "Navy SEAL technique for instant calm. 4-4-4-4 breathing pattern that activates your parasympathetic nervous system. Free printable guide."}
        ]
    },
    "reddit": {
        "posts": [
            {
                "subreddit": "r/Anxiety",
                "title": "I compiled 21 evidence-based anxiety techniques — here are the 5 that helped me most",
                "body": "I spent months researching what actually works for anxiety. Not Instagram advice. Actual peer-reviewed research.\n\nHere are the 5 techniques that made the biggest difference:\n\n**1. Physiological Sigh (10 seconds)**\nDouble inhale through nose + slow exhale through mouth. Stanford research shows this is the fastest nervous system reset. Works when nothing else does.\n\n**2. The Worry Window (15 minutes)**\nSchedule 15 min/day for worrying. Same time, same place. When worries pop up during the day, write them down and defer. Most feel trivial by the time your window comes.\n\n**3. The 2-Minute Rule**\nAnxiety makes everything feel urgent. Ask: Will this matter in 2 minutes? 2 hours? 2 months? Most \"emergencies\" are not.\n\n**4. Cognitive Defusion**\nInstead of \"I am anxious\" → \"I notice I'm having the thought that I am anxious.\" Creates space between you and the thought.\n\n**5. Box Breathing**\nInhale 4 sec → Hold 4 sec → Exhale 4 sec → Hold 4 sec. Navy SEAL technique. Forces your nervous system to calm down.\n\nI compiled all 21 techniques into a complete guide (link in profile) if anyone wants the full version.\n\nWould love to hear what's worked for you."
            },
            {
                "subreddit": "r/selfimprovement",
                "title": "What I learned after researching 21 anxiety management techniques",
                "body": "A few things that surprised me:\n\n1. **The most effective technique takes 10 seconds.** The physiological sigh (double inhale, slow exhale) outperformed 20-minute meditation in Stanford's study for immediate stress reduction.\n\n2. **Most people try the wrong things first.** Deep breathing is great, but timing matters more than technique. Use grounding during panic, breathing for maintenance, and CBT for rumination.\n\n3. **Consistency beats intensity.** Doing one 2-minute technique daily beats doing an hour once a month.\n\n4. **The anxiety-free identity is real.** After 21 days of consistent practice, the techniques become automatic. You don't \"manage\" anxiety anymore — you just live without it driving.\n\nFull guide with all 21 techniques: link in profile.\n\nHappy to answer questions about specific techniques."
            }
        ]
    },
    "bluesky": {
        "posts": [
            "Your anxiety is not a sign that something is wrong with you. It's a sign that your nervous system has been trying to protect you for too long. You can change it. Not by fighting it. By retraining it.",
            "Anxiety technique of the day: Physiological Sigh.\n1. Inhale through nose (full breath)\n2. One more sip of air at the top\n3. Slow exhale through mouth\nRepeat 3x. Nervous system reset. Takes 10 seconds.",
            "The goal isn't to never feel anxious. The goal is to not be afraid of feeling anxious. When you stop fighting the feeling, the feeling stops fighting back.",
            "3am thoughts aren't truth. They're just your brain spinning with no daylight to ground them. Wait until morning before making any big decisions about your life.",
            "Calm is not the absence of thought. It's the ability to choose which thoughts to follow.",
            "You don't need to fix your whole life today. You need to fix the next five minutes. That's it. That's enough."
        ]
    }
}


class ContentPublisher:
    """Main automation engine for publishing content across all platforms."""

    def __init__(self):
        self.project_root = Path("C:/Users/tnduk/Business-OS")
        self.log_file = self.project_root / "Businesses" / "Digital-Products-Business" / "publish-log.json"
        self.publish_log = self._load_log()

    # ─── JSON Package Pipeline ─────────────────────────────────┈

    def discover_packages(self, batch_dir: str = None) -> dict:
        """Discover the latest platform-package JSON files from Queue/.

        Args:
            batch_dir: Specific DAY-CONTENT-* directory name. If None, finds latest.

        Returns:
            {platform: Path} dict of discovered package files.
        """
        queue_dir = self.project_root / "Businesses" / "Digital-Products-Business" / "Queue"
        if not queue_dir.exists():
            return {}

        if batch_dir:
            candidates = [queue_dir / batch_dir]
        else:
            candidates = sorted(
                [d for d in queue_dir.iterdir() if d.is_dir() and d.name.startswith("DAY-CONTENT-")],
                reverse=True,
            )

        if not candidates:
            return {}

        latest = candidates[0]
        packages = {}
        for platform in [
            "pinterest", "instagram_carousel", "instagram_reel",
            "tiktok", "youtube_short", "youtube_longform", "email",
        ]:
            platform_dir = latest / platform
            if not platform_dir.exists():
                continue
            json_files = sorted(platform_dir.glob("*.json"))
            if json_files:
                packages[platform] = json_files[0]

        return packages

    def load_package(self, path: Path) -> dict:
        """Load and return a single platform package JSON."""
        with open(path) as f:
            return json.load(f)

    def load_all_packages(self, batch_dir: str = None) -> dict:
        """Discover and load all platform packages from the latest batch.

        Returns:
            {platform: package_dict} for all found packages.
        """
        discovered = self.discover_packages(batch_dir)
        loaded = {}
        for platform, path in discovered.items():
            try:
                loaded[platform] = self.load_package(path)
            except (json.JSONDecodeError, OSError) as e:
                print(f"  ⚠ Failed to load {platform} package: {e}")
        return loaded

    def extract_asset_manifest(self, packages: dict) -> list:
        """Extract all asset prompts from loaded packages into a flat manifest.

        Returns a list of dicts suitable for MCP media generation:
            {platform, asset_id, type, prompt, dimensions, ratio}
        """
        manifest = []
        for platform, pkg in packages.items():
            for asset in pkg.get("assets", []):
                manifest.append({
                    "platform": platform,
                    "content_idea": pkg.get("content_idea", ""),
                    "technique": pkg.get("technique", ""),
                    "asset_id": asset.get("id", ""),
                    "type": asset.get("type", "image"),
                    "prompt": asset.get("prompt", ""),
                    "dimensions": asset.get("dimensions", {}),
                    "ratio": asset.get("ratio", ""),
                    "scene": asset.get("scene"),
                    "brand_style_ref": asset.get("brand_style_ref"),
                })
        return manifest

    def print_package_summary(self, packages: dict):
        """Print a human-readable summary of loaded packages."""
        if not packages:
            print("  No packages loaded.")
            return
        print(f"{'─'*60}")
        print(f"  Loaded {len(packages)} platform packages:")
        for platform, pkg in sorted(packages.items()):
            content = pkg.get("content", {})
            cta = content.get("cta", {})
            utm = cta.get("utm", {})
            hook = content.get("hook", "")[:60]
            print(f"  [{platform}]")
            print(f"    Technique: {pkg.get('technique', 'N/A')}")
            print(f"    Hook: {hook}...")
            print(f"    UTM: source={utm.get('source', 'N/A')} | content={utm.get('content', 'N/A')}")
            print(f"    Assets: {len(pkg.get('assets', []))}")
            print()

    def _load_log(self):
        if self.log_file.exists():
            with open(self.log_file) as f:
                return json.load(f)
        return {"published": [], "failed": [], "last_run": None}

    def _save_log(self):
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.log_file, "w") as f:
            json.dump(self.publish_log, f, indent=2)

    def _log_publish(self, platform, content_id, status, error=None):
        entry = {
            "platform": platform,
            "content_id": content_id,
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "error": error
        }
        if status == "success":
            self.publish_log["published"].append(entry)
        else:
            self.publish_log["failed"].append(entry)
        self.publish_log["last_run"] = datetime.now().isoformat()
        self._save_log()

    def publish_all(self):
        """Publish to all platforms."""
        results = {}
        platforms = ["woopsocial", "reddit", "quora", "medium", "bluesky"]
        for platform in platforms:
            try:
                if platform == "woopsocial":
                    results[platform] = self._publish_woopsocial()
                elif platform == "reddit":
                    results[platform] = self._publish_reddit()
                elif platform == "quora":
                    results[platform] = self._publish_quora()
                elif platform == "medium":
                    results[platform] = self._publish_medium()
                elif platform == "bluesky":
                    results[platform] = self._publish_bluesky()
            except Exception as e:
                results[platform] = f"Failed: {str(e)}"
                self._log_publish(platform, "all", "failed", str(e))
        return results

    def _publish_woopsocial(self):
        """Publish via WoopSocial API (Instagram, Facebook, Pinterest, TikTok)."""
        print("[WoopSocial] Publishing via API...")
        # WoopSocial MCP handles these platforms
        # Requires OAuth-connected accounts
        print("[WoopSocial] Accounts must be connected via OAuth first")
        print("[WoopSocial] Use: mcp__woopsocial__posts_create()")
        return "pending_accounts"

    def _publish_reddit(self):
        """Publish to Reddit using Playwright browser automation."""
        print("[Reddit] Publishing via Playwright...")

        # Select random post
        post = random.choice(CONTENT_POOL["reddit"]["posts"])

        print(f"[Reddit] Selected: {post['title']}")
        print(f"[Reddit] Target: {post['subreddit']}")

        # TODO: Implement Playwright automation for Reddit
        # This requires Reddit account credentials
        print("[Reddit] Playwright script ready — needs account credentials")

        self._log_publish("reddit", post["title"][:50], "queued")
        return {"platform": "reddit", "post": post["title"], "status": "queued"}

    def _publish_quora(self):
        """Publish to Quora using Playwright."""
        print("[Quora] Publishing via Playwright...")
        # TODO: Implement Quora answer posting
        print("[Quora] Script ready — needs account credentials")
        return {"platform": "quora", "status": "queued"}

    def _publish_medium(self):
        """Publish to Medium using Playwright."""
        print("[Medium] Publishing via Playwright...")
        # TODO: Implement Medium article posting
        print("[Medium] Script ready — needs account credentials")
        return {"platform": "medium", "status": "queued"}

    def _publish_bluesky(self):
        """Publish to Bluesky using Playwright."""
        print("[Bluesky] Publishing via Playwright...")
        post = random.choice(CONTENT_POOL["bluesky"]["posts"])
        print(f"[Bluesky] Selected: {post[:50]}...")
        self._log_publish("bluesky", post[:50], "queued")
        return {"platform": "bluesky", "post": post[:50], "status": "queued"}

    def get_content_plan(self, days=7):
        """Generate a content plan for N days."""
        plan = {}
        for day in range(1, days + 1):
            date = datetime.now().strftime("%Y-%m-%d")
            plan[f"Day {day} ({date})"] = {
                "tiktok": len(CONTENT_POOL["tiktok"]["scripts"]),
                "instagram": len(CONTENT_POOL["instagram"]["captions"]),
                "facebook": len(CONTENT_POOL["facebook"]["posts"]),
                "pinterest": len(CONTENT_POOL["pinterest"]["pins"]),
                "reddit": len(CONTENT_POOL["reddit"]["posts"]),
                "bluesky": len(CONTENT_POOL["bluesky"]["posts"])
            }
        return plan

    def status_report(self):
        """Generate a status report of all publishing activity."""
        published_count = len(self.publish_log["published"])
        failed_count = len(self.publish_log["failed"])

        print("=" * 60)
        print("CONTENT PUBLISHER STATUS REPORT")
        print("=" * 60)
        print(f"Total published: {published_count}")
        print(f"Total failed: {failed_count}")
        print(f"Last run: {self.publish_log.get('last_run', 'Never')}")
        print()

        if self.publish_log["published"]:
            print("─" * 40)
            print("Recent publishes:")
            for entry in self.publish_log["published"][-5:]:
                print(f"  ✓ {entry['platform']}: {entry['content_id'][:40]}...")

        if self.publish_log["failed"]:
            print("─" * 40)
            print("Recent failures:")
            for entry in self.publish_log["failed"][-5:]:
                print(f"  ✗ {entry['platform']}: {entry.get('error', 'Unknown')}")

        print("=" * 60)


def main():
    publisher = ContentPublisher()

    if len(sys.argv) < 2 or sys.argv[1] in ("--help", "-h"):
        print("Content Publisher — The Calm Mind Blueprint")
        print()
        print("Usage:")
        print("  python automation_content_publisher.py --all       Publish to all platforms (legacy)")
        print("  python automation_content_publisher.py --status    Show publishing status")
        print("  python automation_content_publisher.py --plan      Show 7-day content plan")
        print("  python automation_content_publisher.py --platform reddit  Publish to specific platform")
        print("  python automation_content_publisher.py --discover            List JSON packages from latest generation")
        print("  python automation_content_publisher.py --asset-manifest      Extract asset prompts for MCP generation")
        print("  python automation_content_publisher.py --validate-packages   Validate packages against JSON schema")
        print()
        print("  ── NEW ENGINE ──")
        print("  python automation_content_publisher.py --new-engine        Publish all via PlatformPackage schema")
        print("  python automation_content_publisher.py --new-engine --queue QUEUE_DIR  Publish specific queue dir")
        print("  python automation_content_publisher.py --new-engine --platform tiktok  Publish single platform")
        print()
        print("Platforms: reddit, quora, medium, bluesky, woopsocial")
        print("NOTE: Legacy CONTENT_POOL is deprecated — use --new-engine for PlatformPackage schema.")
        return

    # ─── NEW ENGINE (Content Factory pipeline) ──────────────────
    if sys.argv[1] == "--new-engine":
        # Route to PublishingExecutor from the active Content Factory pipeline
        _EXECUTOR_DIR = Path(__file__).resolve().parent.parent.parent / "Production" / "Publishing-Execution-Manager"
        if str(_EXECUTOR_DIR) not in sys.path:
            sys.path.insert(0, str(_EXECUTOR_DIR))
        from publishing_executor import PublishingExecutor, PublishStatus

        executor = PublishingExecutor()
        queue_dir_name = None
        platform_filter = None

        if "--queue" in sys.argv:
            idx = sys.argv.index("--queue") + 1
            if idx < len(sys.argv):
                queue_dir_name = sys.argv[idx]
        if "--platform" in sys.argv:
            idx = sys.argv.index("--platform") + 1
            if idx < len(sys.argv):
                platform_filter = sys.argv[idx]

        # Resolve queue directory
        base_queue_root = Path(__file__).resolve().parent.parent.parent / "Queue"
        queue_path = None
        if queue_dir_name:
            candidate = base_queue_root / queue_dir_name
            if candidate.exists():
                queue_path = candidate
            elif (base_queue_root / queue_dir_name).exists():
                queue_path = base_queue_root / queue_dir_name
        else:
            candidates = sorted(
                [d for d in base_queue_root.iterdir() if d.is_dir() and d.name.startswith("DAY-")],
                key=lambda d: d.name,
                reverse=True,
            )
            # Filter to only dirs with a manifest.json
            valid = [d for d in candidates if (d / "manifest.json").exists()]
            if valid:
                queue_path = valid[0]

        if not queue_path:
            print("  [X] No DAY-* queues found in Queue/. Generate content first.")
            return

        print(f"  Using queue: {queue_path.name}")

        # Build publish jobs from the queue manifest
        manifest_path = queue_path / "manifest.json"
        if not manifest_path.exists():
            print(f"  [X] No manifest.json in {queue_path.name}. Cannot generate jobs.")
            return

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        jobs = []

        for platform_key, items in manifest.get("platforms", {}).items():
            if platform_filter and platform_key != platform_filter:
                continue

            # Only dispatch platforms the executor supports
            if platform_key not in ("tiktok", "instagram", "pinterest", "youtube", "bluesky"):
                print(f"  ~ [{platform_key:12s}] Skipped (manual platform)")
                continue

            for item in items:
                content_file = queue_path / item["file"]
                text = ""
                if content_file.exists():
                    text = content_file.read_text(encoding="utf-8").strip()

                jobs.append({
                    "video_path": None,
                    "image_path": None,
                    "content": {
                        "caption": text,
                        "text": text,
                        "platform": platform_key,
                        "post_type": "VIDEO" if platform_key == "tiktok" else "POST" if platform_key == "instagram" else "PIN",
                    },
                    "platform": platform_key,
                })

        if not jobs:
            print("  [X] No publishable jobs found in queue.")
            return

        print(f"  Submitting {len(jobs)} publish jobs...")
        batch_id = executor.submit_batch(jobs)
        results = executor.execute_batch(batch_id=batch_id)

        # Print summary
        success = sum(1 for r in results if r.get("status") == PublishStatus.PUBLISHED.value)
        failed = sum(1 for r in results if r.get("status") == PublishStatus.FAILED.value)
        skipped = sum(1 for r in results if r.get("status") == PublishStatus.SKIPPED.value)
        print(f"\n{'='*60}")
        print(f"  PUBLISH RESULTS: {len(results)} total | {success} success | {failed} failed | {skipped} skipped")
        print(f"{'='*60}")
        for r in results:
            status = r.get("status", "?")
            err = r.get("error", "")
            icon = {"published": "[OK]", "failed": "[FAIL]", "skipped": "[SKIP]", "saved_for_buffer": "[BUF]"}.get(status, f"[{status}]")
            print(f"  {icon} {r.get('platform', '?'):20s} {status:7s} {err or ''}")
        return

    # ─── LEGACY COMMANDS ──────────────────────────────────────
    if sys.argv[1] == "--all":
        print("  [DEPRECATED] Using legacy CONTENT_POOL. Use --new-engine for PlatformPackage schema.")
        results = publisher.publish_all()
        print(json.dumps(results, indent=2))

    elif sys.argv[1] == "--status":
        publisher.status_report()

    elif sys.argv[1] == "--plan":
        plan = publisher.get_content_plan(7)
        for day, content in plan.items():
            print(f"\n{day}")
            for platform, count in content.items():
                print(f"  {platform}: {count} pieces")

    elif sys.argv[1] == "--platform":
        if len(sys.argv) < 3:
            print("Specify a platform: reddit, quora, medium, bluesky, woopsocial")
            return
        platform = sys.argv[2]
        if platform == "reddit":
            publisher._publish_reddit()
        elif platform == "woopsocial":
            publisher._publish_woopsocial()
        # Add others as implemented

    # ─── JSON Package Pipeline Commands ────────────────────────
    elif sys.argv[1] == "--discover":
        """Discover latest generation batch and list packages."""
        packages = publisher.load_all_packages()
        discovered = publisher.discover_packages()
        if not discovered:
            print("No DAY-CONTENT-* packages found in Queue/.")
            return
        print(f"Found {len(discovered)} packages:")
        for platform, path in sorted(discovered.items()):
            print(f"  {platform}: {path}")
        publisher.print_package_summary(packages)

    elif sys.argv[1] == "--asset-manifest":
        """Extract asset prompts from packages for MCP media generation."""
        batch_dir = sys.argv[2] if len(sys.argv) > 2 else None
        packages = publisher.load_all_packages(batch_dir)
        manifest = publisher.extract_asset_manifest(packages)
        print(json.dumps(manifest, indent=2))
        print(f"\n{len(manifest)} assets ready for MCP generation.")

    elif sys.argv[1] == "--validate-packages":
        """Validate all loaded packages against JSON schemas."""
        batch_dir = sys.argv[2] if len(sys.argv) > 2 else None
        packages = publisher.load_all_packages(batch_dir)
        if not packages:
            print("No packages found.")
            return
        schema_dir = publisher.project_root / "Businesses" / "Digital-Products-Business" / "Queue" / "schemas"
        package_schema_path = schema_dir / "platform-package.json"
        if not package_schema_path.exists():
            print("Schema file not found. Run with --no-validate during generation.")
            return
        try:
            import jsonschema
            with open(package_schema_path) as f:
                schema = json.load(f)
            validator = jsonschema.Draft7Validator(schema)
            all_ok = True
            for platform, pkg in sorted(packages.items()):
                errors = list(validator.iter_errors(pkg))
                if errors:
                    all_ok = False
                    print(f"  ✗ {platform}: {len(errors)} schema errors")
                    for e in errors[:3]:
                        print(f"      {'.'.join(str(p) for p in e.path)}: {e.message}")
                else:
                    print(f"  ✓ {platform}: valid")
            if all_ok:
                print(f"\nAll {len(packages)} packages valid ✅")
        except ImportError:
            print("jsonschema not installed. Install with: pip install jsonschema")


if __name__ == "__main__":
    main()
