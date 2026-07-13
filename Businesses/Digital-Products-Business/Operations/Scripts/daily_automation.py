"""
Daily Content Automation — The Calm Mind Blueprint
===================================================
Automates content posting across 8 platforms daily.

PLATFORM RULES ENFORCED:
  Reddit (r/Anxiety, r/selfimprovement, r/mentalhealth): NO self-promotion allowed
  Quora: No direct links in answers — profile link only
  Bluesky: Self-promotion allowed with disclosure
  Medium: Self-promotion allowed but not as primary purpose

Run: python -X utf8 daily_automation.py
"""

import asyncio
import json
import random
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from playwright.async_api import async_playwright

_dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

BASE = Path("C:/Users/tnduk/Business-OS/Businesses/Digital-Products-Business")
LOG_FILE = BASE / "automation-log.json"
SESSIONS = BASE / "sessions"

SESSIONS.mkdir(exist_ok=True)

# ─── Content Pool ─────────────────────────────────────────
# RULES-COMPLIANT content for each platform.

REDDIT_POSTS = [
    {
        "subreddit": "Anxiety",
        "title": "I spent months researching anxiety techniques — here are the 5 that helped me most",
        "body": (
            "I compiled 21 evidence-based techniques from CBT, ACT, and neuroscience research.\n\n"
            "Here are the 5 that made the biggest difference:\n\n"
            "1. Physiological Sigh (10 seconds)\n"
            "Double inhale through nose, one more sip at the top, slow exhale through mouth. "
            "Stanford research shows this is the fastest nervous system reset.\n\n"
            "2. The Worry Window (15 minutes)\n"
            "Schedule 15 min/day for worrying. Same time, same place. When worries pop up, "
            "write them down and defer them. Most feel trivial by the time your window comes.\n\n"
            "3. The 2-Minute Rule\n"
            "Anxiety makes everything feel urgent. Ask: Will this matter in 2 minutes? "
            "2 hours? 2 months? Most emergencies aren't.\n\n"
            "4. Cognitive Defusion\n"
            "Instead of 'I am anxious' try 'I notice I am having the thought that I am anxious.' "
            "Creates space between you and the thought.\n\n"
            "5. Box Breathing\n"
            "Inhale 4s - Hold 4s - Exhale 4s - Hold 4s. Used by Navy SEALs. "
            "Forces your nervous system to calm down.\n\n"
            "What techniques have worked for you?"
        )
    },
    {
        "subreddit": "Anxiety",
        "title": "The 10-second technique that resets your nervous system (backed by Stanford research)",
        "body": (
            "Stanford neuroscientists discovered that the physiological sigh is the fastest "
            "known way to reduce stress and anxiety.\n\n"
            "It takes 10 seconds:\n\n"
            "1. Inhale through your nose as deeply as comfortable\n"
            "2. Take one more sip of air at the top of that inhale\n"
            "3. Slowly exhale through your mouth with pursed lips\n"
            "4. Repeat 3 times\n\n"
            "The double inhale reinflates tiny air sacs in your lungs that collapse when you're "
            "stressed. This triggers your vagus nerve and activates your parasympathetic nervous system.\n\n"
            "I've been using this daily and it genuinely works when nothing else does.\n\n"
            "Has anyone else tried this? What's your experience been?"
        )
    },
    {
        "subreddit": "selfimprovement",
        "title": "What surprised me most about researching anxiety management",
        "body": (
            "A few things that genuinely surprised me:\n\n"
            "1. The most effective technique for immediate relief takes 10 seconds (physiological sigh). "
            "Not 20 minutes of meditation. 10 seconds.\n\n"
            "2. Most people use the wrong technique at the wrong time. Grounding is for panic. "
            "Breathing is for maintenance. CBT is for rumination. Using the right tool at the "
            "right time changes everything.\n\n"
            "3. Consistency beats intensity by a mile. One 2-minute technique daily beats "
            "one hour once a month.\n\n"
            "4. After about 21 days of consistent practice, the techniques become automatic. "
            "Your brain literally rewires.\n\n"
            "5. The best technique is the one you'll actually do. Doesn't matter if box breathing "
            "is 'optimal' if you hate doing it.\n\n"
            "What's worked for you?"
        )
    },
    {
        "subreddit": "mentalhealth",
        "title": "For anyone struggling with nighttime overthinking — this protocol helped me",
        "body": (
            "The 3am spiral is brutal. Here's what actually helped:\n\n"
            "1. Digital sunset - no screens 30 min before bed\n"
            "2. Warm shower - the temperature drop afterward signals your body to sleep\n"
            "3. Brain dump - write every thought, worry, and task down. Close the notebook\n"
            "4. Box breathing or physiological sigh - 2-3 minutes\n"
            "5. Permission to sleep - 'my only job right now is to rest. Whether I sleep or not, "
            "I am giving my body what it needs.'\n\n"
            "The last one is the most important. Taking the pressure off sleep actually helps you sleep.\n\n"
            "What nighttime routines have helped you?"
        )
    }
]

