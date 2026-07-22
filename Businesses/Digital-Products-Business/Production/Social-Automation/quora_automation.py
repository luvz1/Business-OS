"""Quora Automation — Playwright + LLM Answering (Phase 5d).

Automates Quora answering via Playwright with LLM-driven content:
  1. Login, verify account
  2. Follow relevant topics and authoritative writers
  3. Discover questions, score opportunities
  4. Answer naturally with LLM-generated responses
  5. Recommend products only when appropriate
  6. Publish → feed to Continuous Learning

Usage:
    python quora_automation.py --topic "nervous system regulation"
    python quora_automation.py --find-questions --topic anxiety
    python quora_automation.py --dry-run --topic "stress relief"
"""

from __future__ import annotations

import json
import logging
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Import Content Factory config for LLM bridge ──────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent / "Content-Factory"
if str(FACTORY_DIR) not in sys.path:
    sys.path.insert(0, str(FACTORY_DIR))

try:
    from config import call_llm, call_llm_json, safe
    _has_config = True
except ImportError:
    _has_config = False
    def call_llm(prompt, **kwargs): return ""
    def call_llm_json(prompt, **kwargs): return {}
    def safe(v, default=""): return v or default

# ── Import Social Post Intelligence ──────────────────────────────────────
SOCIAL_DIR = Path(__file__).resolve().parent
if str(SOCIAL_DIR) not in sys.path:
    sys.path.insert(0, str(SOCIAL_DIR))

try:
    from social_post_intelligence import SocialPostIntelligence
    _has_spi = True
except ImportError:
    _has_spi = False

logger = logging.getLogger("quora_automation")

# ── Data Directory ───────────────────────────────────────────────────────
DATA_DIR = FACTORY_DIR / "pending-publishes" / "quora"
PENDING_DIR = DATA_DIR / "pending"
PUBLISHED_DIR = DATA_DIR / "published"
OUTPUT_DIR = FACTORY_DIR / "output"

# ── Topic Registry ──────────────────────────────────────────────────────
QUORA_TOPICS = {
    "anxiety": {
        "quora_topic_slugs": ["Anxiety", "Anxiety-Disorders", "Mental-Health",
                               "Anxiety-Management", "Panic-Attacks"],
        "answer_tone": "educational",
        "promotion_threshold": "medium",  # When to recommend products
        "product_suitability": ["toolkit", "ebook"],
    },
    "nervous_system": {
        "quora_topic_slugs": ["Neuroscience", "Nervous-System", "Brain-Function",
                               "Mental-Health", "Neurology"],
        "answer_tone": "authority",
        "promotion_threshold": "low",
        "product_suitability": ["course", "ebook"],
    },
    "stress": {
        "quora_topic_slugs": ["Stress-Management", "Workplace-Stress",
                               "Mental-Health", "Coping-Strategies"],
        "answer_tone": "educational",
        "promotion_threshold": "medium",
        "product_suitability": ["toolkit", "lead_magnet"],
    },
    "meditation": {
        "quora_topic_slugs": ["Meditation", "Mindfulness", "Breathing-Exercises",
                               "Spiritual-Growth", "Mental-Health"],
        "answer_tone": "conversational",
        "promotion_threshold": "low",
        "product_suitability": ["course", "newsletter"],
    },
    "sleep": {
        "quora_topic_slugs": ["Sleep", "Insomnia", "Sleep-Disorders",
                               "Health", "Neuroscience"],
        "answer_tone": "authority",
        "promotion_threshold": "medium",
        "product_suitability": ["toolkit", "ebook"],
    },
}


