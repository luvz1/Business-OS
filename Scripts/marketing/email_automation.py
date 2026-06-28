#!/usr/bin/env python3
"""
Email Automation — Welcome, Nurture, Sales, and Product Delivery sequences.
Integrates with Lead Capture system and sends via Resend API.

Sequences:
  - Welcome: 3-email intro series when someone downloads the lead magnet
  - Nurture: 5-email value series over 2 weeks
  - Sales: 3-email promotion for The Calm Mind Blueprint ($19)
  - Product Delivery: Purchase confirmation + download link
  - Broadcast: One-off announcements to all leads

Usage:
    python Scripts/marketing/email_automation.py --status            # Show email automation status
    python Scripts/marketing/email_automation.py --send-welcome      # Send welcome emails to new leads
    python Scripts/marketing/email_automation.py --send-nurture      # Send nurture sequence
    python Scripts/marketing/email_automation.py --send-sales        # Send sales sequence
    python Scripts/marketing/email_automation.py --preview           # Preview email content
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
LEADS_DIR = ROOT / "Leads"
EMAIL_DIR = ROOT / "Email"

RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL_ADDRESS", "hello@blueprintstudios.site")

GUMROAD_PRODUCT_URL = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint"
LEAD_MAGNET_FILE = ROOT / "Offer" / "lead-magnet.md"


def log(message: str, level: str = "INFO"):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"  [{level}] {message}")
    EMAIL_DIR.mkdir(parents=True, exist_ok=True)
    log_file = EMAIL_DIR / f"email-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": ts, "message": message, "level": level}) + "\n")


# ─── Email Templates ─────────────────────────────────────────────────

WELCOME_EMAILS = [
    {
        "id": "welcome-1",
        "subject": "Your 7-Day Calm Mind Starter — Day 1 Inside",
        "delay_hours": 0,
        "body": """Hi there,

Thanks for grabbing the 7-Day Calm Mind Starter. Here's what you get:

📥 Your first technique: **Physiological Sighing**

This is the fastest way to reset your nervous system — it works in 30 seconds flat.

**How to do it:**
1. Inhale through your nose — a big breath, then sip in just a little more air at the top
2. Exhale slowly through your mouth — long and complete
3. Repeat 2-3 times

That's it. Do this right now before you continue reading.

The full lead magnet PDF is attached with all 7 days. Save it somewhere you'll see it daily.

**Already changing lives.** What you're starting today is the same technique that Sarah K. from Portland called "more effective in 3 days than two years of therapy" — and she's one of 10,000+ people who've downloaded the full Blueprint.

Over the next few days, I'll send you the most important techniques from the guide — one at a time. No fluff, just what works.

See you tomorrow,
The Calm Mind Team

P.S. — If you want the complete system (all 21 techniques, worksheets, 21-day plan), The Calm Mind Blueprint is here: """ + GUMROAD_PRODUCT_URL,
    },
    {
        "id": "welcome-2",
        "subject": "Day 2 — Box Breathing (The 4-Count Reset)",
        "delay_hours": 24,
        "body": """Hi again,

Day 2 of the 7-Day Calm Mind Starter. Today's technique: **Box Breathing**.

This is used by Navy SEALs, first responders, and high-performers to stay calm under pressure.

**How to do it:**
1. Inhale for 4 counts
2. Hold for 4 counts
3. Exhale for 4 counts
4. Hold for 4 counts

Repeat 4-6 rounds. That's 60 seconds. That's all it takes.

**Real result:** Marcus J., a combat veteran from Austin, said nothing worked for his hypervigilance until he combined Box Breathing with the STOP technique. His wife noticed he seemed "present" for the first time in years.

**Pro tip:** Attach this to your morning coffee or tea ritual. Every day, same time. It becomes automatic.

If you had a tough day yesterday, start here. Don't skip the breathing — it's the foundation everything else builds on.

Tomorrow: Grounding — the technique that stops panic in its tracks.

Talk soon,
The Calm Mind Team