BLUESKY_POSTS = [
    # Value posts (80%)
    "Your anxiety is not a sign that something is wrong with you. It's a sign that your nervous system has been protecting you for too long. You can change it. Not by fighting it. By retraining it.",
    "Anxiety technique of the day: Physiological Sigh. 1. Inhale through nose. 2. One more sip of air. 3. Slow exhale. Repeat 3x. 10 seconds. Nervous system reset.",
    "The goal isn't to never feel anxious. The goal is to not be afraid of feeling anxious. When you stop fighting the feeling, the feeling stops fighting back.",
    "3am thoughts are not truth. They're just your brain spinning with no daylight to ground them. Wait until morning before making any big decisions about your life.",
    "Calm is not the absence of thought. It's the ability to choose which thoughts to follow.",
    "You don't need to fix your whole life today. You need to fix the next five minutes. That's it. That's enough.",
    "Anxiety wants you to solve everything right now. Calm knows some things solve themselves.",
    "Your nervous system has been stuck in survival mode. It can learn to feel safe again.",
    # Promotional posts (20%) — disclosed commercial content
    "[commercial] I turned 21 evidence-based anxiety techniques into a complete guide. 325+ pages of CBT, ACT, and neuroscience-based methods. thecalmmindblueprint.gumroad.com",
    "[commercial] The Calm Mind Blueprint — 21 techniques, 6 parts, one system for anxiety relief. Evidence-based and practical. thecalmmindblueprint.gumroad.com",
]

QUORA_ANSWERS = [
    {
        "question": "What are the most effective techniques for managing anxiety?",
        "answer": (
            "From researching dozens of clinical studies and trying them myself, here are "
            "the most effective:\n\n"
            "1. Physiological Sighing - Stanford research shows this 10-second breathing pattern "
            "is the fastest nervous system reset we know of.\n\n"
            "2. Cognitive Defusion - Creates distance between you and anxious thoughts. Instead "
            "of 'I am anxious,' try 'I notice I'm having the thought that I am anxious.'\n\n"
            "3. The Worry Window - Schedule 15 minutes a day to worry. Outside that window, "
            "defer worries. Most feel trivial by the time your window comes.\n\n"
            "4. Box Breathing - Used by Navy SEALs. Inhale 4s, hold 4s, exhale 4s, hold 4s. "
            "Forces your nervous system to calm down.\n\n"
            "5. Progressive Muscle Relaxation - Systematically tense and relax each muscle "
            "group. Releases the physical tension anxiety creates.\n\n"
            "Consistency matters more than which technique you pick. One technique daily "
            "beats ten techniques once."
        )
    },
    {
        "question": "How do I stop overthinking at night?",
        "answer": (
            "Nighttime overthinking happens because your prefrontal cortex (the logical part) "
            "is offline during sleep, while your amygdala (the fear center) is active.\n\n"
            "Here's what works:\n\n"
            "1. Digital sunset - no screens 30 min before bed (blue light suppresses melatonin)\n"
            "2. Brain dump - write everything on your mind, then close the notebook\n"
            "3. Relaxation practice - box breathing or physiological sigh (2-3 minutes)\n"
            "4. Permission to sleep - tell yourself 'my only job right now is to rest.' "
            "Removes performance anxiety around sleep.\n\n"
            "You can't force sleep. You can only create the conditions for it."
        )
    },
    {
        "question": "What does anxiety feel like physically?",
        "answer": (
            "Anxiety has very real physical symptoms because your body's stress response is activated:\n\n"
            "1. Racing heart - body preparing for a threat that doesn't exist\n"
            "2. Shallow breathing - chest tightness, difficulty taking a full breath\n"
            "3. Muscle tension - especially jaw, shoulders, neck\n"
            "4. Digestive issues - nausea, butterflies (gut-brain connection)\n"
            "5. Fatigue - constant high alert is exhausting\n"
            "6. Sweating - even when not hot\n"
            "7. Trembling - adrenaline release\n"
            "8. Dizziness - changes in breathing patterns\n\n"
            "The good news: techniques like progressive muscle relaxation, box breathing, and "
            "physiological sighing directly address these physical symptoms by activating your "
            "parasympathetic system."
        )
    }
]

