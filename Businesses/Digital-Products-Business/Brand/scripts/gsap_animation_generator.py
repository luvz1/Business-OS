#!/usr/bin/env python3
"""GSAP animation code generator — produces reusable animation snippets.

Generates GSAP (GreenSock Animation Platform) animation code for common
brand use cases: scroll reveals, hover effects, page transitions, etc.

Usage:
    python gsap_animation_generator.py                     # List available recipes
    python gsap_animation_generator.py --recipe scroll-reveal  # Get recipe code
    python gsap_animation_generator.py --recipe stagger-grid --json
    python gsap_animation_generator.py --help
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("gsap-gen")

# ── GSAP Animation Recipes ─────────────────────────────────────────────────────

RECIPES: dict[str, dict[str, Any]] = {
    "scroll-reveal": {
        "name": "Scroll-Triggered Reveal",
        "description": "Reveal elements when they scroll into viewport using ScrollTrigger",
        "dependencies": ["gsap", "ScrollTrigger"],
        "code": """
// Scroll-triggered reveal — elements fade+slide up when 85% visible
gsap.registerPlugin(ScrollTrigger);

document.querySelectorAll('.reveal').forEach(el => {
  gsap.from(el, {
    scrollTrigger: {
      trigger: el,
      start: 'top 85%',
      toggleActions: 'play none none none',
    },
    y: 40,
    opacity: 0,
    duration: 0.6,
    ease: 'power2.out',
  });
});
""",
        "brand_values": {"duration": "0.6s", "easing": "power2.out", "css_property": "transform, opacity"},
    },
    "stagger-grid": {
        "name": "Staggered Grid Entrance",
        "description": "Animate grid items one by one with stagger timing",
        "dependencies": ["gsap", "ScrollTrigger"],
        "code": """
// Staggered grid entrance — 100ms delay between each item, max 900ms
gsap.registerPlugin(ScrollTrigger);

const grid = document.querySelector('.bp-stagger');
if (grid) {
  const items = grid.children;
  gsap.from(items, {
    scrollTrigger: {
      trigger: grid,
      start: 'top 85%',
    },
    y: 30,
    opacity: 0,
    duration: 0.4,
    stagger: {
      each: 0.1,
      from: 'start',
      grid: 'auto',
      amount: Math.min(items.length * 0.1, 0.9),
    },
    ease: 'power2.out',
  });
}
""",
        "brand_values": {"duration": "0.4s", "stagger": "0.1s per item", "max_stagger": "0.9s"},
    },
    "hover-lift": {
        "name": "Card Hover Lift Effect",
        "description": "Interactive card hover with lift and shadow enhancement",
        "dependencies": ["gsap"],
        "code": """
// Card hover lift — subtle elevation with shadow depth
document.querySelectorAll('.card--interactive').forEach(card => {
  card.addEventListener('mouseenter', () => {
    gsap.to(card, {
      y: -4,
      boxShadow: '0 8px 24px rgba(0,0,0,0.12)',
      duration: 0.4,
      ease: 'power2.out',
    });
  });
  card.addEventListener('mouseleave', () => {
    gsap.to(card, {
      y: 0,
      boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
      duration: 0.4,
      ease: 'power2.out',
    });
  });
});
""",
        "brand_values": {"duration": "0.4s", "lift": "-4px", "shadow": "0 8px 24px"},
    },
    "page-transition": {
        "name": "Page/Section Transition",
        "description": "Page enter/exit transitions with timeline sequencing",
        "dependencies": ["gsap"],
        "code": """
// Page transition sequence: exit → content swap → enter
function transitionPage(newContentFn) {
  const tl = gsap.timeline({
    onComplete: () => {
      newContentFn();
      tl.from('.page-content', { y: 30, opacity: 0, duration: 0.8, ease: 'power2.out' });
    },
  });
  tl.to('.page-content', { opacity: 0, duration: 0.3, ease: 'power2.in' });
}
""",
        "brand_values": {"exit_duration": "0.3s", "enter_duration": "0.8s", "total": "~1.1s"},
    },
    "button-press": {
        "name": "Button Active State",
        "description": "Button press feedback with scale bounce",
        "dependencies": ["gsap"],
        "code": """