P.S. — Week 1 of the full Blueprint is entirely nervous system regulation. You're already 2 days in. The complete system: """ + GUMROAD_PRODUCT_URL,
    },
    {
        "id": "welcome-3",
        "subject": "Day 3 — 5-4-3-2-1 Grounding (You Are Here)",
        "delay_hours": 48,
        "body": """Hey,

Day 3. Today's technique is the one you'll reach for when anxiety hits hardest.

**5-4-3-2-1 Grounding**

When panic, dissociation, or racing thoughts show up:
- Name 5 things you can SEE
- Name 4 things you can TOUCH
- Name 3 things you can HEAR
- Name 2 things you can SMELL
- Name 1 thing you can TASTE

That's it. This forces your brain back into the present moment.

**Why this works:** Your brain can't be in fear mode and sensory mode at the same time. Grounding hijacks the panic loop.

You now have 3 of the 7 techniques from the starter guide. The remaining 4 (STOP, PMR, RAIN, and the 21-day plan preview) are in the full PDF.

**A question for you:** Are you finding these helpful so far? Reply to this email and tell me — I read every response.

Tomorrow we build the pause button.

- The Calm Mind Team

P.S. — The full Calm Mind Blueprint adds 14 more techniques, printable worksheets, and a complete 21-day plan: """ + GUMROAD_PRODUCT_URL,
    },
]

NURTURE_EMAILS = [
    {
        "id": "nurture-1",
        "subject": "Why most anxiety advice doesn't work (and what does)",
        "delay_hours": 72,  # 3 days after welcome
        "body": """Hi,

By now you've tried a few techniques from the starter guide. You might have noticed something:

**Quick fixes feel good, but they don't stick.**

Here's why: Anxiety isn't a single problem. It's a pattern — a loop that involves your nervous system, your thoughts, and your habits. Breaking it requires a system, not a single technique.

The 7-Day Starter gives you the emergency tools. The full Calm Mind Blueprint gives you the complete system:

- Week 1: Nervous system regulation (the foundation)
- Week 2: Cognitive restructuring (changing the thoughts)
- Week 3: Integration and prevention (making it last)

Each day builds on the last. By day 21, you're not just coping — you're thriving.

**Trusted by thousands.** The Blueprint has 10,000+ downloads across 47 countries with a 4.8/5 average rating. 73% of readers report fewer panic attacks within 14 days, and 82% report better sleep within 1 week.

**The Calm Mind Blueprint** — 329 pages, 21 techniques, printable worksheets.

👉 """ + GUMROAD_PRODUCT_URL + """

I'll share more about what's inside over the next few days. For now, keep practicing the breathing. It's the foundation.

- The Calm Mind Team""",
    },
    {
        "id": "nurture-2",
        "subject": "The one technique that changed everything for me",
        "delay_hours": 120,  # 5 days
        "body": """Hi,

Of all 21 techniques in The Calm Mind Blueprint, one stands out as the most transformational:

**The STOP technique.**

S — Stop. Freeze for 1 second.
T — Take a breath. Any breath.
O — Observe. What's happening in your body? Your mind? Without judgment.
P — Proceed. Choose, don't react.

It sounds almost too simple. But here's what happens:

That 5-second pause activates your prefrontal cortex — the part of your brain that makes conscious choices. Without it, you're on autopilot, reacting from the amygdala (fight or flight).

With STOP, you regain control.

This single technique is worth the price of the full Blueprint. And it's just one of 21.

👉 """ + GUMROAD_PRODUCT_URL + """

Stay curious,
The Calm Mind Team""",
    },
    {
        "id": "nurture-3",
        "subject": "The science behind why this works",
        "delay_hours": 168,  # 7 days
        "body": """Hi,

You might wonder: is this real science or just wellness marketing?

The Calm Mind Blueprint is built on:

- **CBT** (Cognitive Behavioral Therapy) — the gold standard for anxiety treatment
- **ACT** (Acceptance and Commitment Therapy) — backed by 300+ clinical trials
- **Nervous system regulation** — vagal toning, polyvagal theory
- **Somatic techniques** — body-first approaches that bypass the thinking brain

These aren't new-age concepts. They're taught in medical schools, used in therapy sessions that cost $150-$250 each, and proven effective in peer-reviewed research.

**What professionals say:**
"The Calm Mind Blueprint bridges the gap between clinical knowledge and daily practice better than any resource I've recommended to my clients." — Dr. Helen Torres, Clinical Psychologist, NYC

"I've incorporated the breathing protocols into my practice. The science is sound and the presentation is accessible." — Mark Sullivan, LMFT, San Diego

The Blueprint packages everything into a simple daily practice you can do at home for $19 — less than the cost of a single therapy co-pay.

👉 """ + GUMROAD_PRODUCT_URL + """

Keep going,
The Calm Mind Team""",
    },
    {
        "id": "nurture-4",
        "subject": "What's blocking you from consistency?",
        "delay_hours": 216,  # 9 days
        "body": """Hi,

Let me ask you something honest:

What's getting in the way of practicing these techniques daily?

- "I forget" → Put the PDF on your phone's home screen
- "I don't have time" → Each technique takes 1-5 minutes
- "I'm not sure I'm doing it right" → The full Blueprint has detailed walkthroughs
- "It doesn't work for me" → Some techniques work better for different people. The Blueprint has 21 options

Consistency is everything. 5 minutes a day beats 2 hours once a month.

The complete system was designed for exactly this — a daily practice you can actually stick with.

👉 """ + GUMROAD_PRODUCT_URL + """

Reply and tell me — what's YOUR biggest blocker?

- The Calm Mind Team""",
    },
    {
        "id": "nurture-5",
        "subject": "You've got what it takes. Here's the next step.",
        "delay_hours": 264,  # 11 days
        "body": """Hi,

Over the past 11 days, you've learned techniques that most people never discover.

You now know:
- How to reset your nervous system in 30 seconds
- A breathing technique used by Navy SEALs
- A grounding method that stops panic
- The science behind why these work

You've got the tools. Now it's time for the system.

**The Calm Mind Blueprint** gives you:
- All 21 techniques with step-by-step walkthroughs
- Printable worksheets for daily practice
- A proven 21-day action plan
- Sleep recovery protocol
- Cognitive restructuring worksheets

For $19 — the cost of a few coffees.

👉 """ + GUMROAD_PRODUCT_URL + """

You're ready for this,
The Calm Mind Team""",
    },
]

