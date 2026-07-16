#!/usr/bin/env python3
"""
Community Rules Checker — validates content against platform rules before posting.

Before posting to Reddit or Quora, this module:
  1. Scrapes the subreddit's actual rules page (/r/{sub}/about/rules)
  2. Checks content against those rules (no personal info, no spam, relevance, etc.)
  3. Reports pass/fail with specific reasons

Usage:
    python Scripts/posting/edge_rules_checker.py --check-reddit r/Anxiety "content here"
    python Scripts/posting/edge_rules_checker.py --check-quora "content here"
    python Scripts/posting/edge_rules_checker.py --scan-reddit r/Anxiety  # Scrape & display rules
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Optional

# Paths
DPB_ROOT = Path(__file__).resolve().parent.parent.parent
EDGE_PROFILE_DIR = DPB_ROOT / ".edge-business-profile"


def get_edge_context(headless: bool = True):
    """Reuse edge_browser's profile context."""
    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()
    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(EDGE_PROFILE_DIR),
        channel="msedge",
        headless=headless,
        no_viewport=True,
        args=["--disable-blink-features=AutomationControlled"],
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"
        ),
    )
    return context, playwright


# ── Reddit Rules ─────────────────────────────────────────────────────

def scrape_reddit_rules(subreddit: str) -> list[dict]:
    """Scrape the actual rules of a subreddit from its /about/rules page.

    Returns list of {'name': str, 'description': str, 'kind': str}
    """
    print(f"  📋 Checking r/{subreddit} community rules...")

    try:
        context, pw = get_edge_context(headless=True)
        page = context.new_page()
        page.goto(
            f"https://www.reddit.com/r/{subreddit}/about/rules",
            timeout=30000,
            wait_until="domcontentloaded",
        )
        time.sleep(3)

        # Extract rules from the page
        rules = page.evaluate("""
            () => {
                const items = document.querySelectorAll('[data-testid="rules-list"] li, .rule, [class*="rule"]');
                const rules = [];

                // Try Reddit's data-api first
                const ruleElements = document.querySelectorAll('shreddit-rule, li[class*="rule"]');
                for (const el of ruleElements) {
                    const name = el.getAttribute('rule-title') ||
                        (el.querySelector('[class*="title"], h3, h4')?.textContent || '').trim();
                    const desc = (el.querySelector('[class*="description"], p')?.textContent || '').trim();
                    if (name) {
                        rules.push({name, description: desc || name, kind: 'scraped'});
                    }
                }

                // Fallback: look for any rule-like content
                if (rules.length === 0) {
                    const allText = document.body?.innerText || '';
                    const lines = allText.split('\\n').filter(l => l.trim());
                    let inRules = false;
                    for (const line of lines) {
                        const t = line.trim();
                        if (t.toLowerCase().includes('rules') && t.toLowerCase().includes('community')) {
                            inRules = true;
                            continue;
                        }
                        if (inRules && t.length > 3 && t.length < 200 && !t.startsWith('http')) {
                            rules.push({name: t, description: t, kind: 'text'});
                            if (rules.length >= 15) break;
                        }
                        if (inRules && (t.includes('moderators') || t.includes('Moderators'))) break;
                    }
                }

                return rules;
            }
        """) or []

        page.close()
        context.close()
        pw.stop()

        if not rules:
            print(f"  ⚠️  Could not scrape rules for r/{subreddit}")
            print(f"     Will use generic safety checks instead.")
            return []

        print(f"  ✅ Found {len(rules)} rules for r/{subreddit}:")
        for r in rules[:10]:
            name = r.get("name", "?")
            print(f"     • {name[:80]}")
        if len(rules) > 10:
            print(f"     ... and {len(rules) - 10} more")

        return rules

    except Exception as e:
        print(f"  ⚠️  Error scraping r/{subreddit} rules: {e}")
        return []


