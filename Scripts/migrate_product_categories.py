"""Migrate existing product files to include category and tags.
Run from repo root: python Scripts/migrate_product_categories.py
"""

import json
import re
from pathlib import Path

PRODUCTS_DIR = Path("Businesses/Digital-Products-Business/Products")
TAXONOMY_FILE = Path("Businesses/Digital-Products-Business/Knowledge-Base/product-taxonomy.json")

# Product type to category mapping (for existing products)
TYPE_TO_CATEGORY = {
    "mini_guide": "educational-pdfs",
    "mini-guide": "educational-pdfs",
    "guide": "educational-pdfs",
    "lead_magnet": "educational-pdfs",
    "lead-magnet": "educational-pdfs",
    "cheat_sheet": "educational-pdfs",
    "cheat-sheet": "educational-pdfs",
    "workbook": "educational-pdfs",
    "journal": "planners-journals",
    "prompt_journal": "planners-journals",
    "prompt-journal": "planners-journals",
    "planner": "planners-journals",
    "template": "business-templates",
    "notion_template": "notion-templates",
    "notion-template": "notion-templates",
    "canva_template": "design-assets",
    "canva-template": "design-assets",
    "course": "educational-pdfs",
    "ebook": "ebooks",
    "manual": "educational-pdfs",
    "software": "software-tools",
    "spreadsheet": "software-tools",
    "swipe_file": "marketing-assets",
    "swipe-file": "marketing-assets",
    "prompt_pack": "ai-prompts",
    "prompt-pack": "ai-prompts",
    "toolkit": "toolkits",
    "bundle": "toolkits",
    "tracker": "planners-journals",
    "presentation": "design-assets",
    "resume": "business-templates",
    "contract": "business-templates",
    "dashboard": "notion-templates",
    "script": "software-tools",
    "calculator": "software-tools",
    "tool": "software-tools",
    "copy_template": "marketing-assets",
    "copy-template": "marketing-assets",
    "email_sequence": "marketing-assets",
    "email-sequence": "marketing-assets",
    "brand_kit": "design-assets",
    "brand-kit": "design-assets",
    "workflow_template": "ai-prompts",
    "workflow-template": "ai-prompts",
    "pack": "toolkits",
}

# Keyword-based category hints for products without a clear type field
KEYWORD_CATEGORIES = [
    (r"(?i)\b(notion|dashboard|crm|project.tracker)\b", "notion-templates"),
    (r"(?i)\b(business.plan|sop\b|contract|resume|cv\b|invoice)\b", "business-templates"),
    (r"(?i)\b(canva|social.media|presentation|design|brand.kit|media.kit)\b", "design-assets"),
    (r"(?i)\b(guide|workbook|cheat.sheet|course|manual|tutorial)\b", "educational-pdfs"),
    (r"(?i)\b(software|script|automation|calculator|spreadsheet)\b", "software-tools"),
    (r"(?i)\b(planner|journal|tracker|habit|goal.setting|reflection|prompt.journal)\b", "planners-journals"),
    (r"(?i)\b(swipe|copy.template|email.sequence|funnel)\b", "marketing-assets"),
    (r"(?i)\b(prompt.pack|gpt.prompt|ai.workflow)\b", "ai-prompts"),
    (r"(?i)\b(ebook|book\b)\b", "ebooks"),
    (r"(?i)\b(toolkit|bundle|pack\b)\b", "toolkits"),
    (r"(?i)\b(self.care|fitness|manifestation|anxiety|calm|stress|wellness|health|mental)\b", "planners-journals"),
]


def infer_category(name: str, product_type: str, filename: str) -> str:
    """Infer category from product type, name keywords, and filename."""
    # First try explicit type mapping
    if product_type:
        normalized_type = product_type.lower().replace(" ", "-")
        if normalized_type in TYPE_TO_CATEGORY:
            return TYPE_TO_CATEGORY[normalized_type]
        # Try underscore variant
        if normalized_type.replace("-", "_") in TYPE_TO_CATEGORY:
            return TYPE_TO_CATEGORY[normalized_type.replace("-", "_")]

    # Then try keyword matching against name + filename
    text = f"{name} {filename}"
    for pattern, category in KEYWORD_CATEGORIES:
        if re.search(pattern, text):
            return category

    # Default fallback
    return "educational-pdfs"


def infer_tags(name: str, product_type: str, category: str) -> list[str]:
    """Generate appropriate tags for a product."""
    tags = set()
    text = name.lower()

    # Skill level tags
    if any(w in text for w in ["beginner", "quick start", "mini", "simple", "starter"]):
        tags.add("beginner")
    if any(w in text for w in ["advanced", "master", "complete", "pro", "professional"]):
        tags.add("advanced")

    # Content format tags
    if any(w in text for w in ["template", "notion"]):
        tags.add("notion")
    if any(w in text for w in ["canva", "design"]):
        tags.add("canva")
    if any(w in text for w in ["spreadsheet", "sheet", "excel"]):
        tags.add("google-sheets")
    if any(w in text for w in ["printable", "worksheet", "planner", "journal"]):
        tags.add("printable")

    # Topic tags
    if any(w in text for w in ["anxiety", "calm", "stress", "mental", "wellness", "healthy"]):
        tags.add("wellness")
    if any(w in text for w in ["productivity", "habit", "tracker", "planner", "goal"]):
        tags.add("productivity")
    if any(w in text for w in ["business", "sop", "contract", "plan", "invoice"]):
        tags.add("business")
    if any(w in text for w in ["social media", "marketing", "brand", "copy", "swipe"]):
        tags.add("marketing")
    if any(w in text for w in ["fitness", "workout", "exercise"]):
        tags.add("fitness")
    if any(w in text for w in ["manifestation", "manifest", "law of attraction"]):
        tags.add("manifestation")
    if any(w in text for w in ["resume", "cv", "career", "job"]):
        tags.add("career")
    if any(w in text for w in ["ai", "prompt", "gpt", "llm"]):
        tags.add("ai-prompts")
    if any(w in text for w in ["ebook", "guide", "workbook", "course", "manual"]):
        tags.add("educational")

    # Platform
    if any(w in text for w in ["gumroad", "etsy"]):
        tags.add("gumroad")

    if product_type:
        tags.add(product_type.lower().replace("_", "-"))

    return sorted(tags)


def main():
    taxonomy = json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))
    valid_categories = set(taxonomy["categories"].keys())

    updated = 0
    skipped = 0

    for f in sorted(PRODUCTS_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            print(f"  [!] Skipping {f.name}: not valid JSON")
            skipped += 1
            continue

        # Check if already migrated
        if data.get("category") and data.get("tags"):
            skipped += 1
            continue

        name = data.get("name") or data.get("title") or f.stem
        product_type = data.get("type", "")
        category = data.get("category") or infer_category(name, product_type, f.name)
        tags = data.get("tags") or infer_tags(name, product_type, category)

        # Validate category
        if category not in valid_categories:
            print(f"  [!] {f.name}: inferred '{category}' not in taxonomy, using educational-pdfs")
            category = "educational-pdfs"

        data["category"] = category
        data["tags"] = tags
        if not data.get("platform"):
            data["platform"] = "gumroad"

        f.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"  [OK] {f.name}: category={category}, tags={tags}")
        updated += 1

    print(f"\nDone: {updated} updated, {skipped} already up-to-date")


if __name__ == "__main__":
    main()