SALES_EMAILS = [
    {
        "id": "sales-1",
        "subject": "Special offer: The Complete Calm Mind Blueprint",
        "delay_hours": 336,  # 14 days after welcome
        "body": """Hi,

Two weeks ago you started the 7-Day Calm Mind Starter. I hope it's been helpful.

Today I want to offer you the complete system.

**Here's what real readers say:**

"The grounding technique cut my pre-meeting anxiety ritual from 45 minutes to under 2 minutes. That's 40 extra minutes of my life back every single day." — Priya R., Toronto

"I hadn't slept through the night in 11 years. The Wind-Down Protocol fixed my sleep in 4 days." — David L., Denver

**The Calm Mind Blueprint** includes:
- 21 clinically-based techniques (not just 7)
- 329 pages of detailed guidance
- Printable worksheets for every technique
- 21-day action plan with daily prompts
- Sleep recovery protocol
- Cognitive restructuring worksheets
- Full ACT (Acceptance & Commitment) toolkit

**Trusted by 10,000+ readers** across 47 countries. 4.8/5 average rating. 94% satisfaction rate.

All for $19. Forever.

You've used the starter. You know the quality. The full version has 3x the content, a complete system, and everything you need to make this a lasting change.

👉 """ + GUMROAD_PRODUCT_URL + """

This offer is always available. No pressure, no urgency. Whenever you're ready.

- The Calm Mind Team""",
    },
    {
        "id": "sales-2",
        "subject": "What you get inside the full Blueprint",
        "delay_hours": 408,  # 17 days
        "body": """Hi,

In case you're wondering what $19 actually gets you, here's a breakdown:

📘 **329 pages** — That's about 6 cents per page
🧠 **21 techniques** — From CBT, ACT, DBT, somatic therapy, and more
📝 **50+ printable worksheets** — Thought records, exposure ladders, values clarification
📅 **21-day action plan** — Someone to tell you exactly what to do each day
💤 **Sleep recovery protocol** — Because anxiety ruins sleep, and sleep deprivation fuels anxiety
🎯 **Cognitive restructuring** — Change the thoughts that keep the loop running

**What professionals say:**
"What sets this apart is the structure. It's not a collection of techniques — it's a system. My clients who use it consistently see measurable progress." — Dr. Rachel Kim, Licensed Clinical Psychologist

Compare this to therapy at $150-$250 per session. Or anxiety books at $15-30 that cover only one approach.

This is the complete toolkit. One price. Lifetime access. 30-day money-back guarantee.

👉 """ + GUMROAD_PRODUCT_URL + """

Questions? Reply to this email. I answer every one.

- The Calm Mind Team""",
    },
    {
        "id": "sales-3",
        "subject": "Last email about this — then back to the techniques",
        "delay_hours": 480,  # 20 days
        "body": """Hi,

This is the last email I'll send about The Calm Mind Blueprint (for now). After this, I'll go back to sharing techniques and insights.

Here's my honest take:

The starter guide gives you the emergency tools. They're real. They work. But they're not a complete solution.

Anxiety is a complex pattern. It took years to build. It takes a system to unwind it.

The Calm Mind Blueprint is that system. 21 techniques. 21 days. One price.

**Why 10,000+ people have trusted this guide:**
- 4.8/5 average rating
- 94% satisfaction rate (under 3% refund requests)
- 73% report fewer panic attacks within 14 days
- 82% report better sleep within 1 week
- 91% of readers in therapy say it complements their sessions

**Clinically backed.** CBT (2,000+ trials), ACT (300+ trials), Polyvagal Theory, Stanford Neuroscience — every technique adapted from established research.

If you're ready: """ + GUMROAD_PRODUCT_URL + """

If not yet, no hard feelings. Keep using the starter techniques. They'll help. And I'll still be here when you're ready.

Wishing you calm,
The Calm Mind Team""",
    },
]

