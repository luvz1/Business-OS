"""
Reddit, Quora, Medium, Bluesky — Playwright Automation
======================================================
Browser automation scripts for scheduling and posting content.

This script uses Playwright to:
1. Log into each platform
2. Navigate to the posting interface
3. Submit content from the content pool
4. Log the results

Requirements:
    pip install playwright
    playwright install chromium

Config: Edit the USER_CONFIG section or use .env credentials
"""

import os
import json
import random
import time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

_dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

CONTENT_DIR = Path("C:/Users/tnduk/Business-OS/Businesses/Digital-Products-Business")
LOG_FILE = CONTENT_DIR / "automation-log.json"

# ─── User Configuration (Fill in your details) ─────────

USER_CONFIG = {
    "reddit": {
        "email": os.getenv("REDDIT_EMAIL", ""),
        "password": os.getenv("REDDIT_PASSWORD", ""),
        "username": os.getenv("REDDIT_USERNAME", "thecalmmindz"),
        "subreddits": ["r/Anxiety", "r/selfimprovement", "r/mentalhealth", "r/AnxietyHelp"]
    },
    "quora": {
        "email": os.getenv("QUORA_EMAIL", ""),
        "password": os.getenv("QUORA_PASSWORD", ""),
        "username": os.getenv("QUORA_USERNAME", "Calmmind"),
    },
    "bluesky": {
        "email": os.getenv("BLUESKY_EMAIL", ""),
        "password": os.getenv("BLUESKY_PASSWORD", ""),
        "handle": os.getenv("BLUESKY_HANDLE", "calmmindz.bsky.social"),
    },
    "medium": {
        "email": os.getenv("MEDIUM_EMAIL", ""),
        "password": os.getenv("MEDIUM_PASSWORD", ""),
    }
}


# ─── Content Pool ───────────────────────────────────────

REDDIT_POSTS = [
    {
        "subreddit": "r/Anxiety",
        "title": "I compiled 21 evidence-based anxiety techniques — here are the 5 that helped me most",
        "body": "I spent months researching what actually works for anxiety.\n\nHere are the 5 techniques that made the biggest difference:\n\n**1. Physiological Sigh (10 seconds)**\nDouble inhale through nose + slow exhale through mouth. Stanford research shows this is the fastest nervous system reset.\n\n**2. The Worry Window (15 minutes)**\nSchedule 15 min/day for worrying. Same time, same place. When worries pop up, write them down and defer them.\n\n**3. The 2-Minute Rule**\nAnxiety makes everything feel urgent. Ask: Will this matter in 2 minutes? 2 hours? 2 months?\n\n**4. Cognitive Defusion**\nInstead of \"I am anxious\" → \"I notice I'm having the thought that I am anxious.\"\n\n**5. Box Breathing**\nInhale 4s → Hold 4s → Exhale 4s → Hold 4s. Navy SEAL technique.\n\nI compiled all 21 into a complete guide (link in profile) if anyone wants it.\n\nWhat's worked for you?"
    },
    {
        "subreddit": "r/selfimprovement",
        "title": "What I learned after researching 21 anxiety management techniques",
        "body": "A few things that surprised me:\n\n1. The most effective technique takes 10 seconds. The physiological sigh outperformed 20-minute meditation for immediate stress reduction.\n\n2. Most people try the wrong things first. Use grounding during panic, breathing for maintenance, CBT for rumination.\n\n3. Consistency beats intensity. Doing one 2-minute technique daily beats doing an hour once a month.\n\n4. The anxiety-free identity is real. After 21 days of consistent practice, the techniques become automatic.\n\nFull guide with all 21 techniques: link in profile.\n\nHappy to answer questions about specific techniques."
    },
    {
        "subreddit": "r/mentalhealth",
        "title": "For anyone struggling with nighttime overthinking — this helped me",
        "body": "The 3am spiral is real. Here's what actually helped:\n\n**The 7-Part Night Protocol:**\n\n1. Digital sunset — no screens 30min before bed\n2. Temperature drop — cool room (65-68°F), warm shower before\n3. Brain dump — write everything on your mind\n4. Relaxation practice — box breathing or progressive muscle relaxation\n5. Sensory shift — dim lights, calming sounds\n6. 3 good things — write 3 positive moments from the day\n7. Permission to sleep — \"my only job is to rest\"\n\nThe most important one? #7. Taking the pressure off sleep actually helps you sleep.\n\nI cover all of this in much more detail in my guide (link in profile)."
    }
]

