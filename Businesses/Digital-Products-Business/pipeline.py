#!/usr/bin/env python3
"""
Digital Products Business — Main Product Creation Pipeline

The 25-step Product Creation Pipeline:
Research → BI → Executive Decision → Opportunity Score → Product Approval → Outline
→ Writing → Editing → Fact Check → Proofreading → Brand Guardian → Design Department
→ Pollinations Image Gen → Motion Assets → Export → QA → Packaging → Landing Page
→ Gumroad Package → Publishing → Analytics → Continuous Learning → Business Memory
→ Knowledge Graph → CEO Dashboard

Usage:
    python pipeline.py --mode run --product-type workbook --topic "Anxiety Management"
    python pipeline.py --mode pending     # Generate all 16 product types
    python pipeline.py --mode daily       # Process daily queue
    python pipeline.py --mode list        # List recent pipeline runs
    python pipeline.py --mode map         # Open pipeline map
"""

import sys
import os
from pathlib import Path

# Point to the real pipeline
FACTORY_DIR = Path(__file__).resolve().parent / "Products" / "Factory"
sys.path.insert(0, str(FACTORY_DIR))

from generation_pipeline import ProductGenerationPipeline


def main():
    import subprocess
    import argparse

    parser = argparse.ArgumentParser(
        description="Digital Products Business — Product Creation Pipeline"
    )
    parser.add_argument("--mode", choices=["run", "daily", "pending", "list", "stats", "map"],
                        default="run", help="Operation mode")
    parser.add_argument("--product-type", type=str, default="",
                        help="Product type (workbook, planner, journal, etc.)")
    parser.add_argument("--topic", type=str, default="",
                        help="Topic/subject matter")
    parser.add_argument("--title", type=str, default="",
                        help="Product title")
    parser.add_argument("--manufacture", action="store_true",
                        help="Dispatch to departments after generation")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    if args.mode == "map":
        html_path = Path(__file__).resolve().parent / "Pipeline-Map.html"
        print(f"Opening pipeline map: {html_path}")
        if sys.platform == "win32":
            os.startfile(str(html_path))
        elif sys.platform == "darwin":
            subprocess.run(["open", str(html_path)])
        else:
            subprocess.run(["xdg-open", str(html_path)])
        return

    # Delegate to real pipeline
    pipeline_path = FACTORY_DIR / "generation_pipeline.py"
    cmd = [sys.executable, str(pipeline_path)]
    for flag in ["--mode", "--product-type", "--topic", "--title"]:
        val = getattr(args, flag.replace("--", "").replace("-", "_"), None)
        if val:
            cmd.extend([flag, val])
    if args.manufacture:
        cmd.append("--manufacture")
    if args.json:
        cmd.append("--json")

    subprocess.run(cmd)


if __name__ == "__main__":
    main()
