"""Email Sequences — Automated post-purchase and lead nurturing sequences.

Defines the sequence engine that manages:
  - Post-purchase sequences (Day 0: Welcome, Day 3: Tips, Day 7: Review + Upsell)
  - Lead magnet delivery
  - Abandoned checkout recovery

Each sequence is a list of steps with a delay, template, and data configuration.
The SequenceEngine processes steps that are due and updates their status.

Usage:
    from email_sequences import SequenceEngine

    engine = SequenceEngine()
    # Register a sequence for a new customer
    engine.register_post_purchase(
        email="customer@example.com",
        product_permalink="nsr-toolkit",
    )
    # Process due steps
    results = engine.process_due_steps()
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional

from email_client import EmailClient

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "email-sales"
SEQUENCES_FILE = OUTPUT_DIR / "sequences.json"
SEQUENCES_HISTORY_FILE = OUTPUT_DIR / "sequences_history.jsonl"
ERROR_LOG_FILE = OUTPUT_DIR / "logs" / "errors.jsonl"

for d in [OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Sequence Definitions ───────────────────────────────────────────────────────

# ── Day-Specific Nurture Content ───────────────────────────────────────────────

NURTURE_DAY_CONTENT: dict[str, dict[str, str]] = {
    "day_1": {
        "name": "Welcome + Free Guide",
        "scheduled_at": "immediate",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "Your 7-Day Anxiety Relief Guide is inside",
        "body_html": """<p>You just took the first step toward reclaiming your peace.</p>
<p><strong>Your free guide is ready:</strong> <a href="{download_link}" style="color:#4A9E8E;">Download the 7-Day Anxiety Relief Guide</a></p>
<p>Here's what's inside:</p>
<ul>
<li>Day 1: The 5-4-3-2-1 Grounding Technique (works in 2 minutes)</li>
<li>Day 2: The Physiological Sigh (resets your nervous system in 10 seconds)</li>
<li>All 7 days of proven, science-backed techniques</li>
</ul>
<p>Over the next week, I'll send you one email per day with a technique you can use immediately, the science behind why it works, and a simple action step.</p>
<p>No fluff. No spam. Just evidence-based tools that work.</p>
<p>— Tyler</p>""",
        "cta_text": "Download Your Free Guide",
        "cta_url_template": "{download_link}",
    },
    "day_2": {
        "name": "The One Technique That Changed Everything",
        "scheduled_at": "24h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "The One Technique That Changed Everything",
        "body_html": """<p>If you only learn one technique from this series, make it this one.</p>