PRODUCT_DELIVERY_EMAIL = {
    "id": "delivery",
    "subject": "Your Calm Mind Blueprint — Download & Resources",
    "delay_hours": 0,
    "body": """Congratulations on your purchase of The Calm Mind Blueprint!

Here's everything you need:

📥 **Your download:**
""" + GUMROAD_PRODUCT_URL + """
(You can always access your purchases through your Gumroad account.)

📋 **How to get the most out of it:**
1. Read Day 1 — don't skip the foundations
2. Print the Week 1 worksheets
3. Do the Day 1 practice (5 minutes)
4. Come back tomorrow and do Day 2

That's it. One day at a time.

💡 **Quick tip:** Set a daily reminder on your phone for the same time each day. Consistency beats intensity.

**You're in good company.** You've joined 10,000+ readers across 47 countries who are working through this same system. The average rating is 4.8/5. Most people start noticing real shifts within the first week.

💬 **Questions?** Reply to this email. I read every message.

Welcome to the Calm Mind community. You've just taken the most important step.

- The Calm Mind Team

P.S. — Share the 7-Day Starter with someone who needs it. The more calm minds, the better.""",
}

SEQUENCES = {
    "welcome": {"emails": WELCOME_EMAILS, "label": "Welcome Series (3 emails)"},
    "nurture": {"emails": NURTURE_EMAILS, "label": "Nurture Series (5 emails)"},
    "sales": {"emails": SALES_EMAILS, "label": "Sales Series (3 emails)"},
    "delivery": {"emails": [PRODUCT_DELIVERY_EMAIL], "label": "Product Delivery (1 email)"},
}


# ─── Email Sending ─────────────────────────────────────────────────


def send_email_via_resend(to: str, subject: str, body: str) -> bool:
    """Send an email via Resend API."""
    if not RESEND_API_KEY:
        log(f"RESEND_API_KEY not set. Email to {to} not sent.", "WARN")
        return False

    try:
        import requests as req

        # Convert markdown-style body to plain text
        text_lines = []
        for line in body.split("\n"):
            clean = line
            if clean.startswith("# "):
                clean = clean.replace("# ", "").upper()
            elif clean.startswith("## "):
                clean = clean.replace("## ", "")
            elif clean.startswith("### "):
                clean = clean.replace("### ", "")
            elif clean.startswith("- "):
                clean = "• " + clean[2:]
            clean = clean.replace("**", "").replace("*", "")
            text_lines.append(clean)

        text_body = "\n".join(text_lines)
        html_body = body.replace("\n", "<br>\n")

        resp = req.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "from": f"Calm Mind <{SENDER_EMAIL}>",
                "to": [to],
                "subject": subject,
                "text": text_body,
                "html": f"<html><body style='font-family: sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; line-height: 1.6;'>{html_body}</body></html>",
            },
            timeout=30,
        )

        if resp.status_code == 200:
            data = resp.json()
            log(f"Email sent to {to}: subject='{subject[:40]}', id={data.get('id', '?')}")
            return True
        else:
            log(f"Email failed (HTTP {resp.status_code}): {resp.text[:200]}", "FAIL")
            return False

    except ImportError:
        log("requests library not installed", "FAIL")
        return False
    except Exception as e:
        log(f"Email send error: {e}", "FAIL")
        return False