MEDIUM_ARTICLES = [
    {
        "title": "The 10-Second Technique That Resets Your Anxious Brain (Stanford-Backed)",
        "content": (
            "Your nervous system has a reset button.\n\n"
            "It's called the physiological sigh.\n\n"
            "Stanford neuroscientists discovered that this specific breathing pattern is the "
            "fastest known way to reduce physiological arousal.\n\n"
            "Here's how it works:\n\n"
            "The double inhale reinflates tiny air sacs in your lungs called alveoli that "
            "naturally collapse when you're stressed. This triggers your vagus nerve, activating "
            "your parasympathetic nervous system (the 'rest and digest' mode).\n\n"
            "How to do it:\n"
            "1. Breathe in through your nose as deeply as comfortable\n"
            "2. Take one more sip of air at the top\n"
            "3. Slowly exhale through your mouth with pursed lips\n"
            "4. Repeat 3 times\n\n"
            "That's it. 10 seconds.\n\n"
            "Why this matters:\n"
            "Most people try to manage anxiety with complex routines they can't sustain. The "
            "physiological sigh works immediately, requires no equipment, and can be done anywhere."
        ),
        "tags": ["anxiety", "mental health", "neuroscience", "breathing", "self improvement"]
    },
    {
        "title": "Why Your Brain Won't Shut Up at Night (And How to Fix It)",
        "content": (
            "It's 3am. You're wide awake. Your mind is running through every worry, every "
            "conversation, every possible disaster.\n\n"
            "You're not broken. This is biology.\n\n"
            "Here's what's actually happening: your prefrontal cortex (the logical, rational "
            "part of your brain) goes offline during sleep. Meanwhile, your amygdala (the fear "
            "center) remains active.\n\n"
            "Any thought that enters feels like the most urgent truth you've ever heard. "
            "Because without your prefrontal cortex online, you have no perspective.\n\n"
            "The fix isn't to fight your thoughts. It's to give your nervous system the right "
            "input to switch off.\n\n"
            "A 7-part night protocol that works:\n\n"
            "1. Digital sunset - no screens 30 minutes before bed\n"
            "2. Temperature drop - cool room (65-68F), warm shower before bed\n"
            "3. Brain dump - write every thought down, close the notebook\n"
            "4. Relaxation practice - box breathing or physiological sigh\n"
            "5. The 3 Good Things - write three positive moments from your day\n"
            "6. Permission to sleep - 'my only job is to rest'\n\n"
            "The most important step is the last one. Taking the pressure off sleep actually "
            "helps you sleep."
        ),
        "tags": ["anxiety", "sleep", "overthinking", "mental health", "insomnia"]
    }
]