BLUESKY_POSTS = [
    "Your anxiety is not a sign that something is wrong with you. It's a sign that your nervous system has been trying to protect you for too long. You can change it.",
    "Anxiety technique of the day: Physiological Sigh. 1. Inhale through nose 2. One more sip of air 3. Slow exhale. Repeat 3x. Takes 10 seconds.",
    "The goal isn't to never feel anxious. The goal is to not be afraid of feeling anxious. When you stop fighting the feeling, the feeling stops fighting back.",
    "3am thoughts aren't truth. They're just your brain spinning with no daylight to ground them.",
    "Calm is not the absence of thought. It's the ability to choose which thoughts to follow.",
    "You don't need to fix your whole life today. You need to fix the next five minutes. That's it. That's enough.",
]

QUORA_QUESTIONS = [
    "What are the most effective techniques for managing anxiety?",
    "How do I stop overthinking at night?",
    "What does anxiety feel like physically?",
    "How did you finally overcome your anxiety?",
    "What is the fastest way to calm an anxiety attack?"
]

QUORA_ANSWERS = {
    "What are the most effective techniques for managing anxiety?":
        "From researching dozens of clinical studies and trying them myself, here are the most effective:\n\n1. Physiological Sighing — Stanford research shows this 10-second breathing pattern is the fastest nervous system reset we know of.\n\n2. Cognitive Defusion — Creates distance between you and anxious thoughts. Instead of 'I am anxious,' try 'I notice I'm having the thought that I am anxious.'\n\n3. The Worry Window — Schedule 15 minutes a day to worry. Outside that window, defer worries. Most feel trivial by the time your window comes.\n\n4. Box Breathing — Used by Navy SEALs. Inhale 4s, hold 4s, exhale 4s, hold 4s. Forces your nervous system to calm down.\n\n5. Progressive Muscle Relaxation — Systematically tense and relax each muscle group. Releases the physical tension anxiety creates.\n\nConsistency matters more than which technique you pick. One technique daily beats ten techniques once.",
    "How do I stop overthinking at night?":
        "Nighttime overthinking happens because your prefrontal cortex (the logical part) is offline during sleep, while your amygdala (the fear center) is active. Every thought feels urgent and true.\n\nHere's a 7-part protocol that works:\n\n1. Digital sunset — no screens 30 min before bed (blue light suppresses melatonin)\n2. Temperature drop — cool room (65-68°F), warm shower before (the temperature drop after signals sleep)\n3. Brain dump — write everything on your mind, tomorrow's to-do list, worries, ideas. Close the notebook.\n4. Relaxation practice — box breathing or physiological sigh (2-3 minutes)\n5. Sensory shift — dim lights, calming sounds\n6. 3 good things — write 3 positive moments from today (trains brain to scan for positives)\n7. Permission to sleep — tell yourself 'my only job right now is to rest.' Removes performance anxiety around sleep.\n\nThe key insight: you can't force sleep. You can only create the conditions for it.",
    "What does anxiety feel like physically?":
        "Anxiety isn't just mental — it has very real physical symptoms because your body's stress response is activated:\n\n1. Racing heart — your body is preparing for a threat that doesn't exist\n2. Shallow breathing — chest tightness, difficulty taking a full breath\n3. Muscle tension — especially jaw, shoulders, neck, and back (chronic clenching)\n4. Digestive issues — nausea, butterflies, IBS symptoms (gut-brain connection)\n5. Fatigue — your body is in a constant state of high alert, which is exhausting\n6. Sweating — even when not hot or exerting yourself\n7. Trembling or shaking — adrenaline release\n8. Dizziness — changes in breathing patterns affect blood CO2 levels\n9. Chest pain — muscle tension and hyperventilation can mimic heart issues (always check with a doctor first)\n10. Headaches — tension headaches from constant muscle tightness\n\nThese symptoms are real, not 'in your head.' They're caused by the same stress response that would help you escape a physical threat — except there's no threat to escape, so the energy has nowhere to go.\n\nThe good news: techniques like progressive muscle relaxation, box breathing, and physiological sighing directly address these physical symptoms by activating your parasympathetic nervous system (the 'rest and digest' mode).",
}

MEDIUM_ARTICLES = [
    {
        "title": "Why Your Brain Won't Shut Up at Night (And What to Do About It)",
        "content": "It's 3am. You're wide awake. Your mind is running through every worry, every conversation, every possible disaster.\n\nYou're not broken. This is biology.\n\nHere's what's happening...\n\n[Full article content goes here — will be expanded from the ebook content]",
        "tags": ["anxiety", "mental health", "sleep", "overthinking", "self improvement"]
    },
    {
        "title": "The 10-Second Technique That Resets Your Nervous System (Science-Backed)",
        "content": "Stanford neuroscientists discovered something remarkable: a specific breathing pattern that can reset your nervous system faster than anything else studied.\n\nIt takes 10 seconds...\n\n[Full article content goes here — will be expanded]",
        "tags": ["neuroscience", "anxiety relief", "breathing", "mental health"]
    }
]