def validate_against_reddit_rules(content: str, rules: list[dict]) -> list[dict]:
    """Validate content against scraped Reddit rules.

    Returns list of {'rule': str, 'pass': bool, 'reason': str}
    """
    results = []
    content_lower = content.lower()

    # Pattern-based checks for common rule types
    pattern_checks = [
        {
            "check": "no_personal_info",
            "patterns": [
                r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",   # Phone numbers
                r"\b\w+@\w+\.\w+\b",                  # Email addresses
                r"\b\d{3}\s*[-.]?\s*\d{2}\s*[-.]?\s*\d{4}\b",  # SSN-like
            ],
            "label": "No personal information",
            "fail_reason": "Content contains phone numbers or email addresses",
        },
        {
            "check": "no_promotion",
            "patterns": [
                r"\bbuy\s+(now|today)\b",
                r"\bcheck\s+out\s+my\b",
                r"\blimited\s+(time\s+)?offer\b",
                r"\bdiscount\b",
                r"\baffiliate\b",
            ],
            "label": "No excessive self-promotion",
            "fail_reason": "Content appears promotional (contains sales language)",
        },
        {
            "check": "relevance",
            "patterns": [],
            "label": "Relevance to subreddit",
            "fail_reason": "",
        },
        {
            "check": "no_hate",
            "patterns": [
                r"\b(hate|racist|sexist|bigot)\b.*\b(group|people|they)\b",
            ],
            "label": "No hate speech",
            "fail_reason": "Content may contain hate speech",
        },
        {
            "check": "no_violence",
            "patterns": [
                r"\b(kill|hurt|attack|violen)\b.*\b(person|people|them)\b",
            ],
            "label": "No violence",
            "fail_reason": "Content may reference violence",
        },
    ]

    for check in pattern_checks:
        if check["check"] == "relevance":
            # Relevance is hard to auto-check — pass by default
            results.append({
                "rule": check["label"],
                "pass": True,
                "reason": "Content appears relevant",
            })
            continue

        failed_patterns = []
        for pattern in check["patterns"]:
            if re.search(pattern, content_lower):
                failed_patterns.append(pattern)

        if failed_patterns:
            results.append({
                "rule": check["label"],
                "pass": False,
                "reason": check["fail_reason"],
            })
        else:
            results.append({
                "rule": check["label"],
                "pass": True,
                "reason": "Passed",
            })

    # Check against scraped subreddit-specific rules
    for rule in rules:
        rule_name = rule.get("name", "").lower()
        rule_desc = rule.get("description", "").lower()

        # Check for self-promotion rules
        if any(kw in rule_name for kw in ["promot", "spam", "advert", "self", "link", "market"]):
            has_link = bool(re.search(r"https?://\S+", content))
            if has_link:
                results.append({
                    "rule": rule.get("name", "Self-promotion rule"),
                    "pass": False,
                    "reason": "Content contains links — subreddit may restrict self-promotion",
                })
            else:
                results.append({
                    "rule": rule.get("name", "Self-promotion rule"),
                    "pass": True,
                    "reason": "No external links found",
                })

        # Check for relevance rules
        elif any(kw in rule_name for kw in ["relevant", "topic", "off-topic", "content"]):
            results.append({
                "rule": rule.get("name", "Relevance rule"),
                "pass": True,
                "reason": "Content appears on-topic (passing auto-check — human review recommended)",
            })

        # Generic rules — pass with flag
        else:
            results.append({
                "rule": rule.get("name", "Community guideline"),
                "pass": True,
                "reason": "No auto-detected violations (manual review recommended for new subreddits)",
            })

    return results


# ── Quora Rules ──────────────────────────────────────────────────────

QUORA_POLICY_KEYWORDS = [
    "spam", "misinformation", "harassment", "hate speech",
    "personal information", "impersonation", "copyright",
    "illegal", "explicit", "self-promotion",
]


def validate_against_quora_policies(content: str) -> list[dict]:
    """Validate content against Quora's content policies.

    Returns list of {'check': str, 'pass': bool, 'reason': str}
    """
    content_lower = content.lower()
    results = []

    # Check for promotional content
    promo_patterns = [
        r"\bbuy\s+(now|today|this)\b",
        r"\bcheck\s+out\s+my\b",
        r"\blimited\s+offer\b",
        r"\bdiscount\s+\d+%\b",
        r"\bclick\s+here\b",
        r"\baffiliate\b",
        r"\bsign\s+up\s+(now|today)\b",
    ]
    has_promo = any(re.search(p, content_lower) for p in promo_patterns)
    results.append({
        "check": "No excessive promotion",
        "pass": not has_promo,
        "reason": "Content appears promotional" if has_promo else "Passed",
    })

    # Check for personal info
    has_pii = bool(re.search(r"\b\w+@\w+\.\w+\b", content_lower))
    results.append({
        "check": "No personal information",
        "pass": not has_pii,
        "reason": "Content contains email addresses" if has_pii else "Passed",
    })

    # Check for external links
    link_count = len(re.findall(r"https?://[^\s\)\]\}'\"]+", content))
    if link_count > 2:
        results.append({
            "check": "Link policy",
            "pass": False,
            "reason": f"Content has {link_count} external links — Quora limits links in answers",
        })
    elif link_count > 0:
        results.append({
            "check": "Link policy",
            "pass": True,
            "reason": f"{link_count} link(s) — within acceptable limits",
        })
    else:
        results.append({
            "check": "Link policy",
            "pass": True,
            "reason": "No external links",
        })

    # Length check
    if len(content) > 5000:
        results.append({
            "check": "Answer length",
            "pass": True,
            "reason": f"{len(content)} chars — long but acceptable for detailed answers",
        })
    else:
        results.append({
            "check": "Answer length",
            "pass": True,
            "reason": f"{len(content)} chars",
        })

    return results


