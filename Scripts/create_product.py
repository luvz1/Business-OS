"""Product Creation Pipeline — generate, validate, and register product files.

Usage:
    python Scripts/create_product.py --name "Daily Habit Tracker" --category planners-journals --price 7 --type planner
    python Scripts/create_product.py --batch ideas.json       # Batch create from JSON
    python Scripts/create_product.py --list-categories        # List valid categories + types
    python Scripts/create_product.py --validate               # Validate all existing products

Batch JSON format (--batch):
    [
        {
            "name": "Social Media Kit",
            "category": "design-assets",
            "type": "canva-template",
            "price": 12,
            "status": "draft",
            "platform": "gumroad",
            "tags": ["canva", "social-media", "beginner"]
        }
    ]
"""

import argparse
import json
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PRODUCTS_DIR = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Products"
TAXONOMY_FILE = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Knowledge-Base" / "product-taxonomy.json"


def load_taxonomy() -> dict:
    """Load and return the product taxonomy."""
    if not TAXONOMY_FILE.exists():
        print(f"[!] Taxonomy not found at {TAXONOMY_FILE}")
        print("    Run Scripts/migrate_product_categories.py first.")
        sys.exit(1)
    return json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))


def generate_product_id() -> str:
    """Generate a unique product ID matching existing format: PROD-YYYY-MM-DD-HEX."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    suffix = secrets.token_hex(4).upper()
    return f"PROD-{today}-{suffix}"


def slugify(text: str) -> str:
    """Convert text to a filesystem-safe slug."""
    s = text.lower().strip()
    s = s.replace(" ", "-").replace(":", "").replace("--", "-")
    s = "".join(c for c in s if c.isalnum() or c in "-_")
    s = s.strip("-")
    # Avoid duplicates — check for existing files
    return s


def resolve_filename(name: str) -> str:
    """Generate a unique filename by appending a suffix if needed."""
    base = slugify(name)
    path = PRODUCTS_DIR / f"{base}.json"
    if not path.exists():
        return f"{base}.json"
    # Add a counter suffix
    for i in range(2, 100):
        path = PRODUCTS_DIR / f"{base}-{i}.json"
        if not path.exists():
            return f"{base}-{i}.json"
    return f"{base}-{secrets.token_hex(2)}.json"


def create_product(data: dict, verbose: bool = True) -> dict:
    """Create a single product file. Returns the created product dict."""
    taxonomy = load_taxonomy()
    valid_categories = set(taxonomy["categories"].keys())

    # Validate required fields
    name = data.get("name") or data.get("title", "")
    if not name:
        print("[!] Product name is required")
        return {}

    category = data.get("category", "")
    if category and category not in valid_categories:
        print(f"[!] Invalid category '{category}'. Valid: {', '.join(sorted(valid_categories))}")
        return {}

    # Build product record
    product = {
        "product_id": generate_product_id(),
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": name,
        "type": data.get("type", "template"),
        "category": category,
        "price": float(data.get("price", 0)),
        "status": data.get("status", "draft"),
        "platform": data.get("platform", "gumroad"),
        "description": data.get("description", ""),
        "tags": data.get("tags", []),
    }

    # Add optional fields if present
    for field in ("demo_url", "sales_page", "variants", "features"):
        if field in data:
            product[field] = data[field]

    # Save
    filename = resolve_filename(name)
    filepath = PRODUCTS_DIR / filename
    filepath.write_text(
        json.dumps(product, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )

    if verbose:
        print(f"  [OK] Created '{product['title']}' -> Products/{filename}")
        print(f"       ID: {product['product_id']} | {category} | ${product['price']:.2f}")

    return product


def validate_existing() -> tuple[list[str], list[str]]:
    """Validate all existing product files against the taxonomy."""
    taxonomy = load_taxonomy()
    valid_categories = set(taxonomy["categories"].keys())
    errors = []
    warnings = []

    for fpath in sorted(PRODUCTS_DIR.glob("*.json")):
        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            errors.append(f"{fpath.name}: invalid JSON")
            continue

        name = data.get("name") or data.get("title", "")
        if not name:
            warnings.append(f"{fpath.name}: missing name/title field")

        cat = data.get("category", "")
        if cat and cat not in valid_categories:
            errors.append(f"{fpath.name}: invalid category '{cat}'")

        if not data.get("product_id") and not data.get("id"):
            warnings.append(f"{fpath.name}: missing product_id")

        price = data.get("price")
        if price is not None and not isinstance(price, (int, float)):
            errors.append(f"{fpath.name}: invalid price type ({type(price).__name__})")

        status = data.get("status", "draft")
        if status not in ("draft", "published", "archived"):
            warnings.append(f"{fpath.name}: unusual status '{status}'")

    return errors, warnings


def batch_create(ideas_file: str) -> list[dict]:
    """Create multiple products from a JSON file."""
    path = Path(ideas_file)
    if not path.exists():
        print(f"[!] Batch file not found: {ideas_file}")
        return []

    ideas = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(ideas, list):
        print("[!] Batch file must contain a JSON array")
        return []

    created = []
    for item in ideas:
        product = create_product(item)
        if product:
            created.append(product)
    return created


def rebuild_graph():
    """Trigger knowledge graph rebuild after product creation."""
    import subprocess
    kg_script = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Knowledge-Base" / "knowledge_graph.py"
    if kg_script.exists():
        result = subprocess.run(
            [sys.executable, str(kg_script), "--build", "--clean", "--quiet"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            for line in result.stdout.split("\n"):
                if "[OK]" in line:
                    print(f"     {line.strip()}")


def list_categories():
    """Print all valid categories and their product types."""
    taxonomy = load_taxonomy()
    print(f"\n  {'Category':<30} {'Product Types':<50}")
    print(f"  {'-'*80}")
    for cat_key, cat_data in sorted(taxonomy["categories"].items()):
        label = cat_data["label"]
        types = ", ".join(cat_data["types"][:5])
        print(f"  {cat_key:<30} {label:<50}")
        print(f"  {'':<30} types: {types}")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Product Creation Pipeline — generate, validate, and register product files"
    )
    parser.add_argument("--name", type=str, help="Product name/title")
    parser.add_argument("--category", type=str, help="Product category (see --list-categories)")
    parser.add_argument("--type", type=str, default="template", help="Product type")
    parser.add_argument("--price", type=float, default=0.0, help="Product price")
    parser.add_argument("--description", type=str, default="", help="Product description")
    parser.add_argument("--tags", type=str, nargs="*", default=[], help="Product tags")
    parser.add_argument("--batch", type=str, metavar="FILE", help="Batch create from JSON file")
    parser.add_argument("--list-categories", action="store_true", help="List valid categories and types")
    parser.add_argument("--validate", action="store_true", help="Validate all existing products")
    parser.add_argument("--rebuild-graph", action="store_true", help="Rebuild KG after creation")

    args = parser.parse_args()

    if args.list_categories:
        list_categories()
        return

    if args.validate:
        print("\n  Validating all existing products...")
        errors, warnings = validate_existing()
        if errors:
            print(f"  [!] {len(errors)} errors:")
            for e in errors:
                print(f"    - {e}")
        if warnings:
            print(f"  [WARN] {len(warnings)} warnings:")
            for w in warnings:
                print(f"    - {w}")
        if not errors and not warnings:
            print("  [OK] All products valid")
        return

    if args.batch:
        print(f"\n  Batch creating products from {args.batch}...")
        created = batch_create(args.batch)
        if created:
            print(f"\n  [OK] Created {len(created)} products")
            # Auto rebuild graph if products were created
            if args.rebuild_graph:
                print("  Rebuilding knowledge graph...")
                rebuild_graph()
        else:
            print("  No products created")
        return

    if args.name:
        data = {
            "name": args.name,
            "category": args.category or "",
            "type": args.type or "template",
            "price": args.price,
            "description": args.description,
            "tags": args.tags,
        }
        product = create_product(data)
        if product and args.rebuild_graph:
            rebuild_graph()
        return

    parser.print_help()


if __name__ == "__main__":
    main()