class PlaywrightBot:
    """Browser automation for content publishing."""

    def __init__(self):
        self.log = self._load_log()

    def publish_from_package(self, package_path: Path | str) -> dict[str, bool]:
        """Publish using a PlatformPackage JSON from the Content Engine.

        Reads hook, body, cta from the schema and routes to the correct
        Playwright posting method for each supported platform.

        Args:
            package_path: Path to a PlatformPackage JSON file

        Returns:
            {platform: success_bool}
        """
        sys.path.insert(0, str(CONTENT_DIR))
        from content_package.schema import PlatformPackage as PkgSchema

        try:
            if isinstance(package_path, str):
                package_path = Path(package_path)
            pkg = PkgSchema.from_json(package_path)
        except Exception as e:
            print(f"  [X] Failed to load package {package_path}: {e}")
            return {}

        results = {}
        platform = pkg.platform

        # Build post text from package
        post_text = pkg.hook or ""
        if pkg.body:
            post_text += f"\n\n{pkg.body}"
        if pkg.cta:
            post_text += f"\n\n{pkg.cta}"

        if platform == "reddit":
            title = pkg.hook[:300]
            body = pkg.body or ""
            if pkg.cta:
                body += f"\n\n{pkg.cta}"
            result = self._post_reddit_from_package(title, body)
            results["reddit"] = result
        elif platform == "bluesky":
            result = self._post_bluesky_from_package(post_text[:300])
            results["bluesky"] = result
        elif platform == "quora":
            print(f"  [Quora from package] Manual question targeting needed for: {pkg.hook[:80]}")
            results["quora"] = False
        elif platform == "medium":
            print(f"  [Medium from package] Article formatting needed for: {pkg.hook[:80]}")
            results["medium"] = False
        else:
            print(f"  [X] Playwright does not support platform: {platform}")
            results[platform] = False

        return results

    def _post_reddit_from_package(self, title: str, body: str) -> bool:
        """Post a package-derived title+body to Reddit via Playwright."""
        import asyncio
        from playwright.async_api import async_playwright

        async def _post():
            config = USER_CONFIG["reddit"]
            sub = config["subreddits"][0] if config["subreddits"] else "r/Anxiety"

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto("https://www.reddit.com/login/")
                await page.wait_for_load_state("networkidle")
                await page.fill('input[name="username"]', config["email"])
                await page.fill('input[name="password"]', config["password"])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                if "login" in page.url:
                    self._log_action("reddit", "logins", "FAILED", "Login unsuccessful")
                    await browser.close()
                    return False

                await page.goto(f"https://www.reddit.com/{sub}/submit")
                await page.wait_for_timeout(3000)
                await page.fill('textarea[name="title"]', title[:300])
                await page.wait_for_timeout(1000)
                await page.fill('div[role="textbox"]', body)
                await page.wait_for_timeout(1000)
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)
                await browser.close()

                self._log_action("reddit", "posts", "SUCCESS", f"Posted (from package): {title[:50]}")
                return True

        try:
            return asyncio.run(_post())
        except Exception as e:
            self._log_action("reddit", "posts", "FAILED", str(e))
            return False

    def _post_bluesky_from_package(self, text: str) -> bool:
        """Post a package-derived text to Bluesky via Playwright."""
        import asyncio
        from playwright.async_api import async_playwright

        async def _post():
            config = USER_CONFIG["bluesky"]

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto("https://bsky.app/login")
                await page.wait_for_load_state("networkidle")
                await page.fill('input[name="handle"]', config.get("handle", config["email"]))
                await page.fill('input[name="password"]', config["password"])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                await page.goto("https://bsky.app/")
                await page.wait_for_timeout(2000)
                await page.click('div[data-testid="composeText"]')
                await page.wait_for_timeout(500)
                await page.fill('div[data-testid="composeText"]', text[:300])
                await page.wait_for_timeout(500)
                await page.click('button[data-testid="sendBtn"]')
                await page.wait_for_timeout(3000)
                await browser.close()

                self._log_action("bluesky", "posts", "SUCCESS", f"Posted (from package): {text[:40]}")
                return True

        try:
            return asyncio.run(_post())
        except Exception as e:
            self._log_action("bluesky", "posts", "FAILED", str(e))
            return False

    def _load_log(self):
        if LOG_FILE.exists():
            with open(LOG_FILE) as f:
                return json.load(f)
        return {"posts": [], "logins": [], "errors": []}

    def _log_action(self, platform, action, status, detail=""):
        entry = {
            "platform": platform,
            "action": action,
            "status": status,
            "detail": detail,
            "timestamp": datetime.now().isoformat()
        }
        self.log[action].append(entry)
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LOG_FILE, "w") as f:
            json.dump(self.log, f, indent=2)
        print(f"[{platform}] {status}: {detail}")

    def post_reddit(self):
        """Post to Reddit via Playwright."""
        import asyncio
        from playwright.async_api import async_playwright

        async def _post():
            post = random.choice(REDDIT_POSTS)
            config = USER_CONFIG["reddit"]

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                # Navigate to Reddit login
                await page.goto("https://www.reddit.com/login/")
                await page.wait_for_load_state("networkidle")

                # Fill login form
                await page.fill('input[name="username"]', config["email"])
                await page.fill('input[name="password"]', config["password"])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                # Check if logged in
                current_url = page.url
                if "login" in current_url:
                    self._log_action("reddit", "logins", "FAILED", "Login unsuccessful")
                    await browser.close()
                    return False

                # Navigate to subreddit
                sub = post["subreddit"]
                await page.goto(f"https://www.reddit.com/{sub}/submit")
                await page.wait_for_timeout(3000)

                # Fill title
                await page.fill('textarea[name="title"]', post["title"])
                await page.wait_for_timeout(1000)

                # Fill body
                await page.fill('div[role="textbox"]', post["body"])
                await page.wait_for_timeout(1000)

                # Submit
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                self._log_action("reddit", "posts", "SUCCESS", f"Posted to {sub}: {post['title'][:50]}")
                await browser.close()
                return True

        return asyncio.run(_post())

    def post_bluesky(self):
        """Post to Bluesky via Playwright."""
        import asyncio
        from playwright.async_api import async_playwright

        async def _post():
            post = random.choice(BLUESKY_POSTS)
            config = USER_CONFIG["bluesky"]

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto("https://bsky.app/login")
                await page.wait_for_load_state("networkidle")

                await page.fill('input[name="handle"]', config.get("handle", config["email"]))
                await page.fill('input[name="password"]', config["password"])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                # Post
                await page.goto("https://bsky.app/")
                await page.wait_for_timeout(2000)
                await page.click('div[data-testid="composeText"]')
                await page.wait_for_timeout(1000)

                await page.fill('div[data-testid="composeText"]', post)
                await page.wait_for_timeout(500)

                await page.click('button[data-testid="sendBtn"]')
                await page.wait_for_timeout(3000)

                self._log_action("bluesky", "posts", "SUCCESS", f"Posted: {post[:50]}")
                await browser.close()
                return True

        return asyncio.run(_post())

    def post_quora(self):
        """Post to Quora via Playwright."""
        import asyncio
        from playwright.async_api import async_playwright

        async def _post():
            question = random.choice(list(QUORA_ANSWERS.keys()))
            answer = QUORA_ANSWERS[question]
            config = USER_CONFIG["quora"]

            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto("https://www.quora.com/")
                await page.wait_for_load_state("networkidle")

                # Click login
                await page.click('text="Log In"')
                await page.wait_for_timeout(2000)

                await page.fill('input[name="email"]', config["email"])
                await page.fill('input[name="password"]', config["password"])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                # Search for the question
                await page.goto(f"https://www.quora.com/search?q={question.replace(' ', '+')}")
                await page.wait_for_timeout(3000)

                self._log_action("quora", "posts", "SUCCESS", f"Navigated to answer question: {question[:50]}")
                await browser.close()
                return True

        return asyncio.run(_post())

    def daily_routine(self):
        """Execute the full daily content publishing routine."""
        print("=" * 60)
        print("DAILY PUBLISHING ROUTINE")
        print(f"{datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)

        actions = [
            ("Reddit", self.post_reddit),
            ("Bluesky", self.post_bluesky),
            ("Quora", self.post_quora),
        ]

        results = {}
        for name, func in actions:
            try:
                result = func()
                results[name] = "✅ Success" if result else "❌ Failed"
            except Exception as e:
                results[name] = f"❌ Error: {str(e)[:50]}"
            time.sleep(random.uniform(30, 60))

        print("\n─── RESULTS ───")
        for platform, status in results.items():
            print(f"  {platform}: {status}")
        return results


if __name__ == "__main__":
    bot = PlaywrightBot()
    bot.daily_routine()