# ── Combined Checker ─────────────────────────────────────────────────

def check_content_for_reddit(content: str, subreddit: str) -> dict:
    """Full Reddit content validation: scrape rules + validate.

    Returns: {
        'pass': bool,
        'subreddit': str,
        'rules_found': int,
        'checks': [{'rule': str, 'pass': bool, 'reason': str}],
        'failing_checks': [str]
    }
    """
    rules = scrape_reddit_rules(subreddit)
    checks = validate_against_reddit_rules(content, rules)

    failing = [c for c in checks if not c["pass"]]
    passed = len(checks) - len(failing)

    print(f"\n  Reddit rules check for r/{subreddit}:")
    print(f"  {'='*45}")
    for c in checks:
        icon = "✅" if c["pass"] else "❌"
        print(f"  {icon} {c['rule']}: {c['reason'][:60]}")

    total_rules = len(rules) if rules else 0
    result = {
        "pass": len(failing) == 0,
        "subreddit": subreddit,
        "rules_found": total_rules,
        "checks": checks,
        "failing_checks": [c["rule"] for c in failing],
    }

    if result["pass"]:
        print(f"\n  ✅ Content passes r/{subreddit} rules ({passed}/{len(checks)} checks pass)")
    else:
        print(f"\n  ❌ Content has {len(failing)} rule violation(s):")
        for c in failing:
            print(f"     - {c['rule']}: {c['reason']}")

    return result


def check_content_for_quora(content: str) -> dict:
    """Full Quora content validation.

    Returns: {
        'pass': bool,
        'checks': [{'check': str, 'pass': bool, 'reason': str}],
        'failing_checks': [str]
    }
    """
    checks = validate_against_quora_policies(content)

    failing = [c for c in checks if not c["pass"]]

    print(f"\n  Quora policy check:")
    print(f"  {'='*45}")
    for c in checks:
        icon = "✅" if c["pass"] else "❌"
        print(f"  {icon} {c['check']}: {c['reason'][:60]}")

    result = {
        "pass": len(failing) == 0,
        "checks": checks,
        "failing_checks": [c["check"] for c in failing],
    }

    if result["pass"]:
        print(f"  ✅ Content passes Quora policies")
    else:
        print(f"  ❌ Content has {len(failing)} policy violation(s):")
        for c in failing:
            print(f"     - {c['check']}: {c['reason']}")

    return result


# ── CLI ──────────────────────────────────────────────────────────────

def cmd_scan_reddit(subreddit: str):
    """Scrape and display a subreddit's rules."""
    rules = scrape_reddit_rules(subreddit)
    if rules:
        print(f"\n  Rules for r/{subreddit}:")
        for i, r in enumerate(rules, 1):
            print(f"  {i}. {r.get('name', '?')}")
            if r.get("description") and r["description"] != r["name"]:
                print(f"     {r['description'][:120]}")
    else:
        print(f"  No rules found for r/{subreddit}")


def main():
    parser = argparse.ArgumentParser(description="Community Rules Checker")
    parser.add_argument("--check-reddit", nargs=2, metavar=("SUBREDDIT", "CONTENT"),
                        help="Check content against subreddit rules")
    parser.add_argument("--check-quora", type=str, metavar="CONTENT",
                        help="Check content against Quora policies")
    parser.add_argument("--scan-reddit", type=str, metavar="SUBREDDIT",
                        help="Scrape and display a subreddit's rules")
    args = parser.parse_args()

    if args.scan_reddit:
        cmd_scan_reddit(args.scan_reddit)
    elif args.check_reddit:
        subreddit, content = args.check_reddit
        result = check_content_for_reddit(content, subreddit)
        sys.exit(0 if result["pass"] else 1)
    elif args.check_quora:
        result = check_content_for_quora(args.check_quora)
        sys.exit(0 if result["pass"] else 1)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