// Button press feedback — scale down on click, bounce back
document.querySelectorAll('.btn').forEach(btn => {
  btn.addEventListener('mousedown', () => {
    gsap.to(btn, { scale: 0.97, duration: 0.1, ease: 'power2.in' });
  });
  btn.addEventListener('mouseup', () => {
    gsap.to(btn, { scale: 1, duration: 0.2, ease: 'back.out(1.7)' });
  });
  btn.addEventListener('mouseleave', () => {
    gsap.to(btn, { scale: 1, duration: 0.2, ease: 'power2.out' });
  });
});
""",
        "brand_values": {"press_duration": "0.1s", "release_duration": "0.2s", "scale": "0.97"},
    },
    "toast-notification": {
        "name": "Toast Notification",
        "description": "Slide-in toast notification with auto-dismiss",
        "dependencies": ["gsap"],
        "code": """
// Toast notification — slide in, hold 5s, slide out
function showToast(message, type = 'success') {
  const toast = document.createElement('div');
  toast.className = `toast toast--${type}`;
  toast.textContent = message;
  document.body.appendChild(toast);

  const tl = gsap.timeline({ defaults: { ease: 'power2.out' } });
  tl.from(toast, { x: 80, opacity: 0, duration: 0.4 })
    .to(toast, { opacity: 0, duration: 0.3, delay: 4.6 }, '+=5');
}
""",
        "brand_values": {"enter": "0.4s", "hold": "5s", "exit": "0.3s"},
    },
    "counter-animation": {
        "name": "Number Counter Animation",
        "description": "Animate numbers counting up (stats, testimonials)",
        "dependencies": ["gsap", "ScrollTrigger"],
        "code": """
// Counter animation — counts from 0 to target on scroll reveal
gsap.registerPlugin(ScrollTrigger);

document.querySelectorAll('.stat-number').forEach(el => {
  const target = parseInt(el.dataset.target, 10);
  ScrollTrigger.create({
    trigger: el,
    start: 'top 90%',
    onEnter: () => {
      gsap.from(el, {
        textContent: 0,
        duration: 1.5,
        ease: 'power2.out',
        snap: { textContent: 1 },
        onUpdate: () => {
          el.textContent = Math.round(parseFloat(el.textContent)).toLocaleString();
        },
      });
    },
  });
});
""",
        "brand_values": {"duration": "1.5s", "method": "snap integer"},
    },
}

RECIPE_LIST = sorted(RECIPES.keys())


def format_code(recipe_name: str, as_json: bool = False) -> str | dict[str, Any]:
    """Format a single recipe as output."""
    recipe = RECIPES[recipe_name]
    if as_json:
        return recipe
    return (
        f"// {recipe['name']}\n"
        f"// {recipe['description']}\n"
        f"// Dependencies: {', '.join(recipe['dependencies'])}\n"
        f"// Brand values: {recipe.get('brand_values', {})}\n"
        f"{recipe['code'].strip()}\n"
    )


def list_recipes() -> str:
    """List all available recipes as a formatted string."""
    lines = ["Available GSAP Animation Recipes:", ""]
    for name in RECIPE_LIST:
        r = RECIPES[name]
        lines.append(f"  {name:25s}  {r['name']}")
    lines.append("")
    lines.append(f"Total: {len(RECIPE_LIST)} recipes")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="GSAP animation code generator — produce reusable animations."
    )
    parser.add_argument(
        "--recipe", "-r",
        choices=RECIPE_LIST + ["list"],
        default="list",
        help="Animation recipe to generate (default: list available)",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.recipe == "list":
        print(list_recipes())
        return

    result = format_code(args.recipe, as_json=args.json)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result)


if __name__ == "__main__":
    main()
