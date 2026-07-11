"""Test ImageGenerator live API call with brand-aware prompt."""

import sys
import json
sys.path.insert(0, ".")

from image_generator import ImageGenerator

gen = ImageGenerator()

print("Testing brand-aware cover image generation...")
result = gen.generate_cover(
    cover_type="workbook",
    title="Nervous System Regulation Workbook",
    description="Evidence-based techniques for daily calm and vagus nerve health",
    width=512,
    height=664,  # ~8.5:11 ratio scaled down
    filename="test_cover_workbook.jpg",
)
print(json.dumps(result, indent=2))
size = result['size_formatted']
print(f"\nImage saved to: {result['path']}")
print(f"Size: {size}")
print("COVER GENERATION: PASS\n")

# Also test social
print("Testing brand-aware social image generation...")
result2 = gen.generate_social(
    platform_key="instagram_post",
    content_text="Your nervous system is not broken, it's protecting you",
    style="quote",
    filename="test_social_quote.jpg",
)
print(json.dumps(result2, indent=2))
print(f"\nImage saved to: {result2['path']}")
print(f"Size: {result2['size_formatted']}")
print("SOCIAL GENERATION: PASS\n")

# Cleanup
import os
os.remove(result['path'])
os.remove(result2['path'])
print("Test images cleaned up")
print("ALL TESTS: PASS")
