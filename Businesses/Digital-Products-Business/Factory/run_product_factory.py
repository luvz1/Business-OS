"""Product Factory — generate + create products in one run.

One-shot pipeline: generates product ideas per category and creates the product files.
Can be called from the Continuous Learning cycle or standalone.

Usage:
    python run_product_factory.py --category notion-templates --count 3
    python run_product_factory.py --all-categories --count 5
    python run_product_factory.py --category planners-journals --count 3 --publish
    python run_product_factory.py --from-queue     # Load ideas from product-queue.json
    python run_product_factory.py --list-categories
"""

import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
PRODUCTS_DIR = BUSINESS_DIR / "Products"
IDEAS_GENERATOR = ROOT_DIR / "Scripts" / "generate_product_ideas.py"
CREATION_PIPELINE = ROOT_DIR / "Scripts" / "create_product.py"
QUEUE_FILE = BUSINESS_DIR / "Factory" / "product-queue.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def run_script(script: Path, args: list[str], label: str) -> bool:
    """Run a Python script with args and report success/failure."""
    if not script.exists():
        print(f"  [SKIP] {label} — script not found at {script}")
        return False

    result = subprocess.run(
        [sys.executable, str(script)] + args,
        capture_output=True, text=True, timeout=120
    )

    if result.returncode != 0:
        print(f"  [!] {label} failed:")
        for line in result.stderr.split("\n"):
            if line.strip():
                print(f"      {line.strip()}")
        return False

    # Print OK lines from output
    for line in result.stdout.split("\n"):
        stripped = line.strip()
        if stripped and not stripped.startswith("{"):
            print(f"     {stripped}")
    return True


def generate_and_create(category: str, count: int, publish: bool = False) -> bool:
    """Generate ideas and create products for a category."""
    print(f"\n{'='*60}")
    print(f"  PRODUCT FACTORY — {category} ({count} ideas)")
    print(f"{'='*60}\n")

    # Step 1: Generate ideas to temp file
    print(f"  Step 1: Generating {count} ideas...")
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tmp:
        ideas_path = tmp.name

    success = run_script(IDEAS_GENERATOR, [
        "--category", category,
        "--count", str(count),
        "--output", str(ideas_path),
    ], "Idea Generation")
    if not success:
        Path(ideas_path).unlink(missing_ok=True)
        return False

    # Step 2: Create products from ideas
    print(f"  Step 2: Creating products...")
    create_args = ["--batch", str(ideas_path)]
    if publish:
        create_args.append("--rebuild-graph")
    success = run_script(CREATION_PIPELINE, create_args, "Product Creation")

    # Cleanup temp file
    Path(ideas_path).unlink(missing_ok=True)
    return success


def process_queue() -> bool:
    """Process product creation queue (product-queue.json)."""
    if not QUEUE_FILE.exists():
        print(f"  [SKIP] No product queue found at {QUEUE_FILE}")
        print(f"         Create a batch JSON file at Factory/product-queue.json to use --from-queue")
        return False

    print(f"\n  Processing product queue...")
    success = run_script(CREATION_PIPELINE, [
        "--batch", str(QUEUE_FILE),
        "--rebuild-graph",
    ], "Queue Processing")

    # Archive the queue
    if success:
        archive_dir = QUEUE_FILE.parent / "processed"
        archive_dir.mkdir(parents=True, exist_ok=True)
        timestamp = now_iso().replace(":", "-")
        QUEUE_FILE.rename(archive_dir / f"product-queue-{timestamp}.json")
        print(f"  [OK] Queue archived to Factory/processed/")

    return success


def main():
    parser = argparse.ArgumentParser(
        description="Product Factory — generate + create digital products in one run"
    )
    parser.add_argument("--category", type=str, default="",
                        help="Single category to generate products for")
    parser.add_argument("--all-categories", action="store_true",
                        help="Generate for all categories")
    parser.add_argument("--count", type=int, default=3,
                        help="Number of products per category (default: 3)")
    parser.add_argument("--publish", action="store_true",
                        help="Rebuild knowledge graph after creation")
    parser.add_argument("--from-queue", action="store_true",
                        help="Process products from Factory/product-queue.json")
    parser.add_argument("--list-categories", action="store_true",
                        help="List available categories with idea counts")

    args = parser.parse_args()

    if args.list_categories:
        run_script(IDEAS_GENERATOR, ["--list-categories"], "Categories")
        return

    if args.from_queue:
        process_queue()
        return

    if args.category:
        categories = [args.category]
    elif args.all_categories:
        categories = json.loads(
            subprocess.check_output(
                [sys.executable, str(IDEAS_GENERATOR), "--list-categories"],
                text=True
            ).strip()
        )
        # Actually just let generate create the right list
        categories = "__all__"
    else:
        parser.print_help()
        return

    if categories == "__all__":
        # Ask the generator about categories
        result = subprocess.run(
            [sys.executable, str(IDEAS_GENERATOR), "--all-categories",
             "--count", str(args.count), "--output", str(QUEUE_FILE)],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            print(f"[!] Idea generation failed: {result.stderr[:200]}")
            sys.exit(1)

        # Print generator output
        for line in result.stdout.split("\n"):
            if line.strip():
                print(f"  {line.strip()}")

        # Now create from the queue file
        process_queue()
    else:
        for cat in categories:
            generate_and_create(cat, args.count, args.publish)


if __name__ == "__main__":
    main()