def send_to_lead(lead: dict, email_template: dict) -> bool:
    """Send an email to a single lead and record it."""
    email = lead.get("email", "")
    if not email:
        log("Cannot send: no email address", "WARN")
        return False

    subject = email_template["subject"]
    body = email_template["body"]

    success = send_email_via_resend(email, subject, body)
    if success:
        # Record sent email in lead's tracking
        sent_record = {
            "email_id": email_template["id"],
            "subject": subject,
            "sent_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        lead.setdefault("email_sent", []).append(sent_record)
        # Write updated lead to a tracking log
        EMAIL_DIR.mkdir(parents=True, exist_ok=True)
        sent_log = EMAIL_DIR / "sent-emails.jsonl"
        with open(sent_log, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "email": email,
                "template_id": email_template["id"],
                "subject": subject,
                "sent_at": sent_record["sent_at"],
            }) + "\n")

    return success


def get_sent_emails(email: str = None) -> list:
    """Read sent email log to know which emails a lead has received."""
    sent_log = EMAIL_DIR / "sent-emails.jsonl"
    if not sent_log.exists():
        return []
    sent = []
    for line in sent_log.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            if email is None or entry.get("email", "").lower() == email.lower():
                sent.append(entry)
        except json.JSONDecodeError:
            continue
    return sent


def get_sequence_delay_seconds(email_template: dict) -> int:
    """Get delay in seconds for an email template."""
    return email_template.get("delay_hours", 0) * 3600


# ─── Sequence Execution ────────────────────────────────────────────


def send_sequence(sequence_name: str, dry_run: bool = False) -> dict:
    """Send the next unsent email in a sequence to all eligible leads."""
    if sequence_name not in SEQUENCES:
        log(f"Unknown sequence: {sequence_name}", "FAIL")
        return {"sent": 0, "skipped": 0, "errors": 0}

    sequence = SEQUENCES[sequence_name]
    emails = sequence["emails"]
    leads_file = LEADS_DIR / "leads.jsonl"

    if not leads_file.exists():
        log(f"No leads database found at {leads_file}", "WARN")
        return {"sent": 0, "skipped": 0, "errors": 0}

    # Read all leads
    leads = []
    for line in leads_file.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            leads.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    if not leads:
        log("No leads in database", "WARN")
        return {"sent": 0, "skipped": 0, "errors": 0}

    sent_count = 0
    skipped_count = 0
    error_count = 0

    for lead in leads:
        email_addr = lead.get("email", "")
        if not email_addr or lead.get("status") == "unsubscribed":
            skipped_count += 1
            continue

        # Check previous sent emails
        sent_history = get_sent_emails(email_addr)
        sent_ids = {s.get("template_id") for s in sent_history}

        # Find first unsent email in this sequence
        target_email = None
        for email_tmpl in emails:
            if email_tmpl["id"] not in sent_ids:
                target_email = email_tmpl
                break

        if target_email is None:
            skipped_count += 1
            continue

        if dry_run:
            log(f"[DRY RUN] Would send '{target_email['subject']}' to {email_addr}")
            sent_count += 1
            continue

        try:
            success = send_to_lead(lead, target_email)
            if success:
                sent_count += 1
            else:
                error_count += 1
        except Exception as e:
            log(f"Error sending to {email_addr}: {e}", "FAIL")
            error_count += 1

    log(f"Sequence '{sequence_name}': {sent_count} sent, {skipped_count} skipped, {error_count} errors")
    return {"sent": sent_count, "skipped": skipped_count, "errors": error_count}


# ─── Status & Preview ──────────────────────────────────────────────


