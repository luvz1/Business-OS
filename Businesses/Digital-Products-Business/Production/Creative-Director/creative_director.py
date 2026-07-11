#!/usr/bin/env python3
"""
[DEPRECATED] Creative Director — Re-export wrapper.

⚠️  DEPRECATION NOTICE ⚠️
This file is a compatibility shim. The canonical Creative Director lives at:

    Businesses/Digital-Products-Business/Production/Content-Factory/creative_director.py

The canonical class is `ViMaxCreativeDirector`.
All new development MUST import from Content-Factory directly:

    from content_factory.creative_director import ViMaxCreativeDirector

This shim will be removed in a future phase.
"""

from __future__ import annotations

import importlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Optional

# ── Lazy-import ViMaxCreativeDirector from Content-Factory ─────────────────

_CONTENT_FACTORY = Path(__file__).resolve().parent.parent / "Content-Factory"

_VIMAX_MODULE = None


def _get_vimax_class():
    """Lazy-load ViMaxCreativeDirector via importlib to avoid circular imports."""
    global _VIMAX_MODULE
    if _VIMAX_MODULE is None:
        # Ensure Content-Factory is on the path for its config imports
        cf_path = str(_CONTENT_FACTORY)
        if cf_path not in sys.path:
            sys.path.insert(0, cf_path)
        spec = importlib.util.spec_from_file_location(
            "content_factory_creative_director",
            _CONTENT_FACTORY / "creative_director.py",
        )
        _VIMAX_MODULE = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_VIMAX_MODULE)
    return _VIMAX_MODULE.ViMaxCreativeDirector


# Old config imports also lazy-loaded
_CONFIG_MODULE = None


def _get_config():
    global _CONFIG_MODULE
    if _CONFIG_MODULE is None:
        spec = importlib.util.spec_from_file_location(
            "content_factory_config",
            _CONTENT_FACTORY / "config.py",
        )
        _CONFIG_MODULE = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_CONFIG_MODULE)
    return _CONFIG_MODULE


def now_iso():
    return _get_config().now_iso()


def short_id():
    return _get_config().short_id()


# ---------------------------------------------------------------------------
# Deprecated alias — delegates to ViMaxCreativeDirector.plan()
# ---------------------------------------------------------------------------

class CreativeDirector:
    """DEPRECATED — Use ViMaxCreativeDirector from Content-Factory instead.

    This class wraps ViMaxCreativeDirector to maintain backward compatibility
    with the old ``direct()`` interface used by video_generator.py.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        import warnings
        warnings.warn(
            "CreativeDirector is deprecated. Use ViMaxCreativeDirector from "
            "Content-Factory/creative_director.py instead.",
            DeprecationWarning, stacklevel=2,
        )
        VimaxCls = _get_vimax_class()
        self._director = VimaxCls()
        self.id = self._director.id
        self.output_dir = output_dir or (
            _CONTENT_FACTORY.parent.parent / "output" / "scene_plans"
        )
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.last_plan: Optional[dict] = None

    def direct(
        self,
        script: dict,
        offer: Optional[dict] = None,
        topic: str = "",
        platform: str = "tiktok",
        duration_s: int = 15,
        content_type: str = "educational",
    ) -> dict:
        """DEPRECATED — calls ViMaxCreativeDirector.plan() internally.

        Maps the old script-dict interface to the new plan() parameters.
        """
        full_script = script.get("full_script", script.get("combined_script", ""))
        hook = script.get("hook", "")
        cta = script.get("injected_cta", script.get("cta", ""))

        plan = self._director.plan(
            topic=topic,
            platform=platform,
            audience="",
            hook=hook,
            script_body=full_script,
            cta=cta,
            duration_s=duration_s,
            content_type=content_type,
        )

        # Preserve old metadata shape
        plan["metadata"]["content_type"] = content_type
        plan["combined_script"] = full_script
        plan["injected_cta"] = cta

        # Save for compatibility
        plan_path = self.output_dir / f"director-plan-{short_id()}.json"
        plan_path.write_text(json.dumps(plan, indent=2, default=str), encoding="utf-8")
        self.last_plan = plan

        return plan


# ---------------------------------------------------------------------------
# CLI — lazy-loads ViMaxCreativeDirector
# ---------------------------------------------------------------------------

def main():
    """CLI entry point — generates a scene plan via ViMaxCreativeDirector."""
    import argparse

    parser = argparse.ArgumentParser(
        description="[DEPRECATED] Creative Director — use Content-Factory version instead."
    )
    parser.add_argument("--topic", required=True, help="Content topic")
    parser.add_argument("--platform", default="tiktok", help="Target platform")
    parser.add_argument("--audience", default="", help="Target audience")
    parser.add_argument("--hook", default="", help="Hook text")
    parser.add_argument("--script", default="", help="Full script body")
    parser.add_argument("--cta", default="", help="Call to action")
    parser.add_argument("--duration", type=int, default=30, help="Duration in seconds")
    parser.add_argument("--content-type", default="educational", help="Content type")
    parser.add_argument("--output", default="", help="Output file path")
    args = parser.parse_args()

    print("[DEPRECATED] Use Content-Factory/creative_director.py instead.\n")

    VimaxCls = _get_vimax_class()
    director = VimaxCls()
    plan = director.plan(
        topic=args.topic,
        platform=args.platform,
        audience=args.audience,
        hook=args.hook,
        script_body=args.script,
        cta=args.cta,
        duration_s=args.duration,
        content_type=args.content_type,
    )

    if args.output:
        Path(args.output).write_text(json.dumps(plan, indent=2), encoding="utf-8")
        print(f"Plan written to {args.output}")
    else:
        director.write_plan(plan, filename=f"cli-plan-{short_id()}.json")

    print(f"\nScenes: {len(plan.get('scenes', []))}")
    print(f"Script: {plan.get('combined_script', '')[:100]}...")


if __name__ == "__main__":
    main()