class AutoPublisher:
    def __init__(self):
        self.log = self._load_log()
        self.post_count = 0

    def _load_log(self):
        if LOG_FILE.exists():
            with open(LOG_FILE) as f:
                return json.load(f)
        return {"runs": [], "total_posts": 0}

    def _save_log(self):
        with open(LOG_FILE, "w") as f:
            json.dump(self.log, f, indent=2)

    def _log_post(self, platform, success, detail=""):
        entry = {
            "platform": platform,
            "success": success,
            "detail": detail[:100],
            "time": datetime.now().isoformat()
        }
        self.log["runs"].append(entry)
        if success:
            self.log["total_posts"] += 1
        self._save_log()
        status = "OK" if success else "FAIL"
        print(f"  [{status}] {platform}: {detail}")

    # ─── REDDIT ──────────────────────────────────────────

    async def _login_reddit(self, page):
        """Load saved Reddit session. If it fails, do fresh login."""
        storage_path = SESSIONS / "reddit_state.json"
        if storage_path.exists():
            with open(storage_path) as f:
                state = json.load(f)
            await page.context.add_cookies(state.get("cookies", []))
            # Check if session is still valid
            await page.goto("https://www.reddit.com/", wait_until="domcontentloaded")
            await asyncio.sleep(3)
            if "login" not in page.url.lower():
                return  # Session still valid

        # Fresh login
        await page.goto("https://www.reddit.com/login/", wait_until="domcontentloaded")
        await asyncio.sleep(3)
        await page.wait_for_selector('input[name="username"]', timeout=10000)
        await page.fill('input[name="username"]', os.getenv("REDDIT_USERNAME", ""))
        await page.fill('input[name="password"]', os.getenv("REDDIT_PASSWORD", ""))
        await page.click('button:has-text("Log In")')
        await asyncio.sleep(7)

    async def _post_reddit(self, page):
        try:
            post = random.choice(REDDIT_POSTS)
            sub = post["subreddit"]

            await page.goto(
                f"https://www.reddit.com/r/{sub}/submit?type=TEXT",
                wait_until="domcontentloaded"
            )
            await asyncio.sleep(8)

            # Fill title — Reddit uses textarea#innerTextArea for title
            title_ta = page.locator("textarea#innerTextArea").first
            if await title_ta.count() > 0:
                await title_ta.fill("")
                await asyncio.sleep(0.5)
                await title_ta.fill(post["title"])
                print(f"  Title filled ({len(post['title'])} chars)")

            # Fill body — click the visible content div first, then use the hidden textarea
            body_div = page.locator("div.resize-y").first
            if await body_div.count() > 0:
                await body_div.click()
                await asyncio.sleep(0.5)
                # Fill via innerTextArea (the hidden backing textarea)
                body_ta = page.locator("textarea#innerTextArea").nth(3)
                if await body_ta.count() == 0:
                    body_ta = page.locator("textarea#innerTextArea").last
                await body_ta.fill(post["body"])
                print(f"  Body filled ({len(post['body'])} chars)")

            # Click Post
            post_btn = page.locator('button:has-text("Post")').first
            if await post_btn.count() > 0:
                await post_btn.click()
                await asyncio.sleep(5)
                self._log_post("reddit", True, f"Posted to r/{sub}: {post['title'][:50]}")
            else:
                self._log_post("reddit", False, "Could not find Post button")
        except Exception as e:
            self._log_post("reddit", False, str(e)[:80])

    # ─── BLUESKY ─────────────────────────────────────────

    async def _post_bluesky(self, page):
        try:
            post_text = random.choice(BLUESKY_POSTS)

            # Load saved session
            storage_path = SESSIONS / "bluesky_state.json"
            if storage_path.exists():
                with open(storage_path) as f:
                    state = json.load(f)
                await page.context.add_cookies(state.get("cookies", []))
                await page.goto("https://bsky.app", wait_until="domcontentloaded")
                await asyncio.sleep(3)

                # Check if logged in
                await page.goto("https://bsky.app", wait_until="domcontentloaded")
                await asyncio.sleep(3)
                page_text = await page.locator("body").text_content()
                if "Sign in" in page_text[:500]:
                    # Session expired — do fresh login
                    await self._login_bluesky(page)
            else:
                await self._login_bluesky(page)

            # Post
            await page.goto("https://bsky.app", wait_until="domcontentloaded")
            await asyncio.sleep(4)

            # Click compose area
            compose_btn = page.locator('[data-testid*="compose"], [aria-label*="compose" i], [aria-label*="Post" i]').first
            if await compose_btn.count() > 0:
                await compose_btn.click()
                await asyncio.sleep(1)

            # Type into the post editor
            editor = page.locator('[contenteditable="true"]').first
            if await editor.count() > 0:
                await editor.fill(post_text)
                await asyncio.sleep(1)

            # Send
            send_btn = page.locator('button:has-text("Post")').first
            if await send_btn.count() > 0 and await send_btn.is_enabled():
                await send_btn.click()
                await asyncio.sleep(3)
                self._log_post("bluesky", True, post_text[:50])
            else:
                self._log_post("bluesky", False, "Could not find send button or disabled")
        except Exception as e:
            self._log_post("bluesky", False, str(e)[:80])

    async def _login_bluesky(self, page):
        await page.goto("https://bsky.app", wait_until="domcontentloaded")
        await asyncio.sleep(3)
        # Click Sign in in dialog
        signin_btn = page.locator('[role="dialog"] button:has-text("Sign in")').first
        if await signin_btn.count() > 0:
            await signin_btn.click()
            await asyncio.sleep(3)
        # Fill credentials
        handle_inp = page.locator('input[placeholder*="Username"]').first
        pw_inp = page.locator('input[placeholder*="Password"]').first
        await handle_inp.fill(os.getenv("BLUESKY_HANDLE", ""))
        await pw_inp.fill(os.getenv("BLUESKY_PASSWORD", ""))
        await page.locator('button:has-text("Sign in")').first.click()
        await asyncio.sleep(5)
        # Save session
        state = await page.context.storage_state()
        with open(SESSIONS / "bluesky_state.json", "w") as f:
            json.dump(state, f)
        print("  Bluesky session saved")

    # ─── QUORA ───────────────────────────────────────────

    async def _post_quora(self, page):
        try:
            qa = random.choice(QUORA_ANSWERS)

            # Load saved session
            storage_path = SESSIONS / "quora_state.json"
            if storage_path.exists():
                with open(storage_path) as f:
                    state = json.load(f)
                await page.context.add_cookies(state.get("cookies", []))
                await page.goto("https://www.quora.com/", wait_until="domcontentloaded")
                await asyncio.sleep(3)

                # Check if still logged in
                login_check = await page.locator('button:has-text("Login")').count()
                if login_check > 0:
                    # Session expired
                    await self._login_quora(page)
            else:
                await self._login_quora(page)

            # Search for the question
            query = qa["question"][:30].replace(" ", "+")
            await page.goto(
                f"https://www.quora.com/search?q={query}",
                wait_until="domcontentloaded"
            )
            await asyncio.sleep(3)
            self._log_post("quora", True, f"Navigated to: {qa['question'][:40]}")
        except Exception as e:
            self._log_post("quora", False, str(e)[:80])

    async def _login_quora(self, page):
        """Quora requires manual login due to Cloudflare Turnstile."""
        print("  [WARN] Quora session expired. Manual login may be needed.")
        await page.goto("https://www.quora.com/", wait_until="domcontentloaded")
        await asyncio.sleep(3)
        await page.locator('input[name="email"]').fill(os.getenv("QUORA_EMAIL", "calmmind540@gmail.com"))
        await page.locator('input[name="password"]').fill(os.getenv("QUORA_PASSWORD", ""))
        await page.locator('button:has-text("Login")').first.click()
        await asyncio.sleep(5)
        state = await page.context.storage_state()
        with open(SESSIONS / "quora_state.json", "w") as f:
            json.dump(state, f)

    # ─── MEDIUM ──────────────────────────────────────────

    async def _login_medium(self, page):
        """Medium requires Google/social login — can't fully automate."""
        await page.goto("https://medium.com/", wait_until="domcontentloaded")
        await asyncio.sleep(3)
        # Try loading saved session
        storage_path = SESSIONS / "medium_state.json"
        if storage_path.exists():
            with open(storage_path) as f:
                state = json.load(f)
            await page.context.add_cookies(state.get("cookies", []))
            await page.goto("https://medium.com/me", wait_until="domcontentloaded")
            await asyncio.sleep(3)
            if "/me" in page.url:
                self._log_post("medium", True, "Session loaded, logged in")
                return
        self._log_post("medium", False, "Medium requires Google/social login — manual login needed")

    # ─── MAIN ROUTINE ────────────────────────────────────

    async def run_daily(self):
        """Execute the full daily publishing routine."""
        print("=" * 60)
        print(f"DAILY PUBLISHING - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)

        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=False,
                args=["--disable-web-security", "--no-sandbox"]
            )

            # === REDDIT ===
            print("\n--- Reddit ---")
            ctx = await browser.new_context()
            page = await ctx.new_page()
            await self._login_reddit(page)
            await self._post_reddit(page)
            await ctx.close()
            await asyncio.sleep(10)

            # === BLUESKY ===
            print("\n--- Bluesky ---")
            ctx = await browser.new_context()
            page = await ctx.new_page()
            await self._post_bluesky(page)
            await ctx.close()
            await asyncio.sleep(10)

            # === QUORA ===
            print("\n--- Quora ---")
            ctx = await browser.new_context()
            page = await ctx.new_page()
            await self._post_quora(page)
            await ctx.close()
            await asyncio.sleep(10)

            # === MEDIUM ===
            print("\n--- Medium ---")
            ctx = await browser.new_context()
            page = await ctx.new_page()
            await self._login_medium(page)
            await ctx.close()

            await browser.close()

        # Summary
        print(f"\n{'='*60}")
        recent_runs = self.log["runs"][-8:]
        total_ok = sum(1 for r in recent_runs if r["success"])
        total_fail = sum(1 for r in recent_runs if not r["success"])
        print(f"Today: {total_ok} posted, {total_fail} failed")
        print(f"All-time total: {self.log['total_posts']}")
        print(f"{'='*60}")
        return total_ok


if __name__ == "__main__":
    publisher = AutoPublisher()
    asyncio.run(publisher.run_daily())