<p>The <strong>Physiological Sigh</strong> is a breathing pattern that resets your nervous system in under 30 seconds. It's the fastest way I know to drop your heart rate and signal safety to your brain.</p>
<p><strong>How to do it:</strong></p>
<ol>
<li>Inhale deeply through your nose</li>
<li>Without exhaling, take one more sip of air</li>
<li>Exhale slowly through your mouth</li>
</ol>
<p>That's it. One cycle. The double inhale reinflates tiny air sacs in your lungs (alveoli) that collapse under stress, maximizing oxygen exchange. The long exhale activates your vagus nerve, triggering the parasympathetic "rest and digest" response.</p>
<p><strong>Try it now.</strong> Right where you're sitting. One cycle. Notice how your shoulders drop.</p>
<p>This works because your body can't tell the difference between a real threat and a perceived one — but it <em>can</em> tell the difference between a fast exhale and a slow one. The slow exhale is a chemical signal that says "danger passed."</p>""",
    },
    "day_3": {
        "name": "Why Most Anxiety Advice Is Wrong",
        "scheduled_at": "48h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "Why Most Anxiety Advice Is Wrong",
        "body_html": """<p>Most anxiety advice tells you to "just calm down" or "think positive."</p>
<p>This isn't just unhelpful — it's counterproductive.</p>
<p>When your sympathetic nervous system is activated (fight-or-flight), your prefrontal cortex — the logical, rational part of your brain — partially shuts down. Telling someone in that state to "calm down" is like telling someone with a broken leg to "just walk it off."</p>
<p><strong>What actually works:</strong></p>
<ol>
<li><strong>Bottom-up regulation.</strong> Use your body to signal safety to your brain (breathing, movement, temperature).</li>
<li><strong>Vagus nerve activation.</strong> Slow exhales, cold exposure, humming — these stimulate the nerve that controls your relaxation response.</li>
<li><strong>Grounding.</strong> The 5-4-3-2-1 technique (5 things you see, 4 you feel, 3 you hear, 2 you smell, 1 you taste) interrupts the panic loop by forcing your brain to process sensory input.</li>
</ol>
<p>Tomorrow, I'll show you the science of what's happening in your brain when anxiety hits — and why understanding it is the first step to controlling it.</p>""",
    },
    "day_4": {
        "name": "Your Brain On Anxiety",
        "scheduled_at": "72h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "Your Brain On Anxiety: The Science",
        "body_html": """<p>Here's what happens in your brain during an anxiety episode:</p>
<ol>
<li><strong>Amygdala detects threat.</strong> Your brain's alarm system fires, even for non-life-threatening triggers (a deadline, an email, a thought).</li>
<li><strong>HPA axis activates.</strong> Your hypothalamus, pituitary gland, and adrenal glands release cortisol and adrenaline.</li>
<li><strong>Prefrontal cortex downregulates.</strong> The logical part of your brain gets less blood flow, making it harder to reason your way out of the panic.</li>
<li><strong>Physical symptoms appear.</strong> Rapid heartbeat, shallow breathing, sweating, tight chest — your body is preparing for a threat that doesn't exist.</li>
</ol>
<p><strong>The good news:</strong> This loop can be interrupted at any point. The easiest intervention point is #4 — physical symptoms.</p>
<p>When you use a technique like box breathing (inhale 4s, hold 4s, exhale 4s, hold 4s) or the physiological sigh, you're sending sensory feedback that overrides the alarm signal. Your brain receives "heart rate slowing, breath deepening" and updates its threat assessment accordingly.</p>
<p><strong>Understanding this makes it less scary.</strong> Anxiety isn't a mysterious force — it's a biological loop with predictable steps and proven interrupt patterns.</p>""",
    },
    "day_5": {
        "name": "3 Quick Wins For Today",
        "scheduled_at": "96h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "3 Quick Wins For Today",
        "body_html": """<p>Three techniques you can use right now, wherever you are:</p>
<p><strong>1. The 5-4-3-2-1 Grounding Technique</strong></p>
<p>When anxiety spikes, name:</p>
<ul>
<li>5 things you can SEE</li>
<li>4 things you can FEEL (your feet on the floor, the chair under you)</li>
<li>3 things you can HEAR</li>
<li>2 things you can SMELL</li>
<li>1 thing you can TASTE</li>
</ul>
<p>This forces your brain to process sensory input, interrupting the anxiety loop in about 60 seconds.</p>
<p><strong>2. Box Breathing (Navy SEAL Protocol)</strong></p>
<p>Inhale 4 seconds → Hold 4 seconds → Exhale 4 seconds → Hold 4 seconds.</p>
<p>Repeat 4-5 cycles. Used by special forces to stay calm under extreme pressure.</p>
<p><strong>3. Temperature Reset</strong></p>
<p>Splash cold water on your face or hold an ice cube. The mammalian dive reflex instantly slows your heart rate and activates your parasympathetic nervous system.</p>
<p>All three of these work by sending physical safety signals to your brain. No positive thinking required.</p>""",
    },
    "day_6": {
        "name": "Meet The Calm Mind Blueprint",
        "scheduled_at": "120h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "Meet The Calm Mind Blueprint",
        "body_html": """<p>This week you've learned individual techniques — powerful ones that work in the moment.</p>
<p>But here's what I've found working with hundreds of people: <strong>individual techniques help you survive a panic attack. A complete system helps you leave anxiety behind.</strong></p>
<p>That's why I built <strong>The Calm Mind Blueprint</strong> — a structured, 21-step system that builds on itself:</p>
<ul>
<li><strong>329 pages</strong> of science-backed content organized into a day-by-day progression</li>
<li><strong>50+ printable worksheets</strong> — exercises, trackers, crisis plans, journaling prompts</li>
<li><strong>Sleep recovery protocol</strong> — the exact sequence to reset your sleep in 7 nights</li>
<li><strong>Crisis plan builder</strong> — a personalized panic response plan you build once and use forever</li>
<li><strong>21-day action plan</strong> that takes you from first technique to full nervous system regulation</li>
<li><strong>Lifetime updates</strong> — you get every new technique we add</li>
</ul>
<p>The individual techniques you've learned this week are the building blocks. The Blueprint is the house they build.</p>""",
        "cta_text": "Explore The Calm Mind Blueprint",
        "cta_url_template": "{checkout_link}",
    },
    "day_7": {
        "name": "Your 21-Day Transformation Starts Here",
        "scheduled_at": "144h",
        "series_name": "Your 7-Day Anxiety Relief Journey",
        "subject": "Your 21-Day Transformation Starts Here",
        "body_html": """<p>This week you've learned:</p>
<ul>
<li>The Physiological Sigh (nervous system reset in 10 seconds)</li>
<li>5-4-3-2-1 Grounding (interrupt panic in 2 minutes)</li>
<li>Box Breathing (Navy SEAL protocol for calm under pressure)</li>
<li>The science of what's happening in your brain during anxiety</li>
<li>And several more evidence-based techniques</li>
</ul>
<p>These are powerful tools. But they're just the beginning.</p>
<p><strong>The Calm Mind Blueprint</strong> contains ALL 21 techniques — organized into a structured, day-by-day system that builds on itself. Each step prepares you for the next. By day 21, you won't just have techniques — you'll have a completely regulated nervous system.</p>
<p>🚀 <strong>Special offer for series subscribers:</strong> Get instant access for $25+ (pay-what-you-want).</p>
<p>Thank you for trusting me with your journey this week. The full system is ready when you are.</p>
<p>— Tyler</p>
<p>P.S. Your free guide will always be yours. These techniques work on their own — the Blueprint just gives you the complete system.</p>""",
        "cta_text": "Buy The Calm Mind Blueprint",
        "cta_url_template": "{checkout_link}",
    },
}