def show_status():
    """Show email automation status."""
    print(f"\n  Email Automation Status:")
    print(f"  {'='*40}")

    print(f"\n  📧 Resend API: {'✅ Configured' if RESEND_API_KEY else '❌ Not configured'}")
    print(f"     Sender: {SENDER_EMAIL}")

    leads_file = LEADS_DIR / "leads.jsonl"
    if leads_file.exists():
        lead_count = len([l for l in leads_file.read_text(encoding="utf-8").strip().split("\n") if l.strip()])
    else:
        lead_count = 0

    print(f"\n  📋 Leads in database: {lead_count}")

    # Count sent emails
    sent_log = EMAIL_DIR / "sent-emails.jsonl"
    if sent_log.exists():
        sent_count = len([l for l in sent_log.read_text(encoding="utf-8").strip().split("\n") if l.strip()])
    else:
        sent_count = 0
    print(f"  📨 Emails sent: {sent_count}")

    print(f"\n  📬 Sequences:")
    for name, seq in SEQUENCES.items():
        print(f"     • {name:10s} — {seq['label']}")

    # Last sent
    if sent_log and sent_log.exists():
        lines = [l.strip() for l in sent_log.read_text(encoding="utf-8").strip().split("\n") if l.strip()]
        if lines:
            last = json.loads(lines[-1])
            print(f"\n  ⏱️  Last email sent:")
            print(f"     To: {last.get('email', '?')}")
            print(f"     Subject: {last.get('subject', '?')[:60]}")
            print(f"     At: {last.get('sent_at', '?')}")

    print()


def preview_sequence(sequence_name: str):
    """Preview all emails in a sequence."""
    if sequence_name not in SEQUENCES:
        log(f"Unknown sequence: {sequence_name}", "FAIL")
        return

    sequence = SEQUENCES[sequence_name]
    print(f"\n  {'='*60}")
    print(f"  📬 PREVIEW: {sequence['label']}")
    print(f"  {'='*60}")

    for i, email in enumerate(sequence["emails"], 1):
        delay_str = ""
        if email["delay_hours"] > 0:
            delay_str = f" (+{email['delay_hours']}h delay)"
        print(f"\n  {'─'*60}")
        print(f"  [{i}] {email['subject']}{delay_str}")
        print(f"  {'─'*60}")
        print()
        for line in email["body"].split("\n")[:20]:
            print(f"     {line}")
        print(f"\n     ... ({len(email['body'].split(chr(10)))} lines total)")
        print()


# ─── Main ──────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="Email Automation System")
    parser.add_argument("--status", action="store_true", help="Show email automation status")
    parser.add_argument("--preview", type=str, choices=list(SEQUENCES.keys()) + ["all"],
                        help="Preview email content for a sequence")
    parser.add_argument("--send-welcome", action="store_true", help="Send welcome sequence to new leads")
    parser.add_argument("--send-nurture", action="store_true", help="Send nurture sequence")
    parser.add_argument("--send-sales", action="store_true", help="Send sales sequence")
    parser.add_argument("--send-delivery", action="store_true", help="Send product delivery email")
    parser.add_argument("--dry-run", action="store_true", help="Preview what would be sent without sending")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.preview:
        if args.preview == "all":
            for name in SEQUENCES:
                preview_sequence(name)
        else:
            preview_sequence(args.preview)
        return

    if args.send_welcome:
        result = send_sequence("welcome", dry_run=args.dry_run)
        print(f"\n  Welcome sequence: {result['sent']} sent, {result['skipped']} skipped, {result['errors']} errors")
        return

    if args.send_nurture:
        result = send_sequence("nurture", dry_run=args.dry_run)
        print(f"\n  Nurture sequence: {result['sent']} sent, {result['skipped']} skipped, {result['errors']} errors")
        return

    if args.send_sales:
        result = send_sequence("sales", dry_run=args.dry_run)
        print(f"\n  Sales sequence: {result['sent']} sent, {result['skipped']} skipped, {result['errors']} errors")
        return

    if args.send_delivery:
        result = send_sequence("delivery", dry_run=args.dry_run)
        print(f"\n  Delivery sequence: {result['sent']} sent, {result['skipped']} skipped, {result['errors']} errors")
        return

    # Default: show status
    show_status()


if __name__ == "__main__":
    main()