class QuoraAutomation:
    """Playwright + LLM Quora automation.

    Handles the full Quora answering workflow:
      login → discover questions → score opportunities →
      generate answer → publish → engage + monitor
    """

    # Engagement question templates (to ask instead of selling)
    ENGAGEMENT_QUESTIONS = [
        "What techniques have you found helpful for managing this?",
        "How long have you been dealing with this?",
        "Have you tried any breathing exercises for this?",
        "What's been the most frustrating part of your experience?",
        "Have you spoken to a professional about this?",
    ]

    def __init__(self, headless: bool = True, dry_run: bool = False):
        self.headless = headless
        self.dry_run = dry_run
        self.playwright = None
        self.browser = None
        self.page = None
        self._logged_in = False
        self._spi = SocialPostIntelligence() if _has_spi else None

        self.results: list[dict] = []
        self.errors: list[dict] = []

        # Credentials
        self._email = os.getenv("QUORA_EMAIL", "")
        self._password = os.getenv("QUORA_PASSWORD", "")

    # ── Browser Setup ──────────────────────────────────────────────────

    async def start_browser(self):
        """Launch Playwright browser."""
        from playwright.async_api import async_playwright
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
        )
        context = await self.browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        self.page = await context.new_page()
        logger.info("Browser started (headless=%s)", self.headless)

    async def close_browser(self):
        """Close Playwright browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser closed")

    # ── Authentication ────────────────────────────────────────────────

    async def login(self) -> bool:
        """Login to Quora via Playwright.

        Returns:
            True if login was successful.
        """
        if not self._email or not self._password:
            logger.error("QUORA_EMAIL and QUORA_PASSWORD env vars required")
            return False

        if self.dry_run:
            logger.info("[DRY RUN] Would login as %s", self._email)
            self._logged_in = True
            return True

        page = self.page

        # Go to login page
        await page.goto("https://www.quora.com/", wait_until="networkidle")
        await page.wait_for_timeout(2000)

        try:
            # Look for login button
            login_btn = await page.query_selector('a:has-text("Log In"), button:has-text("Log In")')
            if login_btn:
                await login_btn.click()
                await page.wait_for_timeout(2000)

            # Fill email
            email_field = await page.query_selector('input[type="email"], input[name="email"]')
            if email_field:
                await email_field.fill(self._email)
                await page.wait_for_timeout(500)

                # Click next/continue
                next_btn = await page.query_selector(
                    'button:has-text("Continue"), button:has-text("Next")'
                )
                if next_btn:
                    await next_btn.click()
                    await page.wait_for_timeout(2000)

            # Fill password
            pass_field = await page.query_selector('input[type="password"]')
            if pass_field:
                await pass_field.fill(self._password)
                await page.wait_for_timeout(500)

                # Submit
                submit_btn = await page.query_selector(
                    'button[type="submit"], button:has-text("Log In")'
                )
                if submit_btn:
                    await submit_btn.click()
                    await page.wait_for_timeout(5000)

            # Verify login
            try:
                await page.wait_for_url("https://www.quora.com/", timeout=15000)
                # Check for user identification
                profile = await page.query_selector('a[href*="/profile/"]')
                if profile:
                    self._logged_in = True
                    logger.info("Logged in to Quora")
                    return True
            except Exception:
                pass

            logger.error("Quora login failed — check credentials or captcha")
            return False

        except Exception as exc:
            logger.error("Quora login error: %s", exc)
            return False

    # ── Topic Following ──────────────────────────────────────────────

    async def follow_topics(self, topics: list[str]) -> list[dict]:
        """Follow relevant topics on Quora.

        Args:
            topics: List of Quora topic slugs (e.g. "Anxiety", "Neuroscience").

        Returns:
            List of follow results.
        """
        results = []

        if self.dry_run:
            for topic in topics:
                logger.info("[DRY RUN] Would follow topic: %s", topic)
                results.append({"topic": topic, "status": "simulated"})
            return results

        if not self._logged_in:
            logger.warning("Cannot follow topics — not logged in")
            return results

        page = self.page

        for slot in topics:
            try:
                url = f"https://www.quora.com/topic/{slot}"
                await page.goto(url, wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(2000)

                # Click follow button
                follow_btn = await page.query_selector(
                    'button:has-text("Follow")'
                )
                if follow_btn:
                    await follow_btn.click()
                    await page.wait_for_timeout(1000)
                    logger.info("Followed topic: %s", slot)
                    results.append({"topic": slot, "status": "followed"})
                else:
                    logger.info("Already following topic: %s", slot)
                    results.append({"topic": slot, "status": "already_following"})

                # Random delay between follows
                await page.wait_for_timeout(random.randint(2000, 4000))

            except Exception as exc:
                logger.warning("Failed to follow topic %s: %s", slot, exc)
                results.append({"topic": slot, "status": "failed", "error": str(exc)})

        return results

    # ── Question Discovery ────────────────────────────────────────────

    async def discover_questions(self, topic: str, max_questions: int = 10) -> list[dict]:
        """Discover questions on a topic using Quora search.

        Args:
            topic: Search topic/keyword.
            max_questions: Maximum questions to return.

        Returns:
            List of question dicts with url, title, answer_count, score.
        """
        questions = []

        if self.dry_run:
            # Return simulated questions for testing
            simulated = [
                {"title": "What are the best techniques for managing daily anxiety?",
                 "url": "https://www.quora.com/anxiety-techniques", "answer_count": 12},
                {"title": "How does the nervous system affect mental health?",
                 "url": "https://www.quora.com/nervous-system-mental-health", "answer_count": 8},
                {"title": "What breathing exercises actually work for panic attacks?",
                 "url": "https://www.quora.com/panic-breathing", "answer_count": 5},
                {"title": "Is it possible to rewire your brain to reduce anxiety?",
                 "url": "https://www.quora.com/brain-rewiring", "answer_count": 3},
                {"title": "What's the science behind stress and the vagus nerve?",
                 "url": "https://www.quora.com/vagus-nerve-stress", "answer_count": 6},
            ]
            return simulated[:max_questions]

        if not self._logged_in:
            logger.warning("Cannot discover questions — not logged in")
            return questions

        page = self.page

        try:
            # Search Quora for the topic
            search_url = f"https://www.quora.com/search?q={topic.replace(' ', '%20')}"
            await page.goto(search_url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(3000)

            # Extract question cards from search results
            question_cards = await page.query_selector_all(
                'div[class*="question"], div[class*="qtext"], a[href*="/"]'
            )

            seen_urls = set()
            for card in question_cards[:max_questions * 3]:
                try:
                    link = await card.query_selector('a[href*="/"]')
                    if not link:
                        continue

                    href = await link.get_attribute("href")
                    if not href or not href.startswith("/"):
                        continue

                    # Filter to question URLs
                    if "/answer/" in href or "/question/" in href or "/search/" in href:
                        continue

                    # Get text
                    title = await link.text_content()
                    if not title or len(title) < 20:
                        continue

                    full_url = f"https://www.quora.com{href}" if href.startswith("/") else href
                    if full_url not in seen_urls:
                        seen_urls.add(full_url)
                        questions.append({
                            "title": title.strip(),
                            "url": full_url,
                            "answer_count": 0,  # Will be filled by scoring
                        })

                except Exception:
                    continue

            # Score with LLM
            questions = self._score_questions(questions, topic)

            logger.info("Discovered %d questions for topic '%s'",
                         len(questions), topic)

        except Exception as exc:
            logger.error("Question discovery failed: %s", exc)

        return questions[:max_questions]

    def _score_questions(self, questions: list[dict], topic: str) -> list[dict]:
        """Score questions by opportunity using LLM.

        Higher score = better opportunity for our content.
        """
        if not questions:
            return questions

        scored = []
        for q in questions:
            score = self._llm_score_question(q["title"], topic)
            scored.append({**q, "score": score})

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored

    def _llm_score_question(self, question_title: str, topic: str) -> float:
        """Score a single question's opportunity using LLM.

        Returns 0.0-1.0 score.
        """
        if not _has_config:
            # Simple heuristic scoring
            score = 0.5
            title_lower = question_title.lower()

            # Boost keywords
            boost = ["how", "what", "technique", "exercise", "method",
                      "science", "research", "science behind", "actually work"]
            for kw in boost:
                if kw in title_lower:
                    score += 0.1

            # Penalize over-answered questions (won't get visibility)
            if len(question_title) < 15:
                score -= 0.2

            return min(1.0, max(0.1, score))

        prompt = (
            f"Score this Quora question on a scale of 0.0-1.0 for how well it "
            f"aligns with our content about '{topic}':\n\n"
            f"Question: \"{question_title}\"\n\n"
            "Consider:\n"
            "- Does it ask for advice, techniques, or explanations? (higher)\n"
            "- Is it specific enough to answer well? (higher)\n"
            "- Is it about a problem our content solves? (higher)\n"
            "- Is it too vague or too technical? (lower)\n\n"
            "Return ONLY a number between 0.0 and 1.0, nothing else."
        )
        result = call_llm(prompt, task="strategy", temperature=0.3, max_tokens=16)
        try:
            return max(0.0, min(1.0, float(result.strip())))
        except (ValueError, TypeError, AttributeError):
            return 0.5

    # ── Answer Generation ────────────────────────────────────────────

    async def generate_answer(
        self,
        question: dict,
        topic: str,
        promote: bool = False,
    ) -> dict:
        """Generate a Quora answer using LLM.

        Args:
            question: Question dict with title, url.
            topic: Content topic.
            promote: Whether to include a product recommendation.

        Returns:
            Dict with answer_body, includes_product, strategy.
        """
        answer = {
            "question_title": question["title"],
            "question_url": question["url"],
            "answer_body": "",
            "includes_product": promote,
            "product_mention": "",
            "strategy": "value_first",
        }

        # Use SPI for base content if available
        base_body = ""
        if self._spi:
            post = self._spi.assemble_quora_answer(
                topic=topic,
                question=question["title"],
                tone="educational",
            )
            base_body = post.get("body", "")

        if _has_config:
            prompt = (
                f"Write a Quora answer to:\n\"{question['title']}\"\n\n"
                f"Focus on '{topic}'.\n"
                f"Product promotion allowed: {promote}\n\n"
                "Rules:\n"
                "1. Be genuine and helpful first - no sales pitch\n"
                "2. Use personal expertise framing ('Based on my research...')\n"
                "3. Include specific, actionable techniques\n"
                "4. Reference scientific evidence where relevant\n"
                "5. 3-6 paragraphs, 200-500 words\n"
                "6. If promotion allowed, add a natural resource mention at the end\n"
                "7. End with an engagement question to encourage comments\n\n"
                "Return as JSON: {{'body': str, 'promotion_line': str or null, "
                "'includes_promotion': bool}}\n"
            )
            result = call_llm_json(prompt, task="content", temperature=0.3)

            if result and isinstance(result, dict):
                answer["answer_body"] = result.get("body", base_body)
                answer["product_mention"] = result.get("promotion_line", "")
                answer["includes_product"] = result.get("includes_promotion", promote)
        else:
            answer["answer_body"] = base_body

        # Add product mention if appropriate
        if promote and answer["product_mention"]:
            answer["answer_body"] += f"\n\n{answer['product_mention']}"

        return answer

    # ── Answer Publishing ────────────────────────────────────────────

    async def publish_answer(self, answer: dict) -> dict:
        """Publish an answer to a Quora question via Playwright.

        Args:
            answer: Answer dict from generate_answer().

        Returns:
            Dict with status, answer_url, error.
        """
        result = {
            "question_title": answer["question_title"],
            "status": "skipped",
            "answer_url": "",
            "error": None,
        }

        if self.dry_run:
            logger.info("[DRY RUN] Would answer: %s", answer["question_title"][:80])
            result["status"] = "simulated"
            return result

        if not self._logged_in:
            result["error"] = "Not logged in"
            return result

        page = self.page

        try:
            # Navigate to the question
            await page.goto(answer["question_url"], wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(3000)

            # Click "Answer" button
            answer_btn = await page.query_selector(
                'button:has-text("Answer"), a:has-text("Write an answer"), '
                'button:has-text("Write Answer")'
            )
            if answer_btn:
                await answer_btn.click()
                await page.wait_for_timeout(2000)

            # Wait for editor to load
            editor = await page.wait_for_selector(
                'div[contenteditable="true"], textarea, div[class*="editor"]',
                timeout=10000,
            )

            if not editor:
                result["error"] = "Could not find answer editor"
                return result

            # Fill in the answer
            body_text = answer.get("answer_body", "")

            # Try to paste the text
            try:
                await editor.click()
                await page.wait_for_timeout(500)
                await page.evaluate(
                    f'navigator.clipboard.writeText(`{body_text[:10000].replace("`", "\\`").replace("$", "\\$")}`)'
                )
                # Ctrl+V to paste
                await page.keyboard.press("Control+V")
                await page.wait_for_timeout(1000)
            except Exception:
                # Fallback: type text
                await page.fill(
                    'div[contenteditable="true"], textarea',
                    body_text[:40000],
                )

            # Submit
            submit_btn = await page.query_selector(
                'button[type="submit"], button:has-text("Submit"), '
                'button:has-text("Post"), button:has-text("Publish")'
            )
            if submit_btn:
                await submit_btn.click()
                await page.wait_for_timeout(5000)

                result["status"] = "published"
                result["answer_url"] = page.url
                logger.info("Published answer to: %s", answer["question_title"][:80])
            else:
                result["status"] = "draft"
                self._save_as_pending(answer)
                logger.info("Saved answer as draft for: %s", answer["question_title"][:80])

        except Exception as exc:
            logger.error("Publishing answer failed: %s", exc)
            result["error"] = str(exc)
            result["status"] = "failed"

        return result

    def _save_as_pending(self, answer: dict):
        """Save an answer as pending for manual review."""
        PENDING_DIR.mkdir(parents=True, exist_ok=True)
        filename = PENDING_DIR / f"quora-{int(time.time())}.json"
        filename.write_text(json.dumps(answer, indent=2), encoding="utf-8")
        logger.info("Saved pending answer: %s", filename)

    # ── Engagement Monitoring ────────────────────────────────────────

    async def check_answer_engagement(self, answer_url: str) -> dict:
        """Check engagement for a published answer.

        Args:
            answer_url: Full Quora answer URL.

        Returns:
            Dict with upvotes, comments, views (if available).
        """
        result = {"url": answer_url, "upvotes": 0, "comments": 0, "views": 0}

        if self.dry_run or not answer_url:
            return result

        try:
            page = self.page
            await page.goto(answer_url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(3000)

            # Try to read upvote count
            try:
                upvote_el = await page.query_selector(
                    'span:has-text("Upvote"), div[class*="upvote"], '
                    'span[class*="count"]'
                )
                if upvote_el:
                    text = await upvote_el.text_content()
                    result["upvotes"] = parse_number(text)
            except Exception:
                pass

        except Exception as exc:
            logger.warning("Engagement check failed: %s", exc)

        return result

    # ── Full Workflow ────────────────────────────────────────────────

    async def run_answering_workflow(
        self,
        topic: str,
        max_answers: int = 2,
        promote: bool = False,
    ) -> list[dict]:
        """Run the complete Quora answering workflow.

        Steps:
          1. Login and verify
          2. Follow relevant topics
          3. Discover and score questions
          4. Generate answers
          5. Publish answers
          6. Check engagement

        Args:
            topic: Content topic.
            max_answers: Number of answers to publish.
            promote: Whether to include product recommendations.

        Returns:
            List of workflow results per answer.
        """
        results = []

        # Step 1: Login
        if not self._logged_in:
            auth_ok = await self.login()
            if not auth_ok:
                return results

        # Step 2: Follow relevant topics
        topic_config = QUORA_TOPICS.get(topic.replace(" ", "_"), {})
        topic_slugs = topic_config.get("quora_topic_slugs", [topic.title()])
        await self.follow_topics(topic_slugs[:3])

        # Step 3: Discover questions
        questions = await self.discover_questions(topic, max_questions=max_answers * 3)

        if not questions:
            logger.warning("No questions found for topic '%s'", topic)
            return results

        # Step 4-6: Answer each question
        for question in questions[:max_answers]:
            # Generate answer
            answer = await self.generate_answer(
                question=question,
                topic=topic,
                promote=promote,
            )

            # Publish
            publish_result = await self.publish_answer(answer)

            # Check engagement if published
            engagement = {}
            if publish_result.get("answer_url"):
                await page.wait_for_timeout(5000)
                engagement = await self.check_answer_engagement(
                    publish_result["answer_url"]
                )

            workflow = {
                "question": question,
                "answer": answer,
                "publish_result": publish_result,
                "engagement": engagement,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

            self._save_result(workflow)
            results.append(workflow)

            # Random delay between answers
            if len(results) < max_answers:
                await page.wait_for_timeout(random.randint(5000, 10000))

        return results

    def _save_result(self, workflow: dict):
        """Save workflow result to disk."""
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        filename = OUTPUT_DIR / f"quora-{int(time.time())}.json"
        try:
            filename.write_text(json.dumps(workflow, indent=2), encoding="utf-8")
        except OSError as exc:
            logger.warning("Failed to save result: %s", exc)


# ── Helper ────────────────────────────────────────────────────────────────

def parse_number(text: str) -> int:
    """Parse a number string (e.g. '1.2k' → 1200)."""
    text = text.strip().lower().replace(",", "")
    multiplier = 1
    if "k" in text:
        multiplier = 1000
        text = text.replace("k", "")
    elif "m" in text:
        multiplier = 1000000
        text = text.replace("m", "")
    try:
        return int(float(text) * multiplier)
    except (ValueError, TypeError):
        return 0


# ── CLI ────────────────────────────────────────────────────────────────────

def build_parser():
    import argparse
    parser = argparse.ArgumentParser(
        description="Quora Automation — Playwright + LLM Answering",
    )
    subparsers = parser.add_subparsers(dest="command")

    # Answer command
    answer_parser = subparsers.add_parser("answer", help="Answer questions on a topic")
    answer_parser.add_argument("--topic", "-t", default="anxiety",
                                help="Content topic")
    answer_parser.add_argument("--max-answers", "-n", type=int, default=2,
                                help="Maximum answers to publish")
    answer_parser.add_argument("--promote", "-p", action="store_true",
                                help="Include product recommendations")
    answer_parser.add_argument("--dry-run", "-d", action="store_true",
                                help="Simulate without publishing")
    answer_parser.add_argument("--visible", action="store_true",
                                help="Show browser window")

    # Find questions
    find_parser = subparsers.add_parser("find", help="Find and score questions")
    find_parser.add_argument("--topic", "-t", default="anxiety",
                              help="Search topic")
    find_parser.add_argument("--limit", type=int, default=10,
                              help="Maximum questions to find")
    find_parser.add_argument("--dry-run", "-d", action="store_true",
                              help="Simulate without browsing")

    return parser


async def main():
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command not in ("answer", "find"):
        parser.print_help()
        return

    automation = QuoraAutomation(
        headless=not (getattr(args, "visible", False) or False),
        dry_run=getattr(args, "dry_run", False),
    )

    try:
        await automation.start_browser()

        if args.command == "find":
            questions = await automation.discover_questions(
                topic=args.topic,
                max_questions=args.limit,
            )
            print(f"\nQuestions on '{args.topic}':")
            print(f"{'Score':<8} {'Title':<60} {'URL'}")
            print("-" * 100)
            for q in questions:
                score = q.get("score", 0.5)
                bar = "█" * int(score * 10) + "░" * (10 - int(score * 10))
                print(f"{score:.2f} {bar} {q['title'][:55]:<55}")
                print(f"{'':<8} {q['url']:<90}")
                print()

        elif args.command == "answer":
            results = await automation.run_answering_workflow(
                topic=args.topic,
                max_answers=args.max_answers,
                promote=args.promote,
            )
            print(json.dumps(results, indent=2))

    finally:
        await automation.close_browser()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