SEQUENCE_DEFINITIONS = {
    "post_purchase_day_0": {
        "name": "Post-Purchase — Day 0 Welcome",
        "delay_hours": 0,
        "template": "post_purchase_welcome",
        "subject_template": "Welcome to {product_name}! Your download is inside",
    },
    "post_purchase_day_3": {
        "name": "Post-Purchase — Day 3 Tips",
        "delay_hours": 72,
        "template": "post_purchase_tips",
        "subject_template": "Getting the most from {product_name}",
    },
    "post_purchase_day_7": {
        "name": "Post-Purchase — Day 7 Review",
        "delay_hours": 168,
        "template": "post_purchase_review",
        "subject_template": "How are you finding {product_name}?",
    },
    "lead_magnet": {
        "name": "Lead Magnet Delivery",
        "delay_hours": 0,
        "template": "lead_magnet_delivery",
        "subject_template": "Your free guide is ready — {resource_name}",
    },
    "abandoned_checkout": {
        "name": "Abandoned Checkout Recovery",
        "delay_hours": 4,
        "template": "abandoned_checkout",
        "subject_template": "Did you forget something? {product_name} is still waiting",
    },
    "lead_nurture_day_1": {
        "name": "Lead Nurture — Day 1 Welcome + Guide",
        "delay_hours": 0,
        "template": "lead_nurture",
        "subject_template": "Your 7-Day Anxiety Relief Guide is inside",
    },
    "lead_nurture_day_2": {
        "name": "Lead Nurture — Day 2 One Technique",
        "delay_hours": 24,
        "template": "lead_nurture",
        "subject_template": "The One Technique That Changed Everything",
    },
    "lead_nurture_day_3": {
        "name": "Lead Nurture — Day 3 Anxiety Advice",
        "delay_hours": 48,
        "template": "lead_nurture",
        "subject_template": "Why Most Anxiety Advice Is Wrong",
    },
    "lead_nurture_day_4": {
        "name": "Lead Nurture — Day 4 Brain Science",
        "delay_hours": 72,
        "template": "lead_nurture",
        "subject_template": "Your Brain On Anxiety: The Science",
    },
    "lead_nurture_day_5": {
        "name": "Lead Nurture — Day 5 Quick Wins",
        "delay_hours": 96,
        "template": "lead_nurture",
        "subject_template": "3 Quick Wins For Today",
    },
    "lead_nurture_day_6": {
        "name": "Lead Nurture — Day 6 Blueprint Intro",
        "delay_hours": 120,
        "template": "lead_nurture",
        "subject_template": "Meet The Calm Mind Blueprint",
    },
    "lead_nurture_day_7": {
        "name": "Lead Nurture — Day 7 Transformation",
        "delay_hours": 144,
        "template": "lead_nurture",
        "subject_template": "Your 21-Day Transformation Starts Here",
    },
}

