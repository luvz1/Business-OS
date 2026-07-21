#!/usr/bin/env python3
"""
Content Factory — CLI Entry Point for the Production Pipeline.

Runs the 15-step Phase 1.6 content pipeline:
  Research → Strategy → Hook Director → Script Writer → Offer Injection
  → Scene Director → Renderer Router → Video Merge → Upscaler
  → Quality Gate → Platform Optimizer → Publishing Bridge
  → Analytics Consumer → Production Reporting → Cleanup

Usage:
    python content_factory.py --generate                    # Full pipeline dispatch
    python content_factory.py --generate --topic "Anxiety"  # Custom topic
    python content_factory.py --status                       # Factory status
    python content_factory.py --list                         # List pending directives
"""

import json
import sys
from pathlib import Path

FACTORY_DIR = Path(__file__).resolve().parent

# Load DPB .env for API keys
BUSINESS_DIR = FACTORY_DIR.parent.parent.parent
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None
DPB_ENV = BUSINESS_DIR / ".env"
if DPB_ENV.exists() and load_dotenv:
    load_dotenv(DPB_ENV, override=False)


def dispatch_generate(topic: str = "") -> dict:
    """Generate content through the full pipeline."""
    print(f"[CONTENT-FACTORY] Starting content generation...")

    # Import here so CLI help works even if heavy deps are missing
    try:
        from execute_directives import process_all_directives
        result = process_all_directives()
        return result
    except ImportError as e:
        return {"success": False, "error": f"Pipeline modules not available: {e}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def show_status() -> dict:
    """Show Content Factory status."""
    output_dir = FACTORY_DIR / "output"
    scripts_dir = output_dir / "scripts"
    videos_dir = output_dir / "videos"
    reports_dir = output_dir / "reports"

    return {
        "status": "ACTIVE",
        "pipeline": "Phase 1.6 (15-step revenue-first flow)",
        "output_dir": str(output_dir),
        "scripts_ready": len(list(scripts_dir.glob("*.json"))) if scripts_dir.exists() else 0,
        "videos_rendered": len(list(videos_dir.glob("*"))) if videos_dir.exists() else 0,
        "reports_available": len(list(reports_dir.glob("*.json"))) if reports_dir.exists() else 0,
        "modules_available": all(
            (FACTORY_DIR / m).exists()
            for m in [
                "pipeline.py", "config.py", "execute_directives.py",
                "creative_director.py", "viral_script_writer.py",
                "renderer_router.py", "quality_gate.py",
                "publishing_bridge.py", "platform_optimizer.py",
            ]
        ),
    }


def list_directives() -> dict:
    """List pending directives."""
    try:
        from execute_directives import list_pending_directives
        return list_pending_directives()
    except ImportError:
        return {"error": "execute_directives module not available"}
    except Exception as e:
        return {"error": str(e)}


def main():
    args = sys.argv[1:]

    if not args or "--help" in args or "-h" in args:
        print(__doc__)
        return

    if "--status" in args:
        result = show_status()
    elif "--list" in args:
        result = list_directives()
    elif "--generate" in args:
        topic = ""
        for i, a in enumerate(args):
            if a.startswith("--topic") and i + 1 < len(args):
                topic = args[i + 1]
        result = dispatch_generate(topic=topic)
    else:
        result = {"success": False, "error": f"Unknown flag: {args[0]}"}

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