# Upsell mapping: some products have a natural upsell path
UPSELL_MAP = {
    "anxiety-reset-guide": {
        "permalink": "nsr-toolkit",
        "name": "Nervous System Regulation Toolkit",
    },
    "nsr-toolkit": {
        "permalink": "the-calm-mind-blueprint",
        "name": "The Calm Mind Blueprint",
    },
    "the-calm-mind-blueprint": {
        "permalink": "nsr-course",
        "name": "Nervous System Regulation Course",
    },
    "nsr-ebook": {
        "permalink": "nsr-toolkit",
        "name": "Nervous System Regulation Toolkit",
    },
}


# ── Sequence Engine ────────────────────────────────────────────────────────────

class SequenceEngine:
    """Email sequence engine that manages automated email flows.

    Manages:
      - Registering customers into sequences (post-purchase, lead magnet, etc.)
      - Tracking which steps have been sent
      - Processing due steps (called by scheduler or CLI)
      - Sequence history and completion tracking
    """

    def __init__(self):
        self._client = EmailClient()
        self._load_state()

    # ── State persistence ───────────────────────────────────────────────────

    def _load_state(self) -> None:
        """Load sequence state from disk."""
        if SEQUENCES_FILE.exists():
            try:
                with open(SEQUENCES_FILE, "r", encoding="utf-8") as f:
                    self._state: dict = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._state = {}
        else:
            self._state = {}

        # Ensure top-level structure
        self._state.setdefault("sequences", [])
        self._state.setdefault("next_id", 1)
        self._state.setdefault("stats", {
            "total_registered": 0,
            "total_completed": 0,
            "total_sent": 0,
        })

    def _save_state(self) -> None:
        """Persist sequence state to disk."""
        SEQUENCES_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SEQUENCES_FILE, "w", encoding="utf-8") as f:
            json.dump(self._state, f, indent=2, default=str)

    def _log_history(self, entry: dict) -> None:
        """Append a history entry to the JSONL file."""
        with open(SEQUENCES_HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")

    # ── Registration ────────────────────────────────────────────────────────

    def register_post_purchase(
        self,
        email: str,
        product_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register a new post-purchase sequence for a customer.

        Creates 3 steps (Day 0, Day 3, Day 7) to be processed automatically.

        Args:
            email: Customer email.
            product_permalink: Gumroad product permalink (e.g., "nsr-toolkit").
            customer_name: Optional customer name for personalisation.

        Returns:
            Sequence ID if registered, None if product unknown.
        """
        product_info = self._get_product_info(product_permalink)
        if not product_info:
            logger.warning(f"Unknown product permalink: {product_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        # Build upsell info
        upsell = UPSELL_MAP.get(product_permalink, {})

        # Product name for templates
        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_d0",
                "sequence_key": "post_purchase_day_0",
                "status": "pending",
                "scheduled_at": now.isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "download_link": self._gumroad_link(product_permalink),
                    "customer_name": customer_name,
                },
            },
            {
                "step_id": f"{sequence_id}_d3",
                "sequence_key": "post_purchase_day_3",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=72)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "customer_name": customer_name,
                },
            },
            {
                "step_id": f"{sequence_id}_d7",
                "sequence_key": "post_purchase_day_7",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=168)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "customer_name": customer_name,
                    "upsell_link": self._gumroad_link(upsell.get("permalink", "")) if upsell else "",
                    "upsell_name": upsell.get("name", ""),
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "post_purchase",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": product_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",  # active, completed, cancelled
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()

        log_entry = {
            "timestamp": now.isoformat(),
            "action": "sequence_registered",
            "sequence_id": sequence_id,
            "type": "post_purchase",
            "email": email,
            "product": product_permalink,
        }
        self._log_history(log_entry)

        logger.info(f"Registered post-purchase sequence {sequence_id} for {email}")
        return sequence_id

    def register_lead_magnet(
        self,
        email: str,
        resource_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register a lead magnet delivery sequence.

        Args:
            email: Subscriber email.
            resource_permalink: Product permalink of the free resource.
            customer_name: Optional customer name.

        Returns:
            Sequence ID if registered, None if product unknown.
        """
        product_info = self._get_product_info(resource_permalink)
        if not product_info:
            logger.warning(f"Unknown resource permalink: {resource_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_lm",
                "sequence_key": "lead_magnet",
                "status": "pending",
                "scheduled_at": now.isoformat(),
                "sent_at": None,
                "template_data": {
                    "resource_name": product_name,
                    "download_link": self._gumroad_link(resource_permalink),
                    "customer_name": customer_name,
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "lead_magnet",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": resource_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()

        log_entry = {
            "timestamp": now.isoformat(),
            "action": "sequence_registered",
            "sequence_id": sequence_id,
            "type": "lead_magnet",
            "email": email,
        }
        self._log_history(log_entry)

        logger.info(f"Registered lead magnet sequence {sequence_id} for {email}")
        return sequence_id

    def register_abandoned_checkout(
        self,
        email: str,
        product_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register an abandoned checkout recovery sequence.

        Args:
            email: Customer email.
            product_permalink: Product permalink that was abandoned.
            customer_name: Optional customer name.

        Returns:
            Sequence ID if registered.
        """
        product_info = self._get_product_info(product_permalink)
        if not product_info:
            logger.warning(f"Unknown product: {product_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_ab",
                "sequence_key": "abandoned_checkout",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=4)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "checkout_link": self._gumroad_link(product_permalink),
                    "customer_name": customer_name,
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "abandoned_checkout",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": product_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()
        logger.info(f"Registered abandoned checkout sequence {sequence_id} for {email}")
        return sequence_id

    def register_lead_nurture(
        self,
        email: str,
        customer_name: str = "",
        download_link: str = "",
        checkout_link: str = "",
    ) -> Optional[str]:
        """Register a 7-day lead nurture sequence for a new subscriber.

        Sends one email per day over 7 days: welcome → value → science →
        quick wins → product intro → purchase CTA.

        Args:
            email: Subscriber email.
            customer_name: Optional customer name for personalisation.
            download_link: Direct download URL for the free guide.
            checkout_link: Product checkout URL (used in Days 6-7).

        Returns:
            Sequence ID if registered.
        """
        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        steps = []
        for day_key, day_config in NURTURE_DAY_CONTENT.items():
            series_name = day_config.get("series_name", "Your 7-Day Anxiety Relief Journey")

            # Build template_data with day-specific content
            body_html = day_config["body_html"].format(
                download_link=download_link,
                checkout_link=checkout_link,
            )

            cta_text = day_config.get("cta_text", "")
            cta_url_template = day_config.get("cta_url_template", "")
            cta_url = cta_url_template.format(
                download_link=download_link,
                checkout_link=checkout_link,
            ) if cta_url_template else ""

            scheduled_at = now
            delay_text = day_config.get("scheduled_at", "immediate")
            if delay_text != "immediate":
                hours = int(delay_text.replace("h", ""))
                scheduled_at = now + timedelta(hours=hours)

            steps.append({
                "step_id": f"{sequence_id}_{day_key}",
                "sequence_key": f"lead_nurture_{day_key}",
                "status": "pending",
                "scheduled_at": scheduled_at.isoformat(),
                "sent_at": None,
                "template_data": {
                    "body_html": body_html,
                    "day_number": day_key.split("_")[1],
                    "series_name": series_name,
                    "subject": day_config["subject"],
                    "cta_text": cta_text,
                    "cta_url": cta_url,
                    "customer_name": customer_name,
                },
            })

        sequence = {
            "id": sequence_id,
            "type": "lead_nurture",
            "email": email,
            "customer_name": customer_name,
            "created_at": now.isoformat(),
            "status": "active",
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()

        self._log_history({
            "timestamp": now.isoformat(),
            "action": "sequence_registered",
            "sequence_id": sequence_id,
            "type": "lead_nurture",
            "email": email,
        })

        logger.info(f"Registered lead nurture sequence {sequence_id} for {email}")
        return sequence_id

    # ── Processing ──────────────────────────────────────────────────────────

    def process_due_steps(self) -> list[dict]:
        """Process all steps that are due (scheduled_at <= now) and send them.

        Returns:
            List of send result dicts for steps that were processed.
        """
        now = datetime.now(timezone.utc)
        results = []

        for seq in self._state["sequences"]:
            if seq.get("status") != "active":
                continue

            for step in seq.get("steps", []):
                if step.get("status") != "pending":
                    continue

                scheduled = step.get("scheduled_at", "")
                if not scheduled or self._parse_iso(scheduled) > now:
                    continue

                # Send the email
                step_def = SEQUENCE_DEFINITIONS.get(step["sequence_key"])
                if not step_def:
                    continue

                subject = step_def["subject_template"].format(**step.get("template_data", {}))
                result = self._client.send(
                    to=seq["email"],
                    subject=subject,
                    template=step_def["template"],
                    template_data=step.get("template_data", {}),
                )

                # Update step status
                step["status"] = "sent" if result.get("status") == "sent" else "failed"
                step["sent_at"] = datetime.now(timezone.utc).isoformat()
                result["sequence_id"] = seq["id"]
                result["step_id"] = step["step_id"]
                results.append(result)

                if result["status"] == "sent":
                    self._state["stats"]["total_sent"] += 1

        # Mark sequences as completed when all steps are done
        self._update_completion()

        self._save_state()
        return results

    def _update_completion(self) -> None:
        """Mark sequences as completed when all steps are sent/cancelled."""
        for seq in self._state["sequences"]:
            if seq.get("status") != "active":
                continue
            all_done = all(
                s.get("status") in ("sent", "failed", "cancelled")
                for s in seq.get("steps", [])
            )
            if all_done:
                seq["status"] = "completed"
                seq["completed_at"] = datetime.now(timezone.utc).isoformat()
                self._state["stats"]["total_completed"] += 1

                self._log_history({
                    "timestamp": seq["completed_at"],
                    "action": "sequence_completed",
                    "sequence_id": seq["id"],
                    "type": seq.get("type"),
                    "email": seq.get("email"),
                })

    # ── Sequence Listing ────────────────────────────────────────────────────

    def list_sequences(
        self,
        status: Optional[str] = None,
        seq_type: Optional[str] = None,
        email: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """List sequences with optional filters.

        Args:
            status: Filter by status (active, completed, cancelled).
            seq_type: Filter by type (post_purchase, lead_magnet, abandoned_checkout).
            email: Filter by customer email.
            limit: Max results.

        Returns:
            List of sequence summaries.
        """
        results = []
        for seq in self._state["sequences"]:
            if status and seq.get("status") != status:
                continue
            if seq_type and seq.get("type") != seq_type:
                continue
            if email and seq.get("email") != email:
                continue

            sent_count = sum(1 for s in seq.get("steps", []) if s.get("status") == "sent")
            results.append({
                "id": seq["id"],
                "type": seq["type"],
                "email": seq["email"],
                "customer_name": seq.get("customer_name", ""),
                "product_name": seq.get("product_name", ""),
                "status": seq["status"],
                "steps_total": len(seq.get("steps", [])),
                "steps_sent": sent_count,
                "created_at": seq["created_at"],
                "completed_at": seq.get("completed_at", ""),
            })

            if len(results) >= limit:
                break

        return results

    def get_stats(self) -> dict:
        """Return sequence engine statistics."""
        return {
            **self._state["stats"],
            "active_sequences": sum(
                1 for s in self._state["sequences"] if s.get("status") == "active"
            ),
            "post_purchase": sum(1 for s in self._state["sequences"] if s.get("type") == "post_purchase"),
            "lead_magnet": sum(1 for s in self._state["sequences"] if s.get("type") == "lead_magnet"),
            "lead_nurture": sum(1 for s in self._state["sequences"] if s.get("type") == "lead_nurture"),
            "abandoned_checkout": sum(
                1 for s in self._state["sequences"] if s.get("type") == "abandoned_checkout"
            ),
        }

    # ── Helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _get_product_info(permalink: str) -> Optional[dict]:
        """Get product info from sales_tracker (lazy import to avoid circular deps)."""
        try:
            from sales_tracker import SalesTracker
            return SalesTracker.get_product_info(permalink)
        except ImportError:
            return None

    @staticmethod
    def _gumroad_link(permalink: str) -> str:
        """Build a Gumroad purchase link."""
        return f"https://blueprintstudios.gumroad.com/l/{permalink}"

    @staticmethod
    def _parse_iso(iso_str: str) -> datetime:
        """Parse ISO 8601 string to datetime, handling Z suffix."""
        if iso_str.endswith("Z"):
            iso_str = iso_str[:-1] + "+00:00"
        try:
            return datetime.fromisoformat(iso_str)
        except (ValueError, TypeError):
            return datetime.now(timezone.utc)
